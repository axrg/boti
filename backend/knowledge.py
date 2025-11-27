# backend/knowledge.py
import requests
from urllib.parse import quote
from .config import WEATHER_API_KEY
import wikipedia



def chiste_aleatorio() -> str:
    chistes = [
        "¿Sabes cuál es el colmo de un programador? Tener miedo a los bugs pero amar los insectos.",
        "— Oye, ¿me ayudas con un bug?\n— Claro.\n— Ya se arregló solo.\n— …",
        "Mi código funcionó a la primera. Creo que debo estar en un universo paralelo.",
        "¿Por qué el programador confundió Halloween con Navidad? Porque OCT 31 = DEC 25.",
        "¿Cuál es el último animal que subió al arca de Noé? El del-fín. ",
        "¿Por qué el calendario está deprimido? Porque sus días están contados.",
        "¿Por qué el tamal fue al hospital? 'ta malito",
        "¿Qué pasa si tiras un pato al agua?. Nada.",
        "Mi laptop me gana al ajedrez, pero yo le gano boxeando"


    ]
    import random
    return random.choice(chistes)


from .config import WEATHER_API_KEY
import requests
from urllib.parse import quote

def clima_ciudad(ciudad: str) -> str:
    """
    Consulta el clima usando WeatherAPI (https://www.weatherapi.com/).
    Usa el endpoint: /v1/current.json
    """
    ciudad = ciudad.strip()
    if not WEATHER_API_KEY:
        return "No tengo configurada la API de clima todavía 😢. Pon tu WEATHER_API_KEY en config.py y lo intento otra vez."

    try:
        url = "http://api.weatherapi.com/v1/current.json"
        params = {
            "key": WEATHER_API_KEY,
            "q": ciudad,   # puede ser nombre de ciudad, 'Toluca', 'Toluca, Mexico', etc.
            "lang": "es",
        }
        r = requests.get(url, params=params, timeout=6)
        data = r.json()

        # WeatherAPI pone el error en la clave "error"
        if "error" in data:
            msg = data["error"].get("message", "Error desconocido")
            print("WeatherAPI error:", msg)
            return f"No pude obtener el clima de “{ciudad}”. ({msg})"

        location = data.get("location", {})
        current = data.get("current", {})

        nombre_ciudad = location.get("name", ciudad)
        region = location.get("region", "")
        pais = location.get("country", "")

        desc = current.get("condition", {}).get("text", "sin descripción")
        temp = current.get("temp_c", None)
        feels = current.get("feelslike_c", None)
        hum = current.get("humidity", None)

        partes = []

        lugar_str = nombre_ciudad
        if region:
            lugar_str += f", {region}"
        if pais:
            lugar_str += f", {pais}"

        partes.append(f"En {lugar_str} hay {desc.lower()}")

        if temp is not None:
            partes.append(f"la temperatura es de {temp:.1f}°C")
        if feels is not None:
            partes.append(f"la sensación térmica es de {feels:.1f}°C")
        if hum is not None:
            partes.append(f"y la humedad es de {hum}%")

        return ", ".join(partes) + "."
    except Exception as e:
        print("Error en clima_ciudad (WeatherAPI):", e)
        return "Tuvimos un problemita al consultar el clima 😔. Intenta de nuevo más tarde."



import wikipedia

# ponemos Wikipedia en español
wikipedia.set_lang("es")

def explicacion_wiki(pregunta: str) -> str:
    """
    Usa la librería 'wikipedia' para devolver un resumen corto en español.
    Soporta frases como:
      - quién fue justin bieber
      - qué fue la revolución francesa
      - explícame la revolución mexicana
    """
    texto = pregunta.strip().lower()
    texto = texto.strip(' "“”¿?¡!.')

    reemplazos = [
        "qué es ", "que es ",
        "qué fue ", "que fue ",
        "quién fue ", "quien fue ",
        "qué son ", "que son ",
        "qué fue la ", "que fue la ",
        "qué fue el ", "que fue el ",
        "qué es la ", "que es la ",
        "qué es el ", "que es el ",
        "explícame ", "explicame ",
        "dime qué es ", "dime que es ",
    ]

    tema = texto
    for pref in reemplazos:
        if texto.startswith(pref):
            tema = texto[len(pref):]
            break

    tema = " ".join(tema.strip().split())
    if not tema:
        tema = " ".join(texto.split())

    # versión bonita para mostrar en mensajes de error
    tema_mostrar = tema[:1].upper() + tema[1:]

    try:
        # auto_suggest y redirect ayudan un montón:
        # - "justin biber" -> "Justin Bieber"
        # - redirecciones a la página correcta
        resumen = wikipedia.summary(
            tema,
            sentences=2,
            auto_suggest=True,
            redirect=True
        )

        # por si llegara muy largo
        if len(resumen) > 700:
            resumen = resumen[:700] + "..."
        return resumen

    except Exception as e:
        print("Error en explicacion_wiki (wikipedia lib):", e)
        return (
            f"No encontré algo claro sobre “{tema_mostrar}” en Wikipedia. "
            "Pero puedo explicarte otra cosa si quieres 💙."
        )
