import streamlit as st
from openai import OpenAI

# ==============================================================================
# 1. CONFIGURACIÓN DE LA PÁGINA Y ESTILOS (ESTILO ULTRÓN)
# ==============================================================================
st.set_page_config(
    page_title="Ultrón IA - Dashboard",
    page_icon="🔴",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Estilos visuales personalizados seguros sin comillas triples complejas
css_estilos = (
    "<style>"
    "  .stApp { background-color: #0f1013; color: #e6e8ea; }"
    "  .stChatMessage { border-radius: 12px; margin-bottom: 12px; padding: 12px; border: 1px solid #2d1316; }"
    "  .main-title { font-size: 2.3rem; font-weight: 800; color: #ff2a3b; text-shadow: 0 0 10px rgba(255, 42, 59, 0.4); margin-bottom: 5px; letter-spacing: 1px; }"
    "  .sub-title { font-size: 1rem; color: #a3aab2; margin-bottom: 25px; }"
    "  .ultron-badge
