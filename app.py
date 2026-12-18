from flask import Flask, jsonify

app = Flask(__name__)

@app.route("/")
def inicio():
    return """
    <h1>Catarina - S.A. Impressão 3D</h1>
    <p>Sistema iniciado com sucesso!</p>
    """

@app.route("/status")
def status():
    return jsonify({
        "sistema": "Catarina",
        "status": "online"
    })

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
