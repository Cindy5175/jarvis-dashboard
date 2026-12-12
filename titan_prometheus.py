from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

st.set_page_config(
    page_title="TITAN PROMETHEUS // J.A.R.V.I.S. — Nodo Buin",
    page_icon="⚡",
    layout="wide",
)

TZ_BUIN = ZoneInfo("America/Santiago")


def obtener_hora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Rojo Metálico",
        "nucleo_activo": "JARVIS",
        "modo_ultron": "Auditoría y Estrés",
        "mensajes": [
            {
                "rol": "asistente",
                "texto": "[JARVIS] Sistemas operativos en Nodo Buin. ¿En qué trabajamos?",
            }
        ],
        "notas": [],
        "misiones": [],
        "alertas": [],
        "ultimo_nucleo": "JARVIS",
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    if st.session_state.ultimo_nucleo != st.session_state.nucleo_activo:
        st.session_state.ultimo_nucleo = st.session_state.nucleo_activo


def render_bloque_ultron() -> None:
    st.subheader("Núcleo Táctico ULTRÓN")
    st.caption(f"Modo actual: {st.session_state.modo_ultron}")
    # =========================================================================
    # PEGA AQUÍ TU CÓDIGO GUARDADO DE ULTRÓN (manteniendo 4 espacios de sangría)
    # =========================================================================
    st.info("Espacio listo para integrar tu bloque guardado de Ultrón.")


def main() -> None:
    inicializar_estado()
    hora_actual = obtener_hora_buin().strftime("%Y-%m-%d %H:%M:%S %Z")

    st.title("TITAN PROMETHEUS // J.A.R.V.I.S.")
    st.caption(f"Nodo Buin · Hora local: {hora_actual} · Acabado: {st.session_state.acabado}")

    with st.sidebar:
        st.header("Control de Núcleo")
        st.session_state.nucleo_activo = st.selectbox(
            "Núcleo activo",
            options=["JARVIS", "ULTRÓN"],
            index=0 if st.session_state.nucleo_activo == "JARVIS" else 1,
        )
        st.session_state.modo_ultron = st.selectbox(
            "Modo Ultrón",
            options=["Auditoría y Estrés", "Análisis Crítico", "Simulación"],
            index=0,
        )
        st.session_state.acabado = st.text_input("Acabado visual", value=st.session_state.acabado)

    col_principal, col_lateral = st.columns([2, 1])

    with col_principal:
        if st.session_state.nucleo_activo == "ULTRÓN":
            render_bloque_ultron()
        else:
            st.subheader("Consola J.A.R.V.I.S.")
            for msg in st.session_state.mensajes:
                with st.chat_message(msg["rol"]):
                    st.write(msg["texto"])

            entrada = st.chat_input("Escribe una orden o consulta...")
            if entrada:
                st.session_state.mensajes.append({"rol": "usuario", "texto": entrada})
                respuesta = f"[JARVIS · Buin] Recibido: «{entrada}»."
                st.session_state.mensajes.append({"rol": "asistente", "texto": respuesta})
                st.rerun()

    with col_lateral:
        st.subheader("Bitácora Rápida")
        nueva_nota = st.text_input("Agregar nota")
        if st.button("Guardar nota") and nueva_nota.strip():
            st.session_state.notas.append(nueva_nota.strip())
            st.rerun()

        for item in st.session_state.notas:
            st.write(f"• {item}")


if __name__ == "__main__":
    main()
