# backend/intents.py
"""
Interpretación de comandos (intents) y conexión con el módulo de automatización.

Incluye:
- Modo basado en reglas simples (palabras clave en español)
- Modo IA local con scikit-learn (USE_LOCAL_IA = True)
"""

from typing import Tuple
import json

from . import automation
from . import knowledge
from .config import USE_LOCAL_IA

# ML local (scikit-learn)
try:
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    SKLEARN_AVAILABLE = True
except ImportError:
    TfidfVectorizer = None
    LogisticRegression = None
    SKLEARN_AVAILABLE = False


def _respuesta_base(texto: str) -> Tuple[str, str]:
    return (
        "Te escuché decir: «"
        + texto
        + "». Aún no tengo una acción programada para eso, "
          "pero puedo abrir Spotify, buscar en Google, abrir carpetas o escribir texto si me lo pides 😉",
        "sin_accion",
    )


# ===============================
#  MODO REGLAS SIMPLES (backup)
# ===============================

def manejar_comando_reglas(texto: str) -> Tuple[str, str]:
    texto_l = texto.lower().strip()

    # ---- ABRIR PROGRAMAS ----
    if "spotify" in texto_l and ("abre" in texto_l or "abrir" in texto_l or "pon" in texto_l):
        ok = automation.abrir_programa("spotify")
        if ok:
            return ("Abriendo Spotify 🎵", "abrir_programa: spotify")
        else:
            return ("Intenté abrir Spotify pero no encontré la ruta configurada ", "error_spotify")

    if "word" in texto_l and ("abre" in texto_l or "abrir" in texto_l):
        ok = automation.abrir_programa("word")
        if ok:
            return ("Abriendo Word ", "abrir_programa: word")
        else:
            return ("No pude abrir Word, revisa la ruta en el código.", "error_word")

    if ("visual studio code" in texto_l or "vs code" in texto_l or "vscode" in texto_l) and (
        "abre" in texto_l or "abrir" in texto_l
    ):
        ok = automation.abrir_programa("vs_code")
        if ok:
            return ("Abriendo Visual Studio Code ", "abrir_programa: vs_code")
        else:
            return ("No pude abrir VS Code, revisa la ruta configurada.", "error_vscode")

    if "chrome" in texto_l and ("abre" in texto_l or "abrir" in texto_l):
        ok = automation.abrir_programa("chrome")
        if ok:
            return ("Abriendo Chrome ", "abrir_programa: chrome")
        else:
            return ("No encontré la ruta de Chrome, revísala en el código.", "error_chrome")

    # ---- BUSCAR EN GOOGLE ----
    if "busca" in texto_l and "google" in texto_l:
        parte = texto_l.split("busca", 1)[1]
        parte = parte.replace("en google", "").replace("en el google", "").strip()
        query = parte if parte else texto
        automation.buscar_en_google(query)
        return (f"Buscando “{query}” en Google ", f"buscar_google: {query}")

    # ---- ABRIR YOUTUBE ----
    if "abre youtube" in texto_l or "abre el youtube" in texto_l:
        automation.abrir_url("https://www.youtube.com")
        return ("Abriendo YouTube ", "abrir_url: youtube")

    if "pon" in texto_l and "youtube" in texto_l:
        parte = texto_l.split("pon", 1)[1]
        parte = parte.replace("en youtube", "").strip()
        query = parte if parte else "lofi hip hop"
        automation.abrir_youtube_busqueda(query)
        return (f"Buscando “{query}” en YouTube ", f"abrir_youtube_busqueda: {query}")

    # ---- ESCRIBIR TEXTO ----
    if texto_l.startswith("escribe "):
        texto_a_escribir = texto[len("escribe "):]
        automation.escribir_texto(texto_a_escribir)
        return (f"Voy a escribir: “{texto_a_escribir}” ", f"escribir_texto: {texto_a_escribir}")

    # ---- ABRIR CARPETA ----
    if "abre la carpeta" in texto_l or "abre carpeta" in texto_l:
        idx = texto_l.find("carpeta")
        ruta = texto[idx + len("carpeta"):].strip().strip("\\'\"")
        ruta = ruta.strip('"').strip("'")
        if ruta:
            ok = automation.abrir_carpeta(ruta)
            if ok:
                return (f"Abriendo la carpeta: {ruta} ", f"abrir_carpeta: {ruta}")
            else:
                return (f"No pude abrir la carpeta {ruta}. Revisa que la ruta exista.", "error_carpeta")
        else:
            return ("Dime qué carpeta abrir, por ejemplo: “abre la carpeta C:/Users/TuUsuario/Desktop”", "sin_accion")

    # ---- ABRIR ARCHIVO ----
    if "abre el archivo" in texto_l or "abre archivo" in texto_l:
        idx = texto_l.find("archivo")
        ruta = texto[idx + len("archivo"):].strip().strip("\\'\"")
        ruta = ruta.strip('"').strip("'")
        if ruta:
            ok = automation.abrir_archivo(ruta)
            if ok:
                return (f"Abriendo el archivo: {ruta} ", f"abrir_archivo: {ruta}")
            else:
                return (f"No pude abrir el archivo {ruta}. Revisa que la ruta exista.", "error_archivo")
        else:
            return ("Dime qué archivo abrir, por ejemplo: “abre el archivo C:/Users/TuUsuario/Doc.docx”", "sin_accion")

    # ---- CLIMA (regla de respaldo) ----
    if "clima" in texto_l or "tiempo" in texto_l:
        ciudad = ""
        if " en " in texto_l:
            ciudad = texto_l.split(" en ", 1)[1].strip(" ?¡!.,")
        if not ciudad or ciudad == "hoy":
            ciudad = "Ciudad de México"
        resp = knowledge.clima_ciudad(ciudad)
        return (resp, f"clima_regla: {ciudad}")

            #

    # ---- HORA (regla de respaldo) ----
    if "hora" in texto_l:
        return (automation.hora_actual_str(), "hora_regla")

    # ---- SUBIR / BAJAR VOLUMEN (regla de respaldo) ----
    if "sube el volumen" in texto_l or "súbele al volumen" in texto_l or "mas volumen" in texto_l:
        automation.volumen_up()
        return ("Subo un poco el volumen ", "volumen_up_regla")

    if "baja el volumen" in texto_l or "bájale al volumen" in texto_l or "menos volumen" in texto_l:
        automation.volumen_down()
        return ("Bajo un poco el volumen ", "volumen_down_regla")

    if "mutea" in texto_l or "silencia" in texto_l or "quita el sonido" in texto_l:
        automation.volumen_mute()
        return ("He silenciado / des-silenciado el sonido ", "volumen_mute_regla")

    # ---- CHISTE (regla de respaldo) ----
    if "chiste" in texto_l:
        texto_chiste = knowledge.chiste_aleatorio()
        return (texto_chiste, "chiste_regla")

    # ---- MÚSICA (regla de respaldo, más estricta) ----
    texto_plano = texto_l.strip()

    if texto_plano in [
        "siguiente canción",
        "siguiente cancion",
        "pon la siguiente canción",
        "pon la siguiente cancion",
        "canción siguiente",
        "cancion siguiente",
        "cambia de canción",
        "cambia de cancion",
    ]:
        automation.media_siguiente()
        return ("Paso a la siguiente canción ", "media_next_regla")

    if texto_plano in [
        "canción anterior",
        "cancion anterior",
        "anterior canción",
        "anterior cancion",
        "regresa la canción",
        "regresa la cancion",
    ]:
        automation.media_anterior()
        return ("Regreso a la canción anterior ", "media_prev_regla")

    if texto_plano in [
        "pausa la música",
        "pausa la musica",
        "pausa la canción",
        "pausa la cancion",
        "reanuda la música",
        "reanuda la musica",
        "play pausa",
    ]:
        automation.media_play_pause()
        return ("Play/Pausa de la reproducción ", "media_play_regla")

    # ---- RESPUESTA POR DEFECTO ----
    return _respuesta_base(texto)


