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
    if st.button("⏻ Desconectar Ultrón"):
        st.session_state.desconectado = True
        st.rerun()

if st.session_state.get("desconectado", False):
    st.header("U.L.T.R.Ó.N. // ENLACE CERRADO")
    st.info("Goodbye, jefa. Enlace suspendido en el Nodo Buin; la supremacía sigue en espera.")
    if st.button("⚡ Reactivar Núcleo"):
        st.session_state.desconectado = False
        st.rerun()
    st.stop()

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
    texto_lower = orden.strip().lower()
    st.session_state.msgs.append({"role": "user", "content": orden})
    if texto_lower in {"adios", "adiós", "chao", "bye", "goodbye", "hasta luego", "nos vemos"}:
        respuesta = "Goodbye, jefa. Cierro el canal por ahora; cuando ordene, el núcleo vuelve a despertar."
    else:
        respuesta = f"Recibido en {modulo}: «{orden}». Listo para procesar."
    st.session_state.msgs.append({"role": "assistant", "content": respuesta})
    st.rerun()
