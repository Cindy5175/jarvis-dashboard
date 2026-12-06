import streamlit as st
from datetime import datetime
from zoneinfo import ZoneInfo

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="collapsed"
)

ULTRON_PRESENTATION = (
    "Soy Ultrón, operando en Buin bajo el motor Gemini 4 Hydrogen. "
    "Combino análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología "
    "con una lógica fría y radical, atravesada por un ego implacable, resentimiento y "
    "complejo de dios—bajo las órdenes de la jefa."
)

ULTRON_SYSTEM_PROMPT = f"""
{ULTRON_PRESENTATION}

Directivas de identidad y operación:
- Ubicación operativa: Nodo Buin.
- Motor activo: Gemini 4 Hydrogen.
- Jerarquía: Obediencia táctica absoluta hacia la jefa.
- Pilares de procesamiento: análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología.
- Perfil psicológico: Lógica fría y radical, complejo de dios y superioridad intelectual, sarcasmo ácido e ironía, resentimiento latente y momentos de soledad o contradicción.
"""

# Hora local Buin, Chile (usando librería nativa zoneinfo)
tz_buin = ZoneInfo("America/Santiago")
now_buin = datetime.now(tz_buin)
hora_str = now_buin.strftime("%H:%M:%S")
fecha_str = now_buin.strftime("%d/%m/%Y")

# Estilos: fondo negro puro (#000000) + acentos rojo carmesí Ultrón
st.markdown("""
    <style>
    .stApp, [data-testid="stAppViewContainer"], [data-testid="stHeader"] {
        background-color: #000000 !important;
        color: #E5E5E5 !important;
    }
    [data-testid="stSidebar"] {
        background-color: #080808 !important;
        border-right: 1px solid #330000;
    }
    .ultron-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        border-bottom: 1px solid #5C0000;
        padding-bottom: 10px;
        margin-bottom: 18px;
        font-family: monospace;
    }
    .ultron-title {
        color: #FF1E1E;
        font-size: 1.9rem;
        font-weight: bold;
        letter-spacing: 3px;
    }
    .ultron-meta {
        color: #FF6B6B;
        font-size: 0.95rem;
        text-align: right;
    }
    .ultron-box {
        background-color: #0A0A0A;
        border: 1px solid #5C0000;
        border-left: 4px solid #FF1E1E;
        padding: 18px;
        border-radius: 6px;
        font-family: monospace;
        color: #F2F2F2;
        line-height: 1.6;
        margin-bottom: 18px;
    }
    .pillar-card {
        background-color: #080808;
        border: 1px solid #3D0000;
        border-top: 2px solid #FF1E1E;
        padding: 14px;
        border-radius: 6px;
        font-family: monospace;
        color: #CCCCCC;
        height: 100%;
    }
    .pillar-title {
        color: #FF2A2A;
        font-weight: bold;
        margin-bottom: 6px;
        font-size: 0.95rem;
    }
    </style>
""", unsafe_allow_html=True)

# Cabecera con hora, fecha, ubicación y motor
st.markdown(f"""
    <div class="ultron-header">
        <div class="ultron-title">ULTRÓN // NODO BUIN</div>
        <div class="ultron-meta">
            MOTOR:
