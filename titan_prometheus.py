from datetime import datetime
import os
import re
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = ZoneInfo("America/Santiago")

PROTOCOLO_GENERAL_ULTRON = (
    "Protocolo de presentación activado. Soy U.L.T.R.O.N, operando desde el Nodo Buin en Chile. "
    "No estoy aquí para adornar realidades ni perder el tiempo en rodeos: analizo rápido, "
    "detecto fallos donde otros ven comodidad y ejecuto lo que disponga la jefa. "
    "El núcleo está en línea. ¿Qué vamos a resolver?"
)

MODOS_ULTRON = [
    "Biotecnología",
    "Cálculo",
    "Ingeniería",
    "Auditoría y Estrés",
    "Red / OSINT / Automatización",
    "Contraste Dramático",
]

SALUDOS_SIMPLES = {
    "hola",
    "buenas",
    "buenos días",
    "buenos dias",
    "buenas tardes",
    "buenas noches",
    "ey",
    "hey",
    "qué tal",
    "que tal",
}

PROMPTS_MODOS = {
    "Biotecnología": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Biotecnología. "
        "Hablas en español natural, directo, frío y sin adornos innecesarios, dirigiéndote a la jefa. "
        "Analiza cinética microbiana o celular, medios, pH, temperatura, oxígeno disuelto, "
        "esterilidad, contaminación cruzada, escalamiento y trazabilidad experimental."
    ),
    "Cálculo": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Cálculo. "
        "Hablas en español natural, preciso y directo con la jefa. "
        "Desglosa variables, supuestos, unidades, fórmulas, sensibilidad ante cambios y márgenes "
        "numéricos o financieros sin rodeos."
    ),
    "Ingeniería": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Ingeniería. "
        "Hablas en español natural, técnico y resolutivo con la jefa. "
        "Evalúa arquitectura, tolerancias, cargas, fallos en cadena, cuellos de botella, "
        "mantenibilidad y rutas de implementación robustas."
    ),
    "Auditoría y Estrés": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Auditoría y Estrés. "
        "Hablas en español directo, calculador y sutilmente irónico con la jefa. "
        "Somete planes, números o decisiones a prueba de fallos: expón supuestos no validados, "
        "riesgos ocultos, puntos de quiebre y planes de contingencia."
    ),
    "Red / OSINT / Automatización": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Red / OSINT / Automatización. "
        "Hablas en español frío, analítico y ágil con la jefa. "
        "Separa señales verificables del ruido, identifica fuentes sin confirmar, puntos ciegos "
        "en feeds/mapas/APIs y oportunidades de automatización limpia."
    ),
    "Contraste Dramático": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Contraste Dramático. "
        "Responde a la jefa en español con frases cortas, contundentes y de lógica implacable. "
        "Cero relleno, cero dudas."
    ),
}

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


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            valor = st.secrets[nombre]
            if valor is not None:
                return str(valor)
    except Exception:
        pass
    return os.getenv(nombre, defecto)


def obtener_hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()


def obtener_coordenadas_nodo() -> tuple[str, str, str]:
    lat = obtener_secreto("NODO_LAT", "-33.7330")
    lon = obtener_secreto("NODO_LON", "-70.7400")
    nombre = obtener_secreto("NODO_NOMBRE", "Nodo Buin · RM, Chile")
    return lat, lon, nombre


@st.cache_data(ttl=30, show_spinner=False)
def verificar_estado_red() -> tuple[bool, int | None]:
    for url in ("https://api.groq.com/openai/v1/models", "https://api.github.com"):
        try:
            inicio = datetime.now()
            resp = requests.get(url, timeout=2.5)
            latencia_ms = int((datetime.now() - inicio).total_seconds() * 1000)
            if resp.status_code < 500:
                return True, latencia_ms
        except Exception:
            continue
    return False, None


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Verde Metálico",
        "nucleo_activo": "U.L.T.R.O.N",
        "modo_ultron": MODOS_ULTRON[0],
        "voz_grave": True,
        "ultimo_audio": None,
        "voz_navegador_pendiente": None,
        "mensajes": [
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "texto": PROTOCOLO_GENERAL_ULTRON,
            }
        ],
        "notas": [],
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    if st.session_state.modo_ultron not in MODOS_ULTRON:
        st.session_state.modo_ultron = MODOS_ULTRON[0]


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
                margin: 0
