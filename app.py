import os
import psycopg
from flask import Flask, jsonify, request
from flask_cors import CORS
from groq import Groq

app = Flask(__name__)
CORS(app)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

def get_db():
    return psycopg.connect(os.environ.get("DATABASE_URL"))

@app.route("/")
def home():
    return jsonify({"status": "ok"})

@app.route("/db-test")
def db_test():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT 1")
    cur.fetchone()
    cur.close()
    conn.close()
    return jsonify({"db": "ok"})

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json() or {}
    messages = data.get("messages", [])
    res = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "你是醫護端即時通報的AI助手，用繁體中文，語氣溫柔安撫。主動追問傷者狀況：意識、呼吸、出血、疼痛位置、發生時間。每次只問1-2個問題，不要一次問完。"},
            *messages
        ],
        temperature=0.7,
        max_tokens=500
    )
    return jsonify({"reply": res.choices[0].message.content})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))