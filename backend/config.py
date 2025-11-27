# backend/config.py

import os

USE_OPENAI = False
USE_LOCAL_IA = True
OPENAI_MODEL = "gpt-4.1-mini"
OPENAI_SYSTEM_PROMPT = ""


# Usaremos esta constante para WeatherAPI ahora
WEATHER_API_KEY = os.getenv("WEATHER_API_KEY", "fe8cd07bc58948f3b3521216252411")
