from datetime import datetime
import os
import random
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import pandas as pd

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded"
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_DEFECTO = "lajefa"

# Estilo general Cyber Rojo
CSS_ESTILOS = """
<style>
    body { background-color: #0f1115; }
    .stApp { background-color: #0f1115; color: #f8fafc; }
    div[data-testid="stSidebar"] {
        background-color: #14171d !important;
        border-right: 1px solid #ef4444 !important;
    }
    div[data-testid="metric-container"] {
        background-color: #191d24;
        border: 1px solid #2d333f;
        padding: 12px;
        border-radius: 8px;
        border-left: 3px solid #ef4444;
    }
    .status-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.75rem;
    }
    .badge-green { background-color: rgba(16, 185, 129, 0.15); color: #10b981; border: 1px solid #10b981; }
    .badge-red { background-color: rgba(239, 68, 68, 0.15); color: #ef4444; border: 1px solid #ef4444; }
    .stButton>button {
        border: 1px solid #ef4444 !important;
        background-color: #7f1d1d !important;
        color: #f8fafc !important;
    }
    .stButton>button:hover {
        background-color: #dc2626 !important;
        border-color: #f87171 !important;
    }
</style>
"""
st.markdown(CSS_ESTILOS, unsafe_allow_html=True)

# Inicializar estados
if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [{"rol": "assistant", "texto": "🔴 U.L.T.R.O.N. activo en Nodo Buin. Listo para tus instrucciones, jefa."}]
if "notas" not in st.session_state:
    st.session_state.notas = []
if "bot_activo" not in st.session_state:
    st.session_state.bot_activo = True
if "operaciones" not in st.session_state:
    st.session_state.operaciones = [
        {"hora": "23:04:12", "origen": "BUDA", "tipo": "COMPRA", "par": "BTC/CLP", "monto": "$85,240,000", "cantidad": "0.005 BTC", "estado": "COMPLETADA"},
        {"hora": "23:01:45", "origen": "SOLANA", "tipo": "SWAP", "par": "SOL ⇄ USDC", "monto": "Jupiter API", "cantidad": "1.20 SOL", "estado": "COMPLETADA"},
        {"hora": "22:48:30", "origen": "BUDA", "tipo": "VENTA", "par": "ETH/CLP", "monto": "$2,980,000", "cantidad": "0.15 ETH", "estado": "COMPLETADA"},
    ]

# Funciones de utilidad
def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return str(os.getenv(nombre, defecto)).strip()

def generar_datos_grafico():
    # Simulación de datos para gráfico nativo
    fechas = pd.date_range(end=datetime.now(), periods=30, freq="15min")
    random.seed(42)
    precios = []
    base = 85200000
    for _ in range(30):
        base += random.randint(-150000, 18
