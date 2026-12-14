import os
import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()
app = Flask(__name__, static_folder="public", static_url_path="")
BASE = "https://api.openweathermap.org/data/2.5/"


@app.route("/")
def home():
    return render_template("index.html")


def describe(c):
    if c == 0: return "Clear"
    if c <= 3: return "Cloudy"
    if c <= 48: return "Fog"
    if c <= 67 or 80 <= c <= 82: return "Rain"
    if c <= 86: return "Snow"
    return "Thunderstorm"


def open_meteo(city):
    """Backup source (no key needed) when OpenWeatherMap fails."""
    name, _, code = city.partition(",")
    query = {"name": name.strip(), "count": 1}
    if code:
        query["countryCode"] = code.strip()
    try:
        geo = requests.get("https://geocoding-api.open-meteo.com/v1/search", params=query, timeout=10)
        geo.raise_for_status()
        found = geo.json().get("results")
        if not found:
            return jsonify(error="Place not found."), 404
        place = found[0]
        res = requests.get("https://api.open-meteo.com/v1/forecast", timeout=10, params={
            "latitude": place["latitude"], "longitude": place["longitude"],
            "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
            "daily": "temperature_2m_max,weather_code", "timezone": "auto",
            "wind_speed_unit": "ms", "forecast_days": 5,
        })
        res.raise_for_status()
    except requests.RequestException as err:
        print("Open-Meteo error:", err)
        return jsonify(error="Weather service unavailable. Try again later."), 502
    data = res.json()
    now, daily = data["current"], data["daily"]
    days = [{"date": d[5:], "temp": round(t), "desc": describe(c)}
            for d, t, c in zip(daily["time"], daily["temperature_2m_max"], daily["weather_code"])]
    return jsonify(
        city=place["name"], country=place.get("country_code", ""),
        temp=round(now["temperature_2m"]), desc=describe(now["weather_code"]),
        humidity=now["relative_humidity_2m"], wind=now["wind_speed_10m"], days=days,
    )


@app.route("/api/weather")
def weather():
    city = request.args.get("city", "").strip()
    key = os.getenv("OPENWEATHER_API_KEY")
    if not city:
        return jsonify(error="Enter a city name."), 400
    if not key:
        return open_meteo(city)
    params = {"q": city, "appid": key, "units": "metric"}
    try:
        now = requests.get(BASE + "weather", params=params, timeout=10)
        if now.status_code == 404:
            return open_meteo(city)
        now.raise_for_status()
        later = requests.get(BASE + "forecast", params=params, timeout=10)
        later.raise_for_status()
    except requests.RequestException as err:
        status = getattr(err.response, "status_code", "no response")
        print("OpenWeatherMap failed:", status)
        return open_meteo(city)
    n = now.json()
    days = [
        {"date": i["dt_txt"][5:10], "temp": round(i["main"]["temp"]), "desc": i["weather"][0]["main"]}
        for i in later.json()["list"] if "12:00:00" in i["dt_txt"]
    ]
    return jsonify(
        city=n["name"], country=n["sys"]["country"], temp=round(n["main"]["temp"]),
        desc=n["weather"][0]["description"], humidity=n["main"]["humidity"],
        wind=n["wind"]["speed"], days=days[:5],
    )


if __name__ == "__main__":
    app.run(debug=True)