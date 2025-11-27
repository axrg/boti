# backend/automation.py
"""
Módulo de automatización: aquí se ejecutan las acciones reales
sobre la computadora (abrir programas, escribir texto, abrir URLs, etc.).
"""
import os
import subprocess
import webbrowser
import time
from urllib.parse import quote_plus
from datetime import datetime
import ctypes
import datetime


import pyautogui

# Ajusta estas rutas a tu sistema Windows
RUTAS_PROGRAMAS = {
    "spotify": r"C:\Users\Xcaret\AppData\Roaming\Spotify\Spotify.exe",
    "chrome": r"comC:\Program Files\Google\Chrome\Application\chrome.exe",
    "word": r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE",
    "vs_code": r"C:\Users\TU_USUARIO\AppData\Local\Programs\Microsoft VS Code\Code.exe",
}

LOG_FILE = os.path.join(os.path.dirname(__file__), "automation.log")


def log_action(action: str, detail: str = "") -> None:
    """
    Guarda un registro sencillo de las acciones ejecutadas.
    """
    try:
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{ts}] {action} | {detail}\n")
    except Exception as e:
        print("Error al escribir en el log:", e)


def abrir_programa(nombre_programa: str) -> bool:
    nombre_programa = nombre_programa.lower()
    ruta = RUTAS_PROGRAMAS.get(nombre_programa)
    if ruta and os.path.exists(ruta):
        try:
            subprocess.Popen([ruta])
            log_action("abrir_programa", nombre_programa)
            return True
        except Exception as e:
            print(f"Error al abrir {nombre_programa}: {e}")
            log_action("error_abrir_programa", f"{nombre_programa}: {e}")
            return False
    else:
        print(f"Ruta no encontrada para {nombre_programa}")
        log_action("ruta_no_encontrada", nombre_programa)
        return False


def buscar_en_google(query: str) -> None:
    url = "https://www.google.com/search?q=" + quote_plus(query)
    webbrowser.open(url)
    log_action("buscar_google", query)


def abrir_url(url: str) -> None:
    webbrowser.open(url)
    log_action("abrir_url", url)


def escribir_texto(texto: str, delay_focus: float = 1.5) -> None:
    """
    Escribe texto en la ventana activa usando el teclado virtual.
    delay_focus: segundos para que te dé tiempo de seleccionar la ventana.
    """
    log_action("escribir_texto", texto[:100])
    time.sleep(delay_focus)
    pyautogui.typewrite(texto, interval=0.03)


def abrir_carpeta(ruta: str) -> bool:
    """
    Abre una carpeta usando el explorador de archivos.
    """
    try:
        if os.path.isdir(ruta):
            os.startfile(ruta)
            log_action("abrir_carpeta", ruta)
            return True
        else:
            log_action("carpeta_no_encontrada", ruta)
            return False
    except Exception as e:
        log_action("error_abrir_carpeta", f"{ruta}: {e}")
        return False


def abrir_archivo(ruta: str) -> bool:
    """
    Abre un archivo con la aplicación asociada por defecto.
    """
    try:
        if os.path.exists(ruta):
            os.startfile(ruta)
            log_action("abrir_archivo", ruta)
            return True
        else:
            log_action("archivo_no_encontrado", ruta)
            return False
    except Exception as e:
        log_action("error_abrir_archivo", f"{ruta}: {e}")
        return False


def abrir_youtube_busqueda(query: str) -> None:
    """
    Abre YouTube con una búsqueda específica.
    """
    url = "https://www.youtube.com/results?search_query=" + quote_plus(query)
    webbrowser.open(url)
    log_action("abrir_youtube_busqueda", query)


# ========= CONTROLES MULTIMEDIA Y VOLUMEN (Windows) =========

# Códigos de teclas virtuales de Windows
VK_MEDIA_NEXT_TRACK = 0xB0
VK_MEDIA_PREV_TRACK = 0xB1
VK_MEDIA_PLAY_PAUSE = 0xB3
VK_VOLUME_MUTE = 0xAD
VK_VOLUME_DOWN = 0xAE
VK_VOLUME_UP = 0xAF

def _press_vk(vk_code: int):
    """
    Envía una pulsación de tecla multimedia/volumen usando la API de Windows.
    """
    user32 = ctypes.WinDLL("user32", use_last_error=True)
    # key down
    user32.keybd_event(vk_code, 0, 0, 0)
    # key up
    user32.keybd_event(vk_code, 0, 2, 0)


def media_siguiente():
    """Pasa a la siguiente canción/pista."""
    try:
        _press_vk(VK_MEDIA_NEXT_TRACK)
        return True
    except Exception as e:
        print("Error en media_siguiente:", e)
        return False


def media_anterior():
    """Regresa a la canción/pista anterior."""
    try:
        _press_vk(VK_MEDIA_PREV_TRACK)
        return True
    except Exception as e:
        print("Error en media_anterior:", e)
        return False


def media_play_pause():
    """Play/Pause de la reproducción actual."""
    try:
        _press_vk(VK_MEDIA_PLAY_PAUSE)
        return True
    except Exception as e:
        print("Error en media_play_pause:", e)
        return False


def volumen_up():
    """Sube un poco el volumen."""
    try:
        _press_vk(VK_VOLUME_UP)
        return True
    except Exception as e:
        print("Error en volumen_up:", e)
        return False


def volumen_down():
    """Baja un poco el volumen."""
    try:
        _press_vk(VK_VOLUME_DOWN)
        return True
    except Exception as e:
        print("Error en volumen_down:", e)
        return False


def volumen_mute():
    """Mutea / desmutea el volumen."""
    try:
        _press_vk(VK_VOLUME_MUTE)
        return True
    except Exception as e:
        print("Error en volumen_mute:", e)
        return False


# ========= HORA ACTUAL =========

def hora_actual_str() -> str:
    """
    Devuelve la hora actual en formato bonito para decirla en voz.
    """
    ahora = datetime.datetime.now()
    # Ej: "Son las 20:07"
    return ahora.strftime("Son las %H:%M")
