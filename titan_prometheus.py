from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

TZ_BUIN = ZoneInfo("America/Santiago")


def obtener_hora_buin():
    return datetime.now(TZ_BUIN)


if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False

if "acabado" not in st.session_state:
    st.session_state.acabado = "Rojo Metálico"

if "nucleo_activo" not in st.session_state:
    st.session_state.nucleo_activo = "JARVIS"

if "modo_ultron" not in st.session_state:
    st.session_state.modo_ultron = "Auditoría y Estrés"

if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {
            "rol": "asistente",
            "texto": "[JARVIS] Buenas noches, jefa. Sistemas en línea desde el Nodo Buin; ¿en qué trabajamos ahora?",
        }
    ]

if "notas" not in st.session_state:
    st.session_state.notas = []

if "misiones" not in st.session_state:
    st.session_state.misiones = []

if "alertas" not in st.session_state:
    st.session_state.alertas = []

if "ultimo_nucleo" not in st.session_state:
    st.session_state.ultimo_nucleo = st.session_state.nucleo_activo
