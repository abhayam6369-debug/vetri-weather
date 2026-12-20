// The browser only talks to our own Flask server (/api/weather).
// The OpenWeather API key stays on the server.

const form = document.getElementById("search-form");
const input = document.getElementById("city-input");
const message = document.getElementById("message");
const loader = document.getElementById("loader");
const currentBox = document.getElementById("current");
const forecastSection = document.getElementById("forecast-section");
const forecastBox = document.getElementById("forecast");

function iconUrl(code) {
  return `https://openweathermap.org/img/wn/${code}@2x.png`;
}

function showMessage(text) {
  message.textContent = text;
  message.hidden = false;
}

function setTheme(condition) {
  const map = {
    Clear: "theme-clear", Clouds: "theme-clouds", Rain: "theme-rain",
    Drizzle: "theme-rain", Thunderstorm: "theme-storm", Snow: "theme-snow"
  };
  document.body.className = map[condition] || "theme-default";
}

function show(value, suffix) {
  return value === null || value === undefined ? "N/A" : `${value}${suffix}`;
}

function renderCurrent(c) {
  document.getElementById("city-name").textContent =
    c.country ? `${c.city}, ${c.country}` : c.city;
  document.getElementById("description").textContent = c.description;
  document.getElementById("temp").textContent =
    c.temp === null || c.temp === undefined ? "N/A" : `${Math.round(c.temp)}°C`;
  document.getElementById("humidity").textContent = show(c.humidity, "%");
  document.getElementById("wind").textContent = show(c.wind_speed, " m/s");
  const icon = document.getElementById("current-icon");
  icon.src = iconUrl(c.icon);
  icon.alt = c.description;
  setTheme(c.condition);
  currentBox.hidden = false;
}

function renderForecast(days) {
  forecastBox.innerHTML = "";
  days.forEach((day, i) => {
    const date = new Date(day.date + "T12:00:00").toLocaleDateString(undefined, {
      weekday: "short", day: "numeric", month: "short"
    });
    const card = document.createElement("div");
    card.className = "day";
    card.style.animationDelay = `${i * 0.08}s`;
    card.innerHTML = `
      <p class="date"></p>
      <img alt="">
      <p class="t"></p>
      <p class="d"></p>`;
    // textContent keeps API data from being treated as HTML
    card.querySelector(".date").textContent = date;
    card.querySelector("img").src = iconUrl(day.icon);
    card.querySelector("img").alt = day.description;
    card.querySelector(".t").textContent =
      day.temp === null || day.temp === undefined ? "N/A" : `${Math.round(day.temp)}°C`;
    card.querySelector(".d").textContent = day.description;
    forecastBox.appendChild(card);
  });
  forecastSection.hidden = days.length === 0;
}

async function searchCity(city) {
  message.hidden = true;
  currentBox.hidden = true;
  forecastSection.hidden = true;
  loader.hidden = false;

  try {
    const response = await fetch(`/api/weather?city=${encodeURIComponent(city)}`);
    const data = await response.json();
    if (!response.ok) {
      showMessage(data.error || "Something went wrong.");
      return;
    }
    renderCurrent(data.current);
    renderForecast(data.forecast);
  } catch (err) {
    showMessage("Could not reach the app server. Is it running?");
  } finally {
    loader.hidden = true;
  }
}

form.addEventListener("submit", (event) => {
  event.preventDefault();
  const city = input.value.trim();
  if (!city) {
    currentBox.hidden = true;
    forecastSection.hidden = true;
    showMessage("Please enter a city name.");
    return;
  }
  searchCity(city);
});
