import base64
from dataclasses import dataclass
import datetime
import json
import math
import os
import random
import re
import sqlite3
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Callable, Dict, List, Optional

import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except Exception:
    Groq = None
    GROQ_AVAILABLE = False

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    page_icon="🔺",
    layout="wide",
    initial_sidebar_state="expanded",
)

PIN_SECRETO = "2805"
DB_PATH = "titan_prometheus.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422
DEFAULT_ULTRON_VOICE_ID = "N21VS1w4EtoT3dr4e0WO"
DEFAULT_JARVIS_VOICE_ID = "IKne3meq5aSn9XLyUdCD"

MODOS_NUCLEO = ["ULTRÓN", "PROMETHEUS", "JARVIS"]

PERFILES_VOZ = {
    "ULTRÓN": {"rate": 0.91, "pitch": 0.78},
    "PROMETHEUS": {"rate": 0.97, "pitch": 0.88},
    "JARVIS": {"rate": 0.98, "pitch": 0.86},
}

IDIOMAS = {
    "Español (es-CL)": {"code": "es-CL", "nombre": "español (Chile)"},
    "English (en-US)": {"code": "en-US", "nombre": "English"},
    "Français (fr-FR)": {"code": "fr-FR", "nombre": "français"},
    "Português (pt-BR)": {"code": "pt-BR", "nombre": "português"},
}

TEMAS = {
    "ESMERALDA TÁCTICO": {
        "primary": "#00f5a0",
        "accent": "#00d9f5",
        "bg": "#040b10",
        "sidebar": "#061118",
        "card": "rgba(0, 245, 160, 0.06)",
        "btn_text": "#040b10",
    },
    "VIOLETA NEÓN": {
        "primary": "#c77dff",
        "accent": "#4cc9f0",
        "bg": "#090512",
        "sidebar": "#0e081c",
        "card": "rgba(199, 125, 255, 0.07)",
        "btn_text": "#090512",
    },
    "CORAL SOLAR": {
        "primary": "#ff7b54",
        "accent": "#ffd166",
        "bg": "#100705",
        "sidebar": "#180b08",
        "card": "rgba(255, 123, 84, 0.07)",
        "btn_text": "#100705",
    },
    "AZUL ELÉCTRICO": {
        "primary": "#38bdf8",
        "accent": "#34d399",
        "bg": "#040a14",
        "sidebar": "#071020",
        "card": "rgba(56, 189, 248, 0.06)",
        "btn_text": "#040a14",
    },
}

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo", "ULTRÓN")
st.session_state.setdefault("idioma", "Español (es-CL)")
st.session_state.setdefault("tema", "ESMERALDA TÁCTICO")
st.session_state.setdefault("voz_activa", True)
st.session_state.setdefault("motor_voz", "Auto (ElevenLabs → Navegador)")
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("ultima_respuesta_voz", "")
st.session_state.setdefault("chat", [])
st.session_state.setdefault("bitacora", [])
st.session_state.setdefault("alerta_dolar", 0.0)
st.session_state.setdefault("alerta_uf", 0.0)
st.session_state.setdefault("noticias", [])


def leer_secreto(nombres: List[str]) -> str:
    for nombre in nombres:
        try:
            if nombre in st.secrets:
                val = str(st.secrets[nombre]).strip()
                if val:
                    return val
        except Exception:
            pass
        val_env = os.environ.get(nombre, "").strip()
        if val_env:
            return val_env
    return ""


def hora_chile() -> datetime.datetime:
    utc_now = datetime.datetime.now(datetime.timezone.utc)
    tz_chile = datetime.timezone(datetime.timedelta(hours=-3))
    return utc_now.astimezone(tz_chile)


def registrar_evento(detalle: str):
    stamp = hora_chile().strftime("%H:%M:%S")
    st.session_state["bitacora"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora"] = st.session_state["bitacora"][-30:]


def fmt_