# ============================
#  MODO IA LOCAL (scikit-learn)
# ============================

local_vectorizer = None
local_clf = None
local_intents = None  # mapping de etiqueta -> acción


def cargar_modelo_local_ml():
    """
    Carga un modelo pequeño de clasificación de intención usando TF-IDF + Regresión Logística.
    """
    global local_vectorizer, local_clf, local_intents
    if not SKLEARN_AVAILABLE:
        print("[IA LOCAL] scikit-learn no está instalado, usando solo reglas simples.")
        return

    if local_vectorizer is not None and local_clf is not None:
        return

    print("[IA LOCAL] Entrenando modelo de intención (TF-IDF + LogisticRegression)...")

    ejemplos = [
        # SALUDOS
        ("hola", "saludo"),
        ("holi", "saludo"),
        ("que onda", "saludo"),
        ("buenas", "saludo"),
        ("hola asistente", "saludo"),
        ("buenos días", "saludo"),
        ("buenas tardes", "saludo"),
        ("buenas noches", "saludo"),
        ("hey", "saludo"),
        ("holaaa", "saludo"),

        # CHISTES
        ("cuéntame un chiste", "chiste"),
        ("cuentame un chiste", "chiste"),
        ("dime un chiste", "chiste"),
        ("hazme reír", "chiste"),
        ("quiero un chiste", "chiste"),
        ("estoy aburrida cuéntame un chiste", "chiste"),
        ("chiste", "chiste"),

        # CLIMA
        ("qué clima hace hoy", "clima"),
        ("cómo está el clima", "clima"),
        ("qué clima hace en toluca", "clima"),
        ("dime el clima de ciudad de méxico", "clima"),
        ("qué tiempo hace en madrid", "clima"),
        ("que clima hace hoy", "clima"),
        ("como esta el clima", "clima"),
        ("que clima hace en toluca", "clima"),
        ("que clima hay en toluca", "clima"),

        # WIKI / PREGUNTAS GENERALES
        ("qué es la fotosíntesis", "wiki"),
        ("qué fue la revolución francesa", "wiki"),
        ("qué fue la segunda guerra mundial", "wiki"),
        ("explícame qué es un agujero negro", "wiki"),
        ("qué es la revolución mexicana", "wiki"),

        # COMANDOS PC
        ("abre spotify", "abrir_spotify"),
        ("pon música en spotify", "abrir_spotify"),
        ("abre la música en spotify", "abrir_spotify"),

        ("abre chrome", "abrir_chrome"),
        ("abre el navegador", "abrir_chrome"),
        ("abre google chrome", "abrir_chrome"),

        ("abre word", "abrir_word"),
        ("abre el word", "abrir_word"),

        ("abre visual studio code", "abrir_vscode"),
        ("abre vs code", "abrir_vscode"),
        ("abre vscode", "abrir_vscode"),

        ("busca gatitos en google", "buscar_google"),
        ("búscame algo en google", "buscar_google"),
        ("quiero buscar en google fotos de perritos", "buscar_google"),

        ("pon música lofi en youtube", "youtube_busqueda"),
        ("abre un video de lofi en youtube", "youtube_busqueda"),
        ("busca videos de estudio en youtube", "youtube_busqueda"),

        ("escribe hola amor cómo estás", "escribir_texto"),
        ("escribe un mensaje para mi novio", "escribir_texto"),
        ("escribe lo que te dicte", "escribir_texto"),

        # HORA
        ("qué hora es", "hora"),
        ("dime la hora", "hora"),
        ("me dices la hora", "hora"),
        ("qué hora traes", "hora"),
        ("que hora es ahora", "hora"),

        # CONTROLES DE VOLUMEN
        ("sube el volumen", "volumen_up"),
        ("súbele al volumen", "volumen_up"),
        ("más volumen", "volumen_up"),
        ("mas volumen", "volumen_up"),
        ("baja el volumen", "volumen_down"),
        ("bájale al volumen", "volumen_down"),
        ("menos volumen", "volumen_down"),
        ("mutea el sonido", "volumen_mute"),
        ("silencia el sonido", "volumen_mute"),
        ("quita el sonido", "volumen_mute"),

        # CONTROLES DE MÚSICA
        ("pon la siguiente canción", "media_next"),
        ("siguiente canción", "media_next"),
        ("canción siguiente", "media_next"),
        ("pon la siguiente cancion", "media_next"),
        ("siguiente cancion", "media_next"),
        ("cancion siguiente", "media_next"),
        ("cambia de canción", "media_next"),
        ("cambia de cancion", "media_next"),

        ("pon la anterior canción", "media_prev"),
        ("canción anterior", "media_prev"),
        ("regresa la canción", "media_prev"),
        ("pon la anterior cancion", "media_prev"),
        ("cancion anterior", "media_prev"),
        ("regresa la cancion", "media_prev"),

        ("pausa la música", "media_play"),
        ("pausa la musica", "media_play"),
        ("pausa la canción", "media_play"),
        ("pausa la cancion", "media_play"),
        ("reanuda la música", "media_play"),
        ("reanuda la musica", "media_play"),
        ("play pausa", "media_play"),
    ]

    textos = [t for t, _ in ejemplos]
    etiquetas = [e for _, e in ejemplos]

    local_intents = {
        "saludo": ("saludo", None),
        "chiste": ("chiste", None),
        "clima": ("clima", None),
        "wiki": ("wiki", None),

        "abrir_spotify": ("abrir_programa", "spotify"),
        "abrir_chrome": ("abrir_programa", "chrome"),
        "abrir_word": ("abrir_programa", "word"),
        "abrir_vscode": ("abrir_programa", "vs_code"),
        "buscar_google": ("buscar_google", None),
        "youtube_busqueda": ("abrir_youtube_busqueda", None),
        "escribir_texto": ("escribir_texto", None),

        "hora": ("hora", None),
        "volumen_up": ("volumen_up", None),
        "volumen_down": ("volumen_down", None),
        "volumen_mute": ("volumen_mute", None),
        "media_next": ("media_next", None),
        "media_prev": ("media_prev", None),
        "media_play": ("media_play", None),
    }

    globals()["local_intents"] = local_intents  # aseguramos que el global se actualiza

    local_vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    X = local_vectorizer.fit_transform(textos)

    local_clf = LogisticRegression(max_iter=1000)
    local_clf.fit(X, etiquetas)

    globals()["local_vectorizer"] = local_vectorizer
    globals()["local_clf"] = local_clf

    print("[IA LOCAL] Modelo de intención listo.")


