# Troubleshooting History
1. ModuleNotFoundError: 'requests'. Cause: packages missing in the interpreter. Fix: installed them with that interpreter's pip.
2. "No Python interpreter configured". Fix: selected PyCharmHome\.venv.
3. OpenWeatherMap returned 401. Cause: .env had a placeholder, not a real API key. Fix: added Open-Meteo as a backup source.
4. Vercel "project already exists". Fix: used the name weather-app-krishan.
