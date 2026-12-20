"""Weather App - Flask backend that talks to the OpenWeather API.

The API key lives only in the .env file and is used here on the server,
so it never appears in the HTML or JavaScript sent to the browser.
"""
import os
import time

import requests
from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request

load_dotenv()  # reads OPENWEATHER_KEY from the .env file

app = Flask(__name__)

API_KEY = os.getenv("OPENWEATHER_KEY")
CURRENT_URL = "https://api.openweathermap.org/data/2.5/weather"
FORECAST_URL = "https://api.openweathermap.org/data/2.5/forecast"
TIMEOUT = 10            # seconds
CACHE_SECONDS = 600     # keep results for 10 minutes to save API calls

cache = {}  # {"city": (timestamp, data)}


class WeatherError(Exception):
    """An error with a friendly message and an HTTP status code."""

    def __init__(self, message, status=500):
        super().__init__(message)
        self.message = message
        self.status = status


def call_api(url, city):
    """Call OpenWeather and return parsed JSON, or raise WeatherError."""
    params = {"q": city, "appid": API_KEY, "units": "metric"}
    try:
        response = requests.get(url, params=params, timeout=TIMEOUT)
    except requests.exceptions.Timeout:
        raise WeatherError("The weather service took too long to respond. Please try again.", 504)
    except requests.exceptions.ConnectionError:
        raise WeatherError("Network problem: could not reach the weather service.", 503)
    except requests.exceptions.RequestException:
        raise WeatherError("Something went wrong while contacting the weather service.", 502)

    if response.status_code == 404:
        raise WeatherError(f"City '{city}' was not found. Check the spelling and try again.", 404)
    if response.status_code == 401:
        raise WeatherError("Invalid API key. Check OPENWEATHER_KEY in your .env file "
                           "(new keys can take a couple of hours to activate).", 401)
    if response.status_code == 429:
        raise WeatherError("Too many requests. Please wait a minute and try again.", 429)
    if response.status_code != 200:
        raise WeatherError(f"Weather service error (code {response.status_code}).", 502)

    try:
        return response.json()
    except ValueError:
        raise WeatherError("Received an unreadable response from the weather service.", 502)


def parse_current(data):
    """Pull the needed fields out of the Current Weather response."""
    weather = (data.get("weather") or [{}])[0]
    main = data.get("main", {})
    return {
        "city": data.get("name", "Unknown"),
        "country": data.get("sys", {}).get("country", ""),
        "temp": main.get("temp"),
        "humidity": main.get("humidity"),
        "description": weather.get("description", "N/A"),
        "wind_speed": data.get("wind", {}).get("speed"),
        "icon": weather.get("icon", "01d"),
        "condition": weather.get("main", ""),
    }


def parse_forecast(data):
    """Pick one entry per day (the one closest to 12:00) from the 3-hour list."""
    days = {}
    for item in data.get("list", []):
        date_text = item.get("dt_txt", "")
        if len(date_text) < 19:
            continue
        date, time_part = date_text.split(" ")
        hour = int(time_part[:2])
        distance = abs(hour - 12)
        # keep the entry closest to midday for each date
        if date not in days or distance < days[date][0]:
            days[date] = (distance, item)

    forecast = []
    for date in sorted(days)[:5]:
        item = days[date][1]
        weather = (item.get("weather") or [{}])[0]
        forecast.append({
            "date": date,
            "temp": item.get("main", {}).get("temp"),
            "description": weather.get("description", "N/A"),
            "icon": weather.get("icon", "01d"),
        })
    return forecast


def get_weather(city):
    """Return current weather + forecast for a city, using the cache."""
    key = city.lower()
    cached = cache.get(key)
    if cached and time.time() - cached[0] < CACHE_SECONDS:
        return cached[1]

    current = parse_current(call_api(CURRENT_URL, city))
    forecast = parse_forecast(call_api(FORECAST_URL, city))
    result = {"current": current, "forecast": forecast}
    cache[key] = (time.time(), result)
    return result


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/weather")
def weather():
    city = request.args.get("city", "").strip()
    if not city:
        return jsonify({"error": "Please enter a city name."}), 400
    if not API_KEY:
        return jsonify({"error": "API key missing. Add OPENWEATHER_KEY to your .env file."}), 500
    try:
        return jsonify(get_weather(city))
    except WeatherError as err:
        return jsonify({"error": err.message}), err.status
    except Exception:
        return jsonify({"error": "Unexpected error. Please try again."}), 500


if __name__ == "__main__":
    app.run(debug=True)
