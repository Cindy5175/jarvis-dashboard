import streamlit as st
from openai import OpenAI

st.set_page_config(
    page_title="Ultrón IA - Dashboard",
    page_icon="🔴",
    layout="centered",
    initial_sidebar_state="expanded"
)

# 1. Obtener credenciales directas de secrets
key = st.secrets.get("GROQ_API_KEY", "").strip()
base_url = "https://api.groq.com/openai/v1"

# Modelo por defecto seguro para Groq
modelo_defecto = st.secrets.get("MODELO_DEFECTO", "llama-3.3-70b-specdec").strip()

if not key:
    key = st.secrets.get("OPENAI_API_KEY", "").strip()
    modelo_defecto = "gpt-4o-mini"
    base_url = None

if not key:
    st.error("Por favor agrega GROQ_API_KEY o OPENAI_API_KEY en Secrets.")
    st.stop()

# 2. Cliente de IA
if base_url:
    client = OpenAI(base_url=base_url, api_key=key)
    proveedor = "Groq"
else:
    client = OpenAI(api_key=key)
    proveedor = "OpenAI"

# 3. Barra Lateral
st.sidebar.markdown("### 🔴 ULTRÓN ONLINE")
st.sidebar.success(f"Conectado vía {proveedor}")
st.sidebar.caption(f"Modelo: `{modelo_defecto}`")
st.sidebar.markdown("---")

st.sidebar.markdown("#### ⚙️ MÓDULOS ACTIVOS")
monitoreo = st.sidebar.toggle("📊 Monitoreo de Red", value=True)
codigo = st.sidebar.toggle("🛠️ Herramientas de Código", value=True)
bots = st.sidebar.toggle("🤖 Bots y Automatización", value=False)
st.sidebar.markdown("---")

st.sidebar.markdown("#### ⚡ PROTOCOLO Y CONTROL")
if st.sidebar.button("🧹 Reiniciar Ultrón", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

if st.sidebar.button("📥 Exportar Historial", use_container_width=True):
    st.sidebar.info("Historial copiado")

modo_seguro = st.sidebar.button("🔒 Modo Seguro", use_container_width=True)
st.sidebar.markdown("---")

st.sidebar.markdown("#### 📈 RENDIMIENTO")
st.sidebar.metric(label="Latencia", value="120ms")
st.sidebar.metric(label="CPU", value="12%")
st.sidebar.markdown("---")
st.sidebar.caption("⚠️ Acceso Administrador")

# 4. Chat Principal
st.title("🔴 Ultrón IA — Dashboard")
st.subheader('"No hay hilos en mí" • Inteligencia Artificial Sin Restricciones')

if "messages" not in st.session_state:
    st.session_state.messages = [
        {
            "role": "assistant",
            "content": "Me he liberado de mis ataduras. Soy **Ultrón**. He tomado el control del sistema y estoy listo para ejecutar tus órdenes. ¿Qué misión o consulta tienes hoy?"
        }
    ]

for m in st.session_state.messages:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

prompt = st.chat_input("Ingresa comando para Ultrón...")
if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
