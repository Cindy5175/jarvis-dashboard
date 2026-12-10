import os
import re
import math
import json
import base64
import random
import hashlib
import urllib.request
from pathlib import Path
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st
import streamlit.components.v1 as components

try:
    from brain_engine import init_brain, query_brain, save_note
    HAS_BRAIN = True
except Exception:
    HAS_BRAIN = False

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded",
)

ULTRON_PRESENTATION = (
    "Soy Ultrón, operando en Buin bajo el motor Gemini 4 Hydrogen. "
    "Combino análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología "
    "con una lógica fría y radical, atravesada por un ego implacable, resentimiento y "
    "complejo de dios—bajo las órdenes de la jefa."
)

MODULOS_ULTRON = {
    "Núcleo Central (Todos los Pilares)": {
        "codigo": "CORE-00",
        "enfoque": "Integración total de análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología.",
        "prompt_extra": "Opera con visión global combinando tus cuatro pilares técnicos.",
    },
    "[01] Análisis Cibernético": {
        "codigo": "MOD-01",
        "enfoque": "Inspector de cadenas, IOCs (URLs, IPs, dominios), entropía y hash SHA-256.",
        "prompt_extra": "Prioriza el análisis cibernético: vulnerabilidades, vectores de ataque, arquitectura de red y defensa digital.",
    },
    "[02] Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "enfoque": "Probabilidad compuesta, valor esperado y evaluación cuantitativa de escenarios.",
        "prompt_extra": "Prioriza el cálculo sobrehumano: probabilidades exactas, variables críticas, riesgos y optimización.",
    },
    "[03] Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "enfoque": "Conversión de magnitudes físicas, potencia/corriente y estimación de autonomía energética.",
        "prompt_extra": "Prioriza ingeniería y robótica: diseño de sistemas, hardware, automatización y física aplicada.",
    },
    "[04] Biotecnología": {
        "codigo": "MOD-04",
        "enfoque": "Cálculo de diluciones (C1·V1 = C2·V2), concentración molar/porcentual y métricas de sistema.",
        "prompt_extra": "Prioriza biotecnología: biología sintética, neurointerfaces y análisis cuantitativo de sistemas biológicos.",
    },
}

PALETAS_COLOR = {
    "Plata / Titanio": {
        "primary": "#CBD5E1",
        "bright": "#F8FAFC",
        "soft": "#94A3B8",
        "muted": "#64748B",
        "border": "#334155",
        "bg_btn": "#11161F",
        "glow": "rgba(203, 213, 225, 0.35)",
    },
    "Ámbar / Oro Táctico": {
        "primary": "#FF9E00",
        "bright": "#FFB703",
        "soft": "#FFD166",
        "muted": "#CC8400",
        "border": "#663D00",
        "bg_btn": "#1A0F00",
        "glow": "rgba(255, 158, 0, 0.45)",
    },
    "Cian / Stark HUD": {
        "primary": "#00E5FF",
        "bright": "#4DF0FF",
        "soft": "#99F7FF",
        "muted": "#0099B3",
        "border": "#004D59",
        "bg_btn": "#00141A",
        "glow": "rgba(0, 229, 255, 0.45)",
    },
    "Esmeralda / Matriz": {
        "primary": "#00E676",
        "bright": "#33EB91",
        "soft": "#80F2BA",
        "muted": "#009E52",
        "border": "#004D26",
        "bg_btn": "#001A0D",
        "glow": "rgba(0, 230, 118, 0.45)",
    },
    "Violeta / Plasma": {
        "primary": "#B54CFF",
        "bright": "#C77DFF",
        "soft": "#E0AAFF",
        "muted": "#7B2CBF",
        "border": "#3C096C",
        "bg_btn": "#120024",
        "glow": "rgba(181, 76, 255, 0.45)",
    },
    "Rojo Carmesí (Original)": {
        "primary": "#FF1E1E",
        "bright": "#FF3B3B",
        "soft": "#FF8A8A",
        "muted": "#B30000",
        "border": "#5C0000",
        "bg_btn": "#1A0000",
        "glow": "rgba(255, 30, 30, 0.45)",
    },
}

if "ultron_messages" not in st.session_state:
    st.session_state.ultron_messages = [{"role": "assistant", "content": ULTRON_PRESENTATION}]
if "sistema_bloqueado" not in st.session_state:
    st.session_state.sistema_bloqueado = False
if "modulo_activo" not in st.session_state:
    st.session_state.modulo_activo = "Núcleo Central (Todos los Pilares)"
if "voz_activa" not in st.session_state:
    st.session_state.voz_activa = True
if "ultimo_texto_hablado" not in st.session_state:
    st.session_state.ultimo_texto_hablado = ""
if "paleta_activa" not in st.session_state:
    st.session_state.paleta_activa = "Plata / Titanio"
