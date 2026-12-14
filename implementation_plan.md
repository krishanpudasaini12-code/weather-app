# Implementation Plan: Weather Dashboard

## 1. Features
- Search a city; show current weather and a 5-day forecast
- Save and remove favorite cities (LocalStorage)
- Loading spinner, "city not found" fallback, mobile-responsive layout

## 2. Tech Stack
- Frontend: HTML, Tailwind CSS (CDN), JavaScript (fetch, async/await)
- Backend: Python Flask (keeps the API key private)
- API: OpenWeatherMap
- Deployment: Vercel CLI
- IDE: PyCharm

## 3. Folder Structure
```
weather-app/
├── app.py                 # Flask server and /api/weather route
├── requirements.txt
├── templates/index.html   # UI
├── public/app.js          # fetch, rendering, LocalStorage
├── .env                   # real API key (never shared)
├── .env.example
└── .gitignore
```

## 4. Data Flow
1. The user enters a city in `index.html`.
2. `app.js` calls `/api/weather?city=...`.
3. `app.py` reads the key from the environment and calls OpenWeatherMap.
4. The result returns as JSON and `app.js` renders it.

## 5. Data Storage
LocalStorage key `favorites` holds a JSON array of city names, so it survives a page refresh.

## 6. Security
The key stays in `.env` locally and in Vercel environment variables when deployed. `.env` is listed in `.gitignore`.
