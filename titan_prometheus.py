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

# Encabezado limpio de la aplicación
st.title("🔴 Ultrón IA — Dashboard")
st.subheader('"No hay hilos en mí" • Inteligencia Artificial Sin Restricciones')

# ==============================================================================
# 2. INICIALIZACIÓN DEL CLIENTE DE IA
# ==============================================================================
@st.cache_resource
def inicializar_cliente_ia():
    # Intento 1: Groq (Llama 3.3)
    if "GROQ_API_KEY" in st.secrets and st.secrets["GROQ_API_KEY"].strip():
        try:
            api_key = st.secrets["GROQ_API_KEY"]
            modelo = st.secrets.get("MODELO_DEFECTO", "llama-3.3-70b-versatile")
            cliente = OpenAI(
                base_url="https://api.groq.com/openai/v1",
                api_key=api_key
            )
            return cliente, modelo, "Groq (Llama 3.3)"
        except Exception as e:
            st.sidebar.warning(f"Error en Groq: {e}")

    # Intento 2: OpenAI (GPT-4o-mini)
    if "OPENAI_API_KEY" in st.secrets and st.secrets
