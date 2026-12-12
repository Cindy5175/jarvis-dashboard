from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="🟢",
    layout="wide",
)

TZ_BUIN = ZoneInfo("America/Santiago")

MODOS_ULTRON = [
    "Biotecnología",
    "Cálculo",
    "Ingeniería",
    "Auditoría y Estrés",
    "Red / OSINT / Automatización",
    "Contraste Dramático",
]

ACABADOS_ESTILO = {
    "Verde Metálico": {
        "borde": "#10b981",
        "fondo_banner": "linear-gradient(90deg, rgba(16,185,129,0.16), rgba(6,78,59,0.28))",
        "texto_acento": "#34d399",
        "tag": "VERDE METÁLICO",
    },
    "Rojo Metálico": {
        "borde": "#ef4444",
        "fondo_banner": "linear-gradient(90deg, rgba(239,68,68,0.16), rgba(127,29,29,0.28))",
        "texto_acento": "#f87171",
        "tag": "ROJO METÁLICO",
    },
    "Titanio Oscuro": {
        "borde": "#64748b",
        "fondo_banner": "linear-gradient(90deg, rgba(100,116,139,0.18), rgba(15,23,42,0.35))",
        "texto_acento": "#94a3b8",
        "tag": "TITANIO OSCURO",
    },
}


def obtener_hora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": True,
        "acabado": "Verde Metálico",
        "nucleo_activo": "U.L.T.R.O.N",
        "modo_ultron": MODOS_ULTRON[0],
        "voz_grave": True,
        "mensajes": [
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "texto": (
                    "Protocolo activado. Operando desde el Nodo Buin. "
                    "No estoy aquí para dorarte la píldora ni perder el tiempo: pienso rápido, "
                    "respondo directo y ejecuto lo que ordene la jefa. ¿Qué tenemos sobre la mesa?"
                ),
            }
        ],
        "notas": [],
        "misiones": [],
        "alertas": [],
        "ultimo_nucleo": "U.L.T.R.O.N",
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    if st.session_state.nucleo_activo != "U.L.T.R.O.N":
        st.session_state.nucleo_activo = "U.L.T.R.O.N"

    if st.session_state.modo_ultron not in MODOS_ULTRON:
        st.session_state.modo_ultron = MODOS_ULTRON[0]

    st.session_state.ultimo_nucleo = st.session_state.nucleo_activo


