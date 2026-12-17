import base64
from datetime import datetime
import json
import os
import re
from urllib.parse import quote
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from duckduckgo_search import DDGS
except Exception:
    DDGS = None

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_ACCESO_DEFECTO = "lajefa"
VOZ_HOMBRE_DEFECTO = "onwK4e9ZLuTAKqWW03F9"

PROTOCOLO_ULTRON = (
    "Soy U.L.T.R.O.N, operando desde el Nodo Buin en Chile. Respuesta directa y clara para la jefa."
)

FRASES_PRESENTACION = {
    "presentate",
    "presentate por favor",
    "dime quien eres",
    "quien eres",
    "quien sos",
}

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "locale_voz": "es-CL",
        "nombre_prompt": "español",
        "saludo": "Aquí estoy, jefa. U.L.T.R.O.N activo desde Nodo Buin.",
        "sin_motor": "Recibí tu consulta «{orden}» (modo {modo}), pero no respondió ningún motor externo. Revisa GROQ_API_KEY, GEMINI_API_KEY u OPENAI_API_KEY en Secrets.",
    },
    "Inglés": {
        "codigo": "en",
        "locale_voz": "en-US",
        "nombre_prompt": "inglés (English)",
        "saludo": "Here, boss. U.L.T.R.O.N active from Buin Node.",
        "sin_motor": 'I received "{orden}" ({modo} mode), but no external engine replied right now. Check GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in Secrets.',
    },
    "Portugués": {
        "codigo": "pt",
        "locale_voz": "pt-BR",
        "nombre_prompt": "português (Português)",
        "saludo": "Aqui, chefe. U.L.T.R.O.N ativo a partir do Nó Buin.",
        "sin_motor": 'Recebi "{orden}" ({modo} mode), mas nenhum motor externo respondeu agora. Confira GROQ_API_KEY, GEMINI_API_KEY ou OPENAI_API_KEY nos Secrets.',
    },
}

MODOS_ULTRON = [
    "Biotecnología",
    "Cálculo",
    "Ingeniería",
    "Auditoría y Estrés",
    "Red / OSINT / Automatización",
    "Contraste Dramático",
]

SALUDOS_SIMPLES = {
    "hola",
    "buenas",
    "buenos dias",
    "buenas tardes",
    "buenas noches",
    "ey",
    "hey",
    "que tal",
    "hello",
    "hi",
    "oi",
    "ola",
}

TICKERS_CARTERA = ["VOO", "O", "MCD", "MS", "PG", "JNJ", "KO"]

PROMPT_ULTRON = (
    "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) para la jefa. "
    "Responde con precisión, coherencia y sin rodeos."
)

PROMPTS_MODOS = {
    "Biotecnología": "Aplica rigor científico y biológico cuando corresponda.",
    "Cálculo": "Verifica cifras, lógica y pasos con exactitud.",
    "Ingeniería": "Evalúa estructura, viabilidad y funcionamiento práctico.",
    "Auditoría y Estrés": "Revisa puntos débiles, supuestos y riesgos.",
    "Red / OSINT / Automatización": "Prioriza datos verificables y automatización práctica.",
    "Contraste Dramático": "Sé concisa y directa sin perder coherencia.",
}

ACABADOS_ESTILO = {
    "Rojo Oscuro": {
        "borde": "#991b1b",
        "fondo_banner": "#1f090d",
        "texto_acento": "#f87171",
        "boton": "#7f1d1d",
    },
    "Verde Esmeralda": {
        "borde": "#10b981",
        "fondo_banner": "#064e3b",
        "texto_acento": "#34d399",
        "boton": "#059669",
    },
    "Violeta / Ciber": {
        "borde": "#8b5cf6",
        "fondo_banner": "#1c1230",
        "texto_acento": "#c4b5fd",
        "boton": "#6d28d9",
    },
    "Titanio Oscuro": {
        "borde": "#94a3b8",
        "fondo_banner": "#1e293b",
        "texto_acento": "#e2e8f0",
        "boton": "#475569",
    },
}


def normalizar_texto_orden(texto: str) -> str:
    limpia = (texto or "").lower()
    reemplazos = {
        "á": "a",
        "é": "e",
        "í": "i",
        "ó": "o",
        "ú": "u",
        "ü": "u",
        "ñ": "n",
    }
    for orig, dest in reemplazos.items():
        limpia = limpia.replace(orig, dest)
    limpia = re.sub(r"[^\w\s]", " ", limpia)
    return re.sub(r"\s+", " ", limpia).strip()


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def obtener_hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()


def obtener_coordenadas_nodo() -> tuple[str, str, str]:
    lat = obtener_secreto("NODO_LAT", "-33.7330")
    lon = obtener_secreto("NODO_LON", "-70.7400")
    nombre = obtener_secreto("NODO_NOMBRE", "Nodo Buin · RM, Chile")
    return lat, lon, nombre