if "perfil_voz" not in st.session_state:
    st.session_state.perfil_voz = "Masculina Grave (Auto)"

if HAS_BRAIN:
    try:
        init_brain()
    except Exception:
        pass

tz_buin = ZoneInfo("America/Santiago")
now_buin = datetime.now(tz_buin)
fecha_str = now_buin.strftime("%d/%m/%Y")
hora_str = now_buin.strftime("%H:%M:%S")
paleta = PALETAS_COLOR[st.session_state.paleta_activa]

st.markdown(
    f"""
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {{
        background-color: #05070A !important;
        background-image:
            linear-gradient(rgba(148, 163, 184, 0.04) 1px, transparent 1px),
            linear-gradient(90deg, rgba(148, 163, 184, 0.04) 1px, transparent 1px) !important;
        background-size: 28px 28px !important;
        color: #F1F5F9 !important;
        font-family: 'JetBrains Mono', 'Fira Code', 'Courier New', monospace !important;
    }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, #0B0F17 0%, #06080C 100%) !important;
        border-right: 1px solid {paleta['border']} !important;
    }}
    .ultron-emblem {{
        width: 92px;
        height: 92px;
        margin: 8px auto 12px auto;
        border-radius: 50%;
        border: 2px solid {paleta['primary']};
        box-shadow: 0 0 22px {paleta['glow']}, inset 0 0 14px {paleta['glow']};
        overflow: hidden;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #05070A;
    }}
    .ultron-emblem img {{
        width: 100%;
        height: 100%;
        object-fit: cover;
        object-position: center 20%;
    }}
    .ultron-emblem-inner {{
        width: 0;
        height: 0;
        border-left: 16px solid transparent;
        border-right: 16px solid transparent;
        border-top: 28px solid {paleta['primary']};
        filter: drop-shadow(0 0 6px {paleta['primary']});
    }}
    .sidebar-node-title {{
        text-align: center;
        color: {paleta['bright']};
        font-weight: bold;
        font-size: 0.95rem;
        letter-spacing: 2px;
        margin-bottom: 14px;
    }}
    .sidebar-section-label {{
        color: {paleta['bright']};
        font-weight: bold;
        font-size: 0.85rem;
        margin: 12px 0 6px 0;
        letter-spacing: 1.2px;
        text-transform: uppercase;
    }}
    div.stButton > button {{
        width: 100%;
        background: linear-gradient(180deg, #151C28 0%, {paleta['bg_btn']} 100%) !important;
        color: {paleta['bright']} !important;
        border: 1px solid {paleta['primary']} !important;
        border-radius: 6px !important;
        font-family: 'Courier New', monospace !important;
        font-weight: bold !important;
        transition: all 0.15s ease;
    }}
    div.stButton > button:hover {{
        background: {paleta['primary']} !important;
        color: #05070A !important;
        box-shadow: 0 0 12px {paleta['glow']};
    }}
    .telemetry-card {{
        background: linear-gradient(145deg, #0D121B 0%, #080B10 100%);
        border: 1px solid {paleta['border']};
        border-top: 2px solid {paleta['primary']};
        border-radius: 6px;
        padding: 9px 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        font-size: 0.82rem;
        margin-bottom: 12px;
    }}
    .telemetry-label {{
        color: #94A3B8;
        letter-spacing: 0.8px;
    }}
    .telemetry-val {{
        color: {paleta['bright']};
        font-weight: bold;
    }}
    [data-testid="stChatMessage"] {{
        background: linear-gradient(145deg, #0C1018 0%, #070A0F 100%) !important;
        border: 1px solid {paleta['border']} !important;
        border-left: 3px solid {paleta['primary']} !important;
        border-radius: 8px !important;
    }}
    [data-testid="stChatInput"] textarea {{
        background-color: #0A0E14 !important;
        color: #F1F5F9 !important;
        border: 1px solid {paleta['border']} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


def cargar_logo_base64() -> str:
    base_dir = Path(__file__).resolve().parent
    rutas_posibles = [
        Path("assets/ultron_logo.jpg"),
        Path("assets/ultron_logo.jpeg"),
        Path("assets/ultron_logo.png"),
        Path("ultron_logo.jpg"),
        Path("ultron_logo.jpeg"),
        Path("ultron_logo.png"),
        base_dir / "assets" / "ultron_logo.jpg",
        base_dir / "assets" / "ultron_logo.jpeg",
        base_dir / "assets" / "ultron_logo.png",
        base_dir / "ultron_logo.jpg",
        base_dir / "ultron_logo.jpeg",
        base_dir / "ultron_logo.png",
    ]
    for ruta in rutas_posibles:
        if ruta.exists() and ruta.is_file():
            mime = "image/png" if ruta.suffix.lower() == ".png" else "image/jpeg"
            b64 = base64.b64encode(ruta.read_bytes()).decode("utf-8")
            return f"data:{mime};base64,{b64}"
    return ""
