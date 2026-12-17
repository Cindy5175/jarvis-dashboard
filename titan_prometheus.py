import streamlit as st
from openai import OpenAI

# 1. Configuración de la página
st.set_page_config(
    page_title="Ultrón IA - Dashboard",
    page_icon="🔴",
    layout="centered",
    initial_sidebar_state="expanded"
)

# 2. Conexión segura a la IA
@st.cache_resource
def conectar_ultron():
    try:
        # Intento con Groq
        if "GROQ_API_KEY" in st.secrets:
            key = st.secrets["GROQ_API_KEY"]
            model = st.secrets.get("MODELO_DEFECTO", "llama-3.3-70b-versatile")
            url = "https://api.groq.com/openai/v1"
            client = OpenAI(base_url=url, api_key=key)
            return client, model, "Groq"
        
        # Intento con OpenAI
        if "OPENAI_API_KEY" in st.secrets:
            key = st.secrets["OPENAI_API_KEY"]
            model = st.secrets.get("MODELO_DEFECTO", "gpt-4o-mini")
