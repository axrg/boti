# Asistente XCA Pro (voz + texto + control de PC)

Proyecto de asistente virtual con énfasis en Interacción Humano-Máquina:

- Interfaz tipo chat con avatar, voz (STT/TTS) y feedback visual.
- Backend en FastAPI.
- Módulo de automatización que controla tu PC (abrir programas, buscar en Google, abrir carpetas, escribir texto, etc.).
- Modo IA opcional usando OpenAI para interpretar comandos de forma más natural.

---

## 1. Requisitos

- Python 3.10+
- Windows (por el uso de `os.startfile` y rutas de ejemplo).
- Navegador moderno (para Web Speech API).

### Instalar dependencias Python

```bash
pip install -r requirements.txt
```

---

## 2. Configurar rutas de programas

Edita el archivo `backend/automation.py` y cambia `RUTAS_PROGRAMAS` para que apunten
a las rutas reales en tu máquina:

```python
RUTAS_PROGRAMAS = {
    "spotify": r"C:\\Users\\TU_USUARIO\\AppData\\Roaming\\Spotify\\Spotify.exe",
    "chrome": r"C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe",
    "word": r"C:\\Program Files\\Microsoft Office\\root\\Office16\\WINWORD.EXE",
    "vs_code": r"C:\\Users\\TU_USUARIO\\AppData\\Local\\Programs\\Microsoft VS Code\\Code.exe",
}
```

---

## 3. Ejecutar el backend

Desde la carpeta raíz del proyecto:

```bash
uvicorn backend.main:app --reload
```

El backend quedará disponible en: `http://127.0.0.1:8000`

---

## 4. Abrir el frontend

Abre el archivo `frontend/index.html` en tu navegador.

Lo ideal es usar alguna extensión tipo *Live Server* (VS Code) o servirlo
con un servidor estático simple, por ejemplo:

```bash
cd frontend
python -m http.server 5500
```

Luego entra a `http://127.0.0.1:5500/index.html` en tu navegador.

---

## 5. Uso básico (modo reglas)

En la interfaz puedes:

- Escribir cosas como:
  - `abre spotify`
  - `abre word`
  - `busca gatitos en google`
  - `abre la carpeta C:/Users/TuUsuario/Desktop`
  - `abre el archivo C:/Users/TuUsuario/Documento.docx`
  - `escribe hola amor, cómo estás?`

- O usar el botón de micrófono (si tu navegador soporta Web Speech API).

El backend interpretará el comando con reglas simples y llamará al módulo
de automatización para hacer la acción en tu PC.

---

## 6. Modo IA con OpenAI (opcional)

1. Instala la librería (ya está en `requirements.txt`):
   ```bash
   pip install openai
   ```

2. Define tu API key de OpenAI como variable de entorno:
   - En Windows (PowerShell):
     ```powershell
     setx OPENAI_API_KEY "TU_API_KEY_AQUI"
     ```

3. Edita `backend/config.py` y pon:
   ```python
   USE_OPENAI = True
   ```

4. Reinicia el backend:
   ```bash
   uvicorn backend.main:app --reload
   ```

En este modo, el archivo `intents.py` utilizará el modelo de OpenAI para
devolver un JSON estructurado con la acción a ejecutar, según el prompt
de sistema definido en `config.py`.

---

## 7. Logs y depuración

El archivo `backend/automation.log` guardará un registro simple de:
- Qué acción se ejecutó.
- Cuándo.
- Con qué parámetro.

Puedes usarlo para revisar qué hizo el asistente y depurar comportamientos.

---

## 8. Advertencias

- `pyautogui` puede escribir y mover el teclado/ratón. Haz pruebas con cuidado.
- No se incluyen acciones peligrosas (apagar PC, borrar archivos, etc.).
  Si decides añadirlas, implementa un sistema de confirmación adicional.
- Este proyecto es un prototipo educativo para uso local en tu máquina.

---

¡Disfruta extendiendo tu propio Jarvis versión XCA! 😄
