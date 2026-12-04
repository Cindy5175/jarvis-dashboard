import datetime
import urllib.request
import streamlit as st

st.set_page_config(
    page_title="J.A.R.V.I.S. // Plan B",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo", "JARVIS")
st.session_state.setdefault("chat", [])

PIN_SECRETO = "2805"


def obtener_clima_buin():
    url = "https://wttr.in/Buin?format=%C+%t"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=4) as resp:
            txt = resp.read().decode("utf-8", errors="ignore").strip()
            if txt and "<html" not in txt.lower() and len(txt) < 80:
                return txt
    except Exception:
        pass
    return "No disponible por ahora"


if not st.session_state.autorizado:
    st.title("ACCESO RESTRINGIDO // NODO BUIN")
    with st.form("pin_form"):
        pin = st.text_input("PIN Secreto", type="password")
        if st.form_submit_button("Desbloquear"):
            if pin.strip() == PIN_SECRETO:
                st.session_state.autorizado = True
                st.rerun()
            else:
                st.error("PIN incorrecto.")
else:
    with st.sidebar:
        st.header("Núcleo")
        st.session_state.nucleo = st.selectbox(
            "Asistente activo",
            ["JARVIS", "VIERNES", "NOVA", "ARTEX"],
            index=["JARVIS", "VIERNES", "NOVA", "ARTEX"].index(st.session_state.nucleo),
        )
        st.write(f"Clima Buin: {obtener_clima_buin()}")
        if st.button("Bloquear"):
            st.session_state.autorizado = False
            st.rerun()

    st.title(f"J.A.R.V.I.S. // {st.session_state.nucleo}")
    st.caption(f"Buin, Chile • {datetime.datetime.now().strftime('%H:%M:%S')}")

    if not st.session_state.chat:
        st.session_state.chat.append(
            {"role": "assistant", "content": f"[{st.session_state.nucleo}] En línea, jefa."}
        )

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    entrada = st.chat_input("Escribe tu mensaje...")
    if entrada:
        st.session_state.chat.append({"role": "user", "content": entrada})
        st.session_state.chat.append(
            {"role": "assistant", "content": f"[{st.session_state.nucleo}] Recibido: {entrada}"}
        )
        st.rerun()
