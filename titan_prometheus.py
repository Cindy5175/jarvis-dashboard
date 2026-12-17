import streamlit as st
from openai import OpenAI

# ==============================================================================
# 1. CONFIGURACIÓN DE LA PÁGINA Y ESTILOS
# ==============================================================================
st.set_page_config(
    page_title="Jarvis IA - Dashboard",
    page_icon="🤖",
    layout="centered",
    initial_sidebar_state="expanded"
)

# Estilos visuales personalizados
st.markdown("""
<style>
    /* Estilo del contenedor principal */
    .stApp {
        background-color: #1a1c1e;
        color: #e3e3e3;
    }
    /* Estilo para los mensajes */
    .stChatMessage {
        border-radius: 12px;
        margin-bottom: 12px;
        padding: 10px;
    }
    /* Título principal */
    .main-title {
        font-size: 2.2rem;
        font-weight: 700;
        color: #00d2ff;
        margin-bottom: 5px;
    }
    .sub-title {
        font-size: 1rem;
        color: #8a9ba8;
        margin-bottom: 25px;
    }
</style>
""", unsafe_allow_html=True)

# Encabezado de la aplicación
st.markdown('<div class="main-title">🤖 Jarvis IA — Dashboard</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Asistente Inteligente • Conectado y de Alta Velocidad</div>', unsafe_allow_html=True)

# ==============================================================================
# 2. INICIALIZACIÓN DEL CLIENTE DE IA (CONEXIÓN SEGURA)
# ==============================================================================
@st.cache_resource
def inicializar_cliente_ia():
    # Intento 1: Conectar mediante Groq (Llama 3.3)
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
            st.sidebar.warning(f"Error inicializando Groq: {e}")

    # Intento 2: Conectar mediante OpenAI (GPT-4o-mini)
    if "OPENAI_API_KEY" in st.secrets and st.secrets["OPENAI_API_KEY"].strip():
        try:
            api_key = st.secrets["OPENAI_API_KEY"]
            modelo = st.secrets.get("MODELO_DEFECTO", "gpt-4o-mini")
            cliente = OpenAI(api_key=api_key)
            return cliente, modelo, "OpenAI (GPT-4o-mini)"
        except Exception as e:
            st.sidebar.warning(f"Error inicializando OpenAI: {e}")

    # Si no hay credenciales
    st.error("⚠️ No se detectaron credenciales válidas en Streamlit Secrets. Agrega GROQ_API_KEY o OPENAI_API_KEY en la configuración de la app.")
    st.stop()

# Conectar e informar en barra lateral
try:
    client, MODELO, proveedor = inicializar_cliente_ia()
    st.sidebar.success(f"⚡ Conectado vía: {proveedor}")
    st.sidebar.caption(f"Modelo activo: `{MODELO}`")
except Exception as e:
    st.error(f"Error crítico de conexión: {str(e)}")
    st.stop()

# Configuración y utilidades en la barra lateral
st.sidebar.markdown("---")
st.sidebar.subheader("Opciones de sesión")
if st.sidebar.button("🧹 Limpiar historial", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

st.sidebar.markdown("---")
st.sidebar.info(
    "💡 Jarvis está listo para ayudarte con código, análisis, trading, bots en Solana o redacción."
)

# ==============================================================================
# 3. GESTIÓN DEL HISTORIAL DE CONVERSACIÓN
# ==============================================================================
if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "¡Hola! Soy Jarvis. Ya estoy conectado y listo para ayudarte. ¿Qué consulta o proyecto tienes para hoy?"
        }
    ]

# Renderizar los mensajes existentes en el chat
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# ==============================================================================
# 4. ENTRADA DE USUARIO Y RESPUESTA DE LA IA
# =================================
