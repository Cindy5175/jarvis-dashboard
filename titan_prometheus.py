import streamlit as st
from openai import OpenAI

# ==============================================================================
# 1. CONFIGURACIÓN DE LA PÁGINA
# ==============================================================================
st.set_page_config(
    page_title="Ultrón IA - Dashboard",
    page_icon="🔴",
    layout="centered",
    initial_sidebar_state="expanded"
)

# ==============================================================================
# 2. CONEXIÓN A LA IA (CONEXIÓN SEGURA)
# ==============================================================================
@st.cache_resource
def conectar_ultron():
    try:
        # Busca primero Groq
        if "GROQ_API_KEY" in st.secrets:
            key = st.secrets["GROQ_API_KEY"]
            model = st.secrets.get("MODELO_DEFECTO", "llama-3.3-70b-versatile")
            client = OpenAI(base_url="
