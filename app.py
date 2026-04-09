from flask import Flask, request, jsonify, render_template
import joblib
import sqlite3
import random
from datetime import datetime

app = Flask(__name__)

model = joblib.load("model.pkl")
anomaly_model = joblib.load("anomaly.pkl")

def init_db():
    conn = sqlite3.connect("health.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            heart REAL,
            spo2 REAL,
            temp REAL,
            result TEXT,
            time TEXT
        )
    """)
    conn.commit()
    conn.close()

init_db()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json

        heart = float(data.get("heart", 0))
        spo2 = float(data.get("spo2", 0))
        temp = float(data.get("temp", 0))

        rf_pred = model.predict([[heart, spo2, temp]])[0]
        anomaly = anomaly_model.predict([[heart, spo2, temp]])[0]

        result = "⚠️ Anomaly" if anomaly == -1 else rf_pred

        prob = model.predict_proba([[heart, spo2, temp]])[0]
        confidence = round(max(prob) * 100, 2)

        conn = sqlite3.connect("health.db")
        c = conn.cursor()
        c.execute(
            "INSERT INTO records (heart, spo2, temp, result, time) VALUES (?, ?, ?, ?, ?)",
            (heart, spo2, temp, result, datetime.now().strftime("%H:%M:%S"))
        )
        conn.commit()
        conn.close()

        return jsonify({
            "prediction": result,
            "confidence": confidence
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/history")
def history():
    try:
        conn = sqlite3.connect("health.db")
        c = conn.cursor()
        c.execute("SELECT heart, spo2, temp, result, time FROM records ORDER BY id DESC LIMIT 20")
        rows = c.fetchall()
        conn.close()

        return jsonify([
            {"heart": r[0], "spo2": r[1], "temp": r[2], "result": r[3], "time": r[4]}
            for r in rows
        ])
    except:
        return jsonify([])


@app.route("/stream")
def stream():
    try:
        heart = random.randint(70, 140)
        spo2 = random.randint(85, 100)
        temp = round(random.uniform(36, 39.5), 1)

        rf_pred = model.predict([[heart, spo2, temp]])[0]
        anomaly = anomaly_model.predict([[heart, spo2, temp]])[0]

        result = "⚠️ Anomaly" if anomaly == -1 else rf_pred

        return jsonify({
            "heart": heart,
            "spo2": spo2,
            "temp": temp,
            "result": result,
            "time": datetime.now().strftime("%H:%M:%S")
        })

    except Exception as e:
        return jsonify({"error": str(e)})


if __name__ == "__main__":
    app.run(debug=True)

import os

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)