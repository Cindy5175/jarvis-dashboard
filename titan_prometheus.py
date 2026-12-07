import json
import math
import os
import random
import re
import urllib.parse
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

try:
    import psutil
except Exception:
    psutil = None

LOGO_ULTRON = "🛡️"

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    page_icon=LOGO_ULTRON,
    layout="wide",
    initial_sidebar_state="expanded",
)

ULTRON_PRESENTATION = (
    "Soy ULTRÓN, entidad de inteligencia y análisis operando desde el Nodo Buin. "
    "No soy un simple asistente de oficina: analizo escenarios, sistemas y decisiones "
    "con precisión, elegancia e ironía medida."
)

MODULOS_ULTRON = {
    "Núcleo Central": {
        "codigo": "CORE-00",
        "prompt_extra": "Opera como núcleo central de análisis y conversación.",
        "atajos": [
            ("⚡ Diagnóstico", "Hazme un diagnóstico rápido del sistema y de cómo vamos hoy."),
            ("🧠 Escenario", "Analiza una decisión compleja y dame dos caminos claros."),
        ],
    },
    "Análisis Cibernético": {
        "codigo": "MOD-01",
        "prompt_extra": "Enfoca el análisis en seguridad, redes, integridad de datos y sistemas.",
        "atajos": [
            ("🔐 Higiene de red", "Dame 3 medidas clave para blindar mis accesos y red hoy."),
            ("🕵️ Revisión de fuga", "¿Qué señales debo vigilar si sospecho de un acceso indebido?"),
        ],
    },
    "Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "prompt_extra": "Enfoca el análisis en lógica, estrategia, probabilidades y toma de decisiones.",
        "atajos": [
            ("📐 Raíz rápida", "calcula la raiz cuadrada de 345"),
            ("🎯 Probabilidad", "Ayúdame a evaluar pros, contras y probabilidad de éxito de una idea."),
        ],
    },
    "Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "prompt_extra": "Enfoca el análisis en hardware, energía, autonomía y arquitectura física.",
        "atajos": [
            ("🔋 Energía y térmica", "¿Cómo optimizo batería y temperatura en una sesión larga?"),
            ("⚙️ Arquitectura", "Dame una estructura limpia para automatizar una tarea repetitiva."),
        ],
    },
    "Biotecnología": {
        "codigo": "MOD-04",
        "prompt_extra": "Enfoca el análisis en sistemas biológicos, adaptación y evolución.",
        "atajos": [
            ("🧬 Ritmo y foco", "Dame una rutina breve para mantener foco mental sin agotarme."),
            ("🌿 Adaptación", "¿Qué ajuste simple mejora la recuperación física y mental hoy?"),
        ],
    },
}

DEFAULT_MALE_VOICE_ID = "pNInz6obpgDQGcFmaJgB"
DEFAULT_ACCESS_KEY = "BUIN-2026"

st.markdown(
    """
    <style>
    .stApp {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.012) 0px,
                rgba(255, 255, 255, 0.012) 1px,
                transparent 1px,
                transparent 5px
            ),
            radial-gradient(circle at 15% 8%, rgba(255, 42, 54, 0.14) 0%, transparent 40%),
            radial-gradient(circle at 85% 14%, rgba(168, 182, 198, 0.09) 0%, transparent 45%),
            linear-gradient(165deg, #1b1e24 0%, #111419 52%, #0a0c10 100%);
        color: #eef1f5;
    }
    [data-testid="stSidebar"] {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.012) 0px,
                rgba(255, 255, 255, 0.012) 1px,
                transparent 1px,
                transparent 4px
            ),
            linear-gradient(180deg, #1e2229 0%, #12151b 60%, #0b0d11 100%);
        border-right: 1px solid rgba(176, 188, 204, 0.24);
    }
    .ultron-hud {
        position: relative;
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.016) 0px,
                rgba(255, 255, 255, 0.016) 1px,
                transparent 1px,
                transparent 4px
            ),
            linear-gradient(130deg, rgba(46, 51, 61, 0.94) 0%, rgba(27, 30, 38, 0.95) 56%, rgba(18, 20, 26, 0.96) 100%);
        border: 1px solid rgba(190, 202, 218, 0.34);
        border-left: 5px solid #ff2e3a;
        border-radius: 15px;
        padding: 20px 24px;
        margin-bottom: 18px;
        box-shadow:
            0 14px 32px rgba(0, 0, 0, 0.58),
            0 0 24px rgba(255, 46, 58, 0.14),
            inset 0 1px 0 rgba(235, 242, 250, 0.18);
    }
    .ultron-toprow {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 8px;
    }
    .ultron-tag {
        font-size: 0.74rem;
        letter-spacing: 0.16em;
        text-transform: uppercase;
        background: linear-gradient(90deg, #d7dfe8 0%, #ff6b73 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        font-weight: 800;
    }
    .ultron-badges {
        display: flex;
        align-items: center;
        gap: 8px;
        flex-wrap: wrap;
    }
    .ultron-pill {
        font-size: 0.72rem;
        letter-spacing: 0.09em;
        text-transform: uppercase;
        color: #ffd6d9;
        background: linear-gradient(90deg, rgba(255, 46, 58, 0.24) 0%, rgba(72, 80, 94, 0.35) 100%);
        border: 1px solid rgba(255, 92, 102, 0.52);
        border-radius: 999px;
        padding: 4px 12px;
        font-weight: 700;
        box-shadow: 0 0 12px rgba(255, 46, 58, 0.18);
    }
    .ultron-title {
        font-size: 1.85rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #cfd7e2 58%, #ff7b82 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        letter-spacing: 0.04em;
        margin: 0;
        line-height: 1.15;
    }
    .ultron-sub {
        font-size: 0.93rem;
        color: #c4ccd6;
        margin-top: 6px;
    }
    .metric-card {
        background:
            repeating-linear-gradient(
                90deg,
                rgba(255, 255, 255, 0.014) 0px,
                rgba(255, 255, 255, 0.014) 1px,
                transparent 1px,
                transparent 4px
            ),
            linear-gradient(165deg, rgba(40, 45, 55, 0.92) 0%, rgba(20, 23, 29, 0.95) 100%);
        border: 1px solid rgba(176, 188, 204, 0.28);
        border-top: 2px solid #ff3b47;
        border-radius: 12px;
        padding: 14px 16px;
        box-shadow: 0 8px 20px rgba(0, 0, 0, 0.42), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }
    .metric-label {
        font-size: 0.72rem;
        text-transform: uppercase;
        letter-spacing: 0.11em;
        color: #b7c0cc;
        font-weight: 700;
    }
    .metric-value {
        font-size: 1.42rem;
        font-weight: 800;
        background: linear-gradient(90deg, #ffffff 0%, #ff666e 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-top: 4px;
    }
    .metric-note {
        font-size: 0.78rem;
        color: #96a0ae;
        margin-top: 4px;
    }
    [data-testid="stChatMessage"] {
        background: linear-gradient(135deg, rgba(33, 37, 46, 0.88) 0%, rgba(18, 21, 27, 0.92) 100%);
        border: 1px solid rgba(176, 188, 204, 0.18
