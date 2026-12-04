import datetime
import io
import json
import math
import os
import random
import re
import sqlite3
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except Exception:
    Groq = None
    GROQ_AVAILABLE = False

try:
    from PIL import Image
    PIL_AVAILABLE = True
except Exception:
    Image = None
    PIL_AVAILABLE = False

st.set_page_config(
    page_title="IA AUTÓNOMO // NODO BUIN",
    page_icon="🔺",
    layout="wide",
    initial_sidebar_state="expanded",
)

PIN_SECRETO = "2805"
DB_PATH = "jarvis_misiones.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422

NUCLEOS = ["JARVIS", "VIERNES", "NOVA", "ARTEX"]

PERFILES_VOZ = {
    "JARVIS": {"rate": 0.98, "pitch": 0.88},
    "VIERNES": {"rate": 1.05, "pitch": 1.04},
    "NOVA": {"rate": 1.02, "pitch": 1.00},
    "ARTEX": {"rate": 0.96, "pitch": 0.92},
}

IDIOMAS = {
    "Español (es-CL)": {"code": "es-CL", "nombre": "español (Chile)"},
    "English (en-US)": {"code": "en-US", "nombre": "English"},
    "Français (fr-FR)": {"code": "fr-FR", "nombre": "français"},
    "Português (pt-BR)": {"code": "pt-BR", "nombre": "português"},
    "Italiano (it-IT)": {"code": "it-IT", "nombre": "italiano"},
    "Deutsch (de-DE)": {"code": "de-DE", "nombre": "Deutsch"},
}

TEMAS = {
    "ESMERALDA TÁCTICO": {
        "primary": "#00f5a0",
        "accent": "#00d9f5",
        "bg": "#050d12",
        "card": "rgba(0, 245, 160, 0.08)",
        "btn_text": "#050d12",
    },
    "VIOLETA NEÓN": {
        "primary": "#c77dff",
        "accent": "#4cc9f0",
        "bg": "#0b0614",
        "card": "rgba(199, 125, 255, 0.09)",
        "btn_text": "#0b0614",
    },
    "CORAL SOLAR": {
        "primary": "#ff7b54",
        "accent": "#ffd1
