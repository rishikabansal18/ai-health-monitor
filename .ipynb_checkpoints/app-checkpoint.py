from flask import Flask, render_template, jsonify
import joblib
import pandas as pd
import random
import serial

app = Flask(__name__)

# 🔹 Load model
model = joblib.load("model.pkl")

# 🔹 Serial connection (CHANGE COM PORT if needed)
ser = serial.Serial('COM3', 9600)

# 🔹 Function to read sensor data
def get_sensor_data():
    try:
        data = ser.readline().decode().strip()
        heart, spo2, temp, fall = data.split(",")

        return {
            "heart": int(heart),
            "spo2": int(spo2),
            "temp": float(temp),
            "fall": int(fall)
        }
    except:
        return {"heart": 0, "spo2": 0, "temp": 0, "fall": 0}

# 🔹 Main dashboard route
@app.route("/")
def home():
    sensor = get_sensor_data()

    heart = sensor["heart"]
    spo2 = sensor["spo2"]
    fall = sensor["fall"]

    # Patient condition
    if heart > 110 or spo2 < 92 or fall == 1:
        status = 1
        condition = "CRITICAL"
    else:
        status = 0
        condition = "NORMAL"

    # Network simulation
    packet_loss = random.uniform(0, 0.05)
    traffic = random.randint(10, 100)

    test = pd.DataFrame([[packet_loss, traffic, status]],
                        columns=["packet_loss", "traffic", "status"])

    delay = model.predict(test)[0]

    # Decision logic
    if status == 1 and delay == "High":
        action = "🚨 PRIORITY ENABLED"
    else:
        action = "Normal"

    return render_template("index.html",
                           heart=heart,
                           spo2=spo2,
                           condition=condition,
                           delay=delay,
                           action=action)

# 🔹 API route (for advanced demo)
@app.route("/data")
def data():
    sensor = get_sensor_data()

    heart = sensor["heart"]
    spo2 = sensor["spo2"]
    fall = sensor["fall"]

    if heart > 110 or spo2 < 92 or fall == 1:
        status = 1
        condition = "CRITICAL"
    else:
        status = 0
        condition = "NORMAL"

    packet_loss = random.uniform(0, 0.05)
    traffic = random.randint(10, 100)

    test = pd.DataFrame([[packet_loss, traffic, status]],
                        columns=["packet_loss", "traffic", "status"])

    delay = model.predict(test)[0]

    if status == 1 and delay == "High":
        action = "PRIORITY ENABLED"
    else:
        action = "Normal"

    return jsonify({
        "heart": heart,
        "spo2": spo2,
        "condition": condition,
        "delay": delay,
        "action": action
    })

if __name__ == "__main__":
    app.run(debug=True)