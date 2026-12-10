import streamlit as st

st.set_page_config(page_title="ULTRÓN // NODO BUIN", layout="wide")

st.markdown(
    """
    <style>
    .stApp { background-color: #05070A; color: #F1F5F9; font-family: monospace; }
    [data-testid="stSidebar"] { background-color: #0B0F17; }
    </style>
    """,
    unsafe_allow_html=True,
)

with st.sidebar:
    st.title("⚡ NODO BUIN // ULTRÓN")
    modulo = st.radio(
        "Módulo activo",
        ["Núcleo Central", "[01] Cibernética", "[02] Cálculo", "[03] Ingeniería", "[04] Biotech"],
    )
    voz = st.checkbox("🔊 Voz activa", value=True)

st.header("U.L.T.R.Ó.N. // NÚCLEO ACTIVO")
st.caption(f"Módulo: {modulo} · Voz: {'ON' if voz else 'OFF'}")

if "msgs" not in st.session_state:
    st.session_state.msgs = [
        {"role": "assistant", "content": "Núcleo estable en Buin, jefa. ¿Qué ejecutamos?"}
    ]

for m in st.session_state.msgs:
    with st.chat_message(m["role"]):
        st.markdown(m["content"])

orden = st.chat_input("Escribe tu orden, jefa...")
if orden:
    st.session_state.msgs.append({"role": "user", "content": orden})
    st.session_state.msgs.append(
        {"role": "assistant", "content": f"Recibido en {modulo}: «{orden}». Listo para procesar."}
    )
    st.rerun()
