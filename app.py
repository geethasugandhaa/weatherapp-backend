from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import sqlite3

app = Flask(__name__)
CORS(app)

API_KEY = "ba91814fb382136b9212176014eb9966"

# ---------------- DATABASE SETUP ----------------
def init_db():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS searches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            city TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

def save_city(city):
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("INSERT INTO searches (city) VALUES (?)", (city,))
    conn.commit()
    conn.close()

# ---------------- WEATHER API ----------------
@app.route("/weather", methods=["GET"])
def get_weather():
    city = request.args.get("city")

    if not city:
        return jsonify({"error": "City not provided"}), 400

    url = f"http://api.openweathermap.org/data/2.5/weather?q={city}&appid={API_KEY}&units=metric"

    response = requests.get(url)
    data = response.json()

    # Handle invalid city
    if data.get("cod") != 200:
        return jsonify({"error": "City not found"}), 404

    save_city(city)

    return jsonify({
    "city": city,
    "temp": data["main"]["temp"],
    "humidity": data["main"]["humidity"],
    "wind": data["wind"]["speed"],
    "description": data["weather"][0]["description"],
    "icon": data["weather"][0]["icon"]
})

# ---------------- SEARCH HISTORY ----------------
@app.route("/history", methods=["GET"])
def history():
    conn = sqlite3.connect("database.db")
    c = conn.cursor()
    c.execute("SELECT city FROM searches ORDER BY id DESC LIMIT 10")
    data = c.fetchall()
    conn.close()

    return jsonify(data)

# ---------------- RUN SERVER ----------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
@app.route("/")
def home():
    return "Weather API is running!"