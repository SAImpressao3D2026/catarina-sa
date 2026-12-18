
import os
import secrets
import sqlite3
import requests
from flask import Flask, redirect, request, session, jsonify

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", secrets.token_hex(32))

CLIENT_ID = os.environ.get("ML_CLIENT_ID")
CLIENT_SECRET = os.environ.get("ML_CLIENT_SECRET")
REDIRECT_URI = os.environ.get(
    "ML_REDIRECT_URI",
    "https://catarina-sa.onrender.com/auth/callback"
)

DB = "/tmp/catarina_tokens.db"


def salvar_tokens(tokens):
    with sqlite3.connect(DB) as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS tokens (
                id INTEGER PRIMARY KEY,
                access_token TEXT,
                refresh_token TEXT,
                user_id TEXT
            )
        """)
        con.execute("DELETE FROM tokens")
        con.execute("""
            INSERT INTO tokens
            (id, access_token, refresh_token, user_id)
            VALUES (1, ?, ?, ?)
        """, (
            tokens.get("access_token"),
            tokens.get("refresh_token"),
            str(tokens.get("user_id", ""))
        ))


@app.route("/")
def inicio():
    return """
    <h1>Catarina - S.A. Impressão 3D</h1>
    <p>Sistema online.</p>
    <a href="/ml/authorize">Conectar Mercado Livre</a>
    """


@app.route("/status")
def status():
    return jsonify({
        "sistema": "Catarina",
        "status": "online"
    })


@app.route("/ml/authorize")
def autorizar():
    if not CLIENT_ID or not CLIENT_SECRET:
        return "Configure as credenciais do Mercado Livre no Render.", 500

    estado = secrets.token_urlsafe(24)
    session["ml_state"] = estado

    url = (
        "https://auth.mercadolivre.com.br/authorization"
        f"?response_type=code&client_id={CLIENT_ID}"
        f"&redirect_uri={REDIRECT_URI}"
        f"&state={estado}"
    )
    return redirect(url)


@app.route("/auth/callback")
def callback():
    if request.args.get("error"):
        return "Autorização não concluída: " + request.args.get("error"), 400

    estado = request.args.get("state")
    if not estado or estado != session.pop("ml_state", None):
        return "Estado de autorização inválido. Tente novamente.", 400

    code = request.args.get("code")
    if not code:
        return "Código de autorização não recebido.", 400

    resposta = requests.post(
        "https://api.mercadolibre.com/oauth/token",
        data={
            "grant_type": "authorization_code",
            "client_id": CLIENT_ID,
            "client_secret": CLIENT_SECRET,
            "code": code,
            "redirect_uri": REDIRECT_URI
        },
        timeout=30
    )

    if resposta.status_code != 200:
        return "Falha ao obter autorização. Verifique as configurações.", 400

    salvar_tokens(resposta.json())

    return """
    <h1>Mercado Livre conectado!</h1>
    <p>A autorização foi recebida pela Catarina.</p>
    """


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
