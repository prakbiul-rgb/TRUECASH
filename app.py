from flask import Flask, send_file

app = Flask(__name__)

@app.route("/")
def home():
    return send_file("index.html")

@app.route("/health")
def health():
    return "TRUECASH SERVER IS RUNNING!"

if __name__ == "__main__":
    print("TRUECASH SERVER STARTING...")
    app.run(host="0.0.0.0", port=5000)
