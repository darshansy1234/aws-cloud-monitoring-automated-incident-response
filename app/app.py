from flask import Flask, jsonify
import socket
from datetime import datetime

app = Flask(__name__)


@app.route("/")
def home():
    return """
    <h1>AWS Cloud Monitoring System</h1>
    <h2>Application Status: Running</h2>
    <p>Server: AWS EC2 Ubuntu</p>
    <p>Monitoring: Amazon CloudWatch</p>
    """


@app.route("/health")
def health():
    return jsonify({
        "status": "healthy",
        "hostname": socket.gethostname(),
        "timestamp": datetime.now().isoformat()
    })


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
