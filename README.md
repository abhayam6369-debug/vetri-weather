# Weather Now – Weather App with Live OpenWeather API

## Introduction
Weather Now is a responsive weather dashboard. Type a city name to see its
real-time weather (temperature in °C, humidity, wind speed, description and icon)
and a 5-day forecast. A small Python (Flask) server calls the OpenWeather
Current Weather and 5-Day Forecast APIs, so the API key stays private in a
`.env` file and never reaches the browser. Results are cached for 10 minutes to
stay within the free API limit.

## Project structure
```
weather-app/
├── app.py              # Flask server + OpenWeather calls
├── requirements.txt
├── .env.example        # copy to .env and add your key
├── .gitignore          # contains .env
├── templates/index.html
└── static/
    ├── style.css
    └── script.js
```

## Required Python packages
- Flask – serves the web page and the `/api/weather` route
- requests – calls the OpenWeather API
- python-dotenv – loads the API key from `.env`

Install them with:
```
pip install -r requirements.txt
```

## How to create an OpenWeather account
1. Go to https://openweathermap.org and click **Sign In → Create an Account**.
2. Fill in the form, accept the terms and click **Create Account**.
3. Confirm your email address using the link OpenWeather sends you.

## How to obtain an API key
1. Sign in and open your profile menu → **My API keys**
   (or visit https://home.openweathermap.org/api_keys).
2. A default key is already created. You can also name a new key and click **Generate**.
3. Copy the key. The free plan is enough for this project.

> A new key can take up to a couple of hours to activate. Until then the app
> will show an "Invalid API key" message.

## How to configure the `.env` file
1. In the project folder, copy `.env.example` to `.env`
   (Windows: `copy .env.example .env`, macOS/Linux: `cp .env.example .env`).
2. Open `.env` and replace the placeholder:
```
OPENWEATHER_KEY=your_key_here
```
3. Never share this file or commit it. `.env` is already listed in `.gitignore`.

## How to run the application
```
# optional but recommended: create a virtual environment
python -m venv venv
venv\Scripts\activate          # Windows
source venv/bin/activate       # macOS / Linux

pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000 in your browser, enter a city name and click **Search**.

## Error messages handled
- Empty city input
- City not found (404)
- Invalid API key (401)
- Network or timeout problems
- Other API errors (rate limit, server errors)