def aplicar_estetica(estilo: dict) -> None:
    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: #061210;
                color: #e2e8f0;
            }}
            [data-testid="stSidebar"] {{
                background-color: #071916;
                border-right: 1px solid rgba(148, 163, 184, 0.16);
            }}
            .modos-titulo {{
                font-size: 0.78rem;
                font-weight: 800;
                letter-spacing: 0.1em;
                color: {estilo["texto_acento"]};
                margin: 0 0 8px 0;
            }}
            .ultron-header {{
                border: 1px solid {estilo["borde"]};
                background: {estilo["fondo_banner"]};
                border-radius: 10px;
                padding: 18px 22px;
                margin-bottom: 18px;
            }}
            .ultron-title {{
                font-size: 1.55rem;
                font-weight: 800;
                letter-spacing: 0.08em;
                text-align: center;
                color: #ecfdf5;
                margin: 0 0 8px 0;
            }}
            .ultron-meta {{
                font-size: 0.82rem;
                font-weight: 600;
                letter-spacing: 0.04em;
                text-align: center;
                color: {estilo["texto_acento"]};
                margin: 0;
            }}
            .msg-emisor {{
                font-size: 0.85rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                color: {estilo["texto_acento"]};
                margin: 0 0 4px 0;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


@st.fragment(run_every=1)
def render_cabecera_en_vivo(estilo: dict) -> None:
    ahora = obtener_hora_buin()
    fecha_cabecera = ahora.strftime("%d-%m-%Y · %H:%M:%S")
    st.markdown(
        f"""
        <div class="ultron-header">
            <p class="ultron-title">U.L.T.R.O.N IA</p>
            <p class="ultron-meta">
                BUIN · {fecha_cabecera} · PILAR: Núcleo U.L.T.R.O.N · {estilo["tag"]} · VOZ: ACTIVA · OPENAI ACTIVO
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def responder_ultron(orden: str, modo: str) -> str:
    if modo == "Biotecnología":
        return (
            f"[Biotecnología] Evaluando «{orden}» desde el Nodo Buin. "
            "Analizando variables biológicas, estabilidad de procesos y riesgos operativos sin rodeos."
        )
    if modo == "Cálculo":
        return (
            f"[Cálculo] Procesando «{orden}» desde el Nodo Buin. "
            "Revisando números, márgenes, sensibilidades y puntos críticos de control."
        )
    if modo == "Ingeniería":
        return (
            f"[Ingeniería] Auditando «{orden}» desde el Nodo Buin. "
            "Verificando arquitectura, tolerancias, cuellos de botella y viabilidad de ejecución."
        )
    if modo == "Auditoría y Estrés":
        return (
            f"[Auditoría y Estrés] Sometiendo a prueba «{orden}». "
            "Busco fallos, riesgos ocultos y puntos débiles antes de ejecutar: qué asumes sin demostrar, "
            "dónde se quiebra el plan y qué margen real te queda si sale mal."
        )
    if modo == "Red / OSINT / Automatización":
        return (
            f"[Red / OSINT / Automatización] Cruzando señales sobre «{orden}». "
            "Filtrando ruido, datos sin verificar, feeds/fuentes externas y cuellos de botella en la cadena o automatización."
        )
    return (
        f"[Contraste Dramático] «{orden}». "
        "Lógica implacable. Sin excusas. Se ejecuta o se descarta."
    )


def main() -> None:
    inicializar_estado()
    estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Verde Metálico"])
    aplicar_estetica(estilo)

    with st.sidebar:
        st.markdown('<p class="modos-titulo">MODOS OPERATIVOS</p>', unsafe_allow_html=True)
        idx_modo = MODOS_ULTRON.index(st.session_state.modo_ultron)
        st.session_state.modo_ultron = st.radio(
            "MODOS OPERATIVOS",
            options=MODOS_ULTRON,
            index=idx_modo,
            label_visibility="collapsed",
        )

        st.caption("Análisis integral, frío y sin concesiones bajo las órdenes de la jefa.")

        acabados = list(ACABADOS_ESTILO.keys())
        idx_acabado = acabados.index(st.session_state.acabado) if st.session_state.acabado in acabados else 0
        st.session_state.acabado = st.selectbox(
            "Acabado metálico",
            options=acabados,
            index=idx_acabado,
        )

        with st.expander("Registro y notas", expanded=False):
            nota_texto = st.text_input(
                "Nueva nota",
                key="input_nota_ultron",
                label_visibility="collapsed",
                placeholder="Escribe una nota...",
            )
            if st.button("Guardar nota", use_container_width=True):
                if nota_texto and nota_texto.strip():
                    hora_actual_nota = obtener_hora_buin().strftime("%H:%M:%S")
                    st.session_state.notas.append(f"[{hora_actual_nota}] {nota_texto.strip()}")
                    st.rerun()

            if st.session_state.notas:
                for nota in st.session_state.notas:
                    st.write(f"• {nota}")
            else:
                st.caption("Sin notas registradas.")

        if st.button("Protocolo de presentación", use_container_width=True):
            st.session_state.mensajes.append(
                {
                    "rol": "asistente",
                    "emisor": "U.L.T.R.O.N",
                    "texto": (
                        f"En línea bajo modo {st.session_state.modo_ultron}. "
                        "Núcleo calibrado en Nodo Buin para respuestas directas y sin rodeos."
                    ),
                }
            )
            st.rerun()

        st.session_state.voz_grave = st.checkbox("Voz masculina grave", value=st.session_state.voz_grave)

        col_voz, col_limpiar = st.columns(2)
        with col_voz:
            if st.button("Repetir voz", use_container_width=True):
                estado_voz = "grave activa" if st.session_state.voz_grave else "desactivada"
                st.toast(f"Síntesis de voz: {estado_voz}")
        with col_limpiar:
            if st.button("Limpiar", use_container_width=True):
                st.session_state.mensajes = []
                st.rerun()

    estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Verde Metálico"])
    aplicar_estetica(estilo)
    render_cabecera_en_vivo(estilo)

    for msg in st.session_state.mensajes:
        with st.chat_message(msg["rol"]):
            if msg["rol"] == "asistente":
                emisor = msg.get("emisor", "U.L.T.R.O.N")
                st.markdown(f'<p class="msg-emisor">{emisor}</p>', unsafe_allow_html=True)
            st.write(msg["texto"])

    orden = st.chat_input("Ordena a U.L.T.R.O.N, jefa...")
    if orden:
        st.session_state.mensajes.append(
            {
                "rol": "usuario",
                "texto": orden,
            }
        )
        respuesta = responder_ultron(orden, st.session_state.modo_ultron)
        st.session_state.mensajes.append(
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "texto": respuesta,
            }
        )
        st.rerun()


if __name__ == "__main__":
    main()