def predecir_intencion_local(texto: str) -> Tuple[str, float]:
    """
    Devuelve (etiqueta_intent, confianza).
    Si la confianza es baja, devolvemos ("sin_accion", confianza).
    """
    if not SKLEARN_AVAILABLE:
        return "sin_accion", 0.0

    if local_vectorizer is None or local_clf is None:
        cargar_modelo_local_ml()

    if local_vectorizer is None or local_clf is None:
        return "sin_accion", 0.0

    Xq = local_vectorizer.transform([texto.lower()])
    probs = local_clf.predict_proba(Xq)[0]
    idx = probs.argmax()
    etiqueta = local_clf.classes_[idx]
    conf = float(probs[idx])

    if conf < 0.40:
        return "sin_accion", conf

    return etiqueta, conf


def manejar_comando_local_ml(texto: str) -> Tuple[str, str]:
    """
    Usa el modelo local de ML para decidir qué hacer.
    Si no reconoce, cae a las reglas simples.
    """
    if not SKLEARN_AVAILABLE or not USE_LOCAL_IA:
        return manejar_comando_reglas(texto)

    texto_l = texto.lower()
   # ⭐⭐ FORZAR WIKIPEDIA ANTES DEL MODELO IA ⭐⭐
    if (
        "qué es" in texto_l or "que es" in texto_l or
        "qué fue" in texto_l or "que fue" in texto_l or
        "quién fue" in texto_l or "quien fue" in texto_l or
        "quién es" in texto_l or "quien es" in texto_l or
        "qué son" in texto_l or "que son" in texto_l or
        "explícame" in texto_l or "explicame" in texto_l
    ):
        resp = knowledge.explicacion_wiki(texto)
        return (resp, "wiki_forzado")
    
    # 🔹 Si menciona clima/tiempo, forzamos la intención de clima
    if "clima" in texto_l or "tiempo" in texto_l:
        ciudad = ""
        if " en " in texto_l:
            ciudad = texto_l.split(" en ", 1)[1].strip(" ?¡!.,")
        if not ciudad or ciudad == "hoy":
            ciudad = "Ciudad de México"
        resp = knowledge.clima_ciudad(ciudad)
        return (resp, f"clima_forzado: {ciudad}")

    etiqueta, conf = predecir_intencion_local(texto)

    if etiqueta == "sin_accion":
        return manejar_comando_reglas(texto)

    accion, default_param = local_intents.get(etiqueta, ("sin_accion", None))

    if accion == "abrir_programa":
        programa = default_param
        ok = automation.abrir_programa(programa)
        if ok:
            return (f"(IA local {conf:.2f}) Abriendo {programa} ", f"abrir_programa: {programa}")
        else:
            return (f"(IA local {conf:.2f}) Intenté abrir {programa}, pero no encontré la ruta.", "error_abrir_programa")

    elif accion == "buscar_google":
        texto_l = texto.lower()
        if "busca" in texto_l and "google" in texto_l:
            parte = texto_l.split("busca", 1)[1]
            parte = parte.replace("en google", "").replace("en el google", "").strip()
            query = parte if parte else texto
        else:
            query = texto
        automation.buscar_en_google(query)
        return (f"(IA local {conf:.2f}) Buscando “{query}” en Google ", f"buscar_google: {query}")

    elif accion == "abrir_youtube_busqueda":
        texto_l = texto.lower()
        if "youtube" in texto_l:
            parte = texto_l.replace("youtube", "")
            parte = parte.replace("en", "").replace("pon", "").replace("abre", "")
            query = parte.strip() or "lofi hip hop"
        else:
            query = texto
        automation.abrir_youtube_busqueda(query)
        return (f"(IA local {conf:.2f}) YouTube con “{query}” ", f"abrir_youtube_busqueda: {query}")

    elif accion == "escribir_texto":
        if texto.lower().startswith("escribe "):
            t = texto[len("escribe "):]
        else:
            t = texto
        automation.escribir_texto(t)
        return (f"(IA local {conf:.2f}) Voy a escribir: “{t}” ", f"escribir_texto: {t}")

    elif accion == "saludo":
        return ("Hola Xca 💗 estoy aquí contigo, ¿qué necesitas?", "saludo")

    elif accion == "chiste":
        texto_chiste = knowledge.chiste_aleatorio()
        return (texto_chiste, "chiste")

    elif accion == "clima":
        texto_l = texto.lower()
        ciudad = ""
        if " en " in texto_l:
            ciudad = texto_l.split(" en ", 1)[1].strip()
        if not ciudad:
            ciudad = "Ciudad de México"
        resp = knowledge.clima_ciudad(ciudad)
        return (resp, f"clima: {ciudad}")

    elif accion == "wiki":
        resp = knowledge.explicacion_wiki(texto)
        return (resp, "wiki")

    elif accion == "hora":
        texto_hora = automation.hora_actual_str()
        return (texto_hora, "hora")

    elif accion == "volumen_up":
        ok = automation.volumen_up()
        if ok:
            return ("Subo un poco el volumen", "volumen_up")
        else:
            return ("Intenté subir el volumen, pero algo falló ", "error_volumen_up")

    elif accion == "volumen_down":
        ok = automation.volumen_down()
        if ok:
            return ("Bajo un poco el volumen", "volumen_down")
        else:
            return ("Intenté bajar el volumen, pero algo falló ", "error_volumen_down")

    elif accion == "volumen_mute":
        ok = automation.volumen_mute()
        if ok:
            return ("He silenciado / des-silenciado el sonido ", "volumen_mute")
        else:
            return ("Intenté mutear el sonido, pero algo falló ", "error_volumen_mute")

    elif accion == "media_next":
        ok = automation.media_siguiente()
        if ok:
            return ("Paso a la siguiente canción ", "media_next")
        else:
            return ("Intenté cambiar de canción pero algo falló ", "error_media_next")

    elif accion == "media_prev":
        ok = automation.media_anterior()
        if ok:
            return ("Regreso a la canción anterior ", "media_prev")
        else:
            return ("Intenté ir a la canción anterior pero algo falló ", "error_media_prev")

    elif accion == "media_play":
        ok = automation.media_play_pause()
        if ok:
            return ("Play/Pausa de la reproducción ", "media_play")
        else:
            return ("Intenté pausar/reanudar la música pero algo falló ", "error_media_play")

    return manejar_comando_reglas(texto)


# ==========================
#  ENTRADA ÚNICA
# ==========================

def manejar_comando(texto: str) -> Tuple[str, str]:
    """
    Punto de entrada único:
    - Si USE_LOCAL_IA es True -> usa modelo local de ML
    - Si no, usa reglas simples
    """
    if USE_LOCAL_IA:
        return manejar_comando_local_ml(texto)
    else:
        return manejar_comando_reglas(texto)
