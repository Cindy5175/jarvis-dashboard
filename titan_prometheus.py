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

# Estilo visual exacto de la interfaz Cyber Dark / Rojo Metálico de la imagen
CSS_ESTILOS = """
<style>
    body { background-color: #0d0f13; font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
    .stApp { background-color: #0d0f13; color: #f8fafc; }
    
    /* Barra lateral */
    div[data-testid="stSidebar"] {
        background-color: #111419 !important;
        border-right: 1px solid #ef4444 !important;
    }
    
    /* Tarjetas de métricas */
    div[data-testid="metric-container"] {
        background-color: #14181f;
        border: 1px solid #232a35;
        border-radius: 8px;
        padding: 14px;
        border-left: 3px solid #ef4444;
    }
    
    /* Cajas y módulos oscuros */
    .modulo-caja {
        background-color: #14181f;
        border: 1px solid #232a35;
        border-radius: 8px;
        padding: 14px;
        margin-bottom: 12px;
    }
    
    .status-badge {
        display: inline-block;
        padding: 4px 8px;
        border-radius: 4px;
        font-weight: bold;
        font-size: 0.72rem;
        text-transform: uppercase;
    }
    .badge-green { background-color: rgba(16, 185, 129, 0.12); color: #10b981; border: 1px solid #10b981; }
    .badge-purple { background-color: rgba(168, 85, 247, 0.12); color: #c084fc; border: 1px solid #a855f7; }
    .badge-red { background-color
