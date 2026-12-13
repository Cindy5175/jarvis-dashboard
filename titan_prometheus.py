from datetime import datetime
import os
import re
from urllib.parse import quote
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
    "Analizo con claridad, voy al grano y respondo con criterio. El núcleo está en línea. ¿Qué vamos a resolver?"
)

PROTOCOLO_ZIPA = (
    "Sub-núcleo ZIPA en línea desde Nodo Buin. Apoyo táctico, síntesis clara y ejecución directa bajo las órdenes de la jefa."
)

NUCLEOS_DISPONIBLES = ["U.L.T.R.O.N", "ZIPA"]

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "nombre_prompt": "español",
        "locale_voz": "es-CL",
        "saludo": "Aquí estoy, jefa. Activo con {emisor} desde Nodo Buin. ¿En qué te ayudo?",
        "sin_motor": (
            "Recibí tu consulta «{orden}» ({emisor} · modo {modo}), pero ahora mismo no respondió ningún motor externo. "
            "Verifica GROQ_API_KEY, GEMINI_API_KEY u OPENAI_API_KEY en Secrets o reintenta en unos segundos."
        ),
    },
    "Inglés": {
        "codigo": "en",
        "nombre_prompt": "inglés (English)",
        "locale_voz": "en-US",
        "saludo": "I am here, boss. Active with {emisor} from Buin Node. How can I help?",
        "sin_motor": (
            "I received \"{orden}\" ({emisor} · {modo} mode), but no external engine replied right now. "
            "Check GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in Secrets or retry shortly."
        ),
    },
    "Portugués": {
        "codigo": "pt",
        "nombre_prompt": "português (Português)",
        "locale_voz": "pt-BR",
        "saludo": "Estou aqui, chefe. Ativo com {emisor} a partir do Nó Buin. Como posso ajudar?",
        "sin_motor": (
            "Recebi \"{orden}\" ({emisor} · modo {modo}), mas nenhum motor externo respondeu agora. "
            "Confira GROQ_API_KEY, GEMINI_API_KEY ou OPENAI_API_KEY nos Secrets ou tente novamente em instantes."
        ),
    },
}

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
    "hello",
    "hi",
    "oi",
    "olá",
    "ola",
}

PROMPTS_NUCLEO = {
    "U.L.T.R.O.N": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile). "
        "Responde con precisión, coherencia y naturalidad a cualquier pregunta o tarea de la jefa, "
        "ya sea ciencia, biología, cálculo, ingeniería, programación o preguntas generales."
    ),
    "ZIPA": (
        "Eres ZIPA, el sub-núcleo táctico y analítico en el Nodo Buin (Chile), "
        "trabajando bajo las órdenes de la jefa. Responde con claridad, orden y coherencia directa."
    ),
}

PROMPTS_MODOS = {
    "Biotecnología": "Aplica rigor científico y biológico cuando corresponda, sin forzar tecnicismos si la pregunta es simple.",
    "Cálculo": "Verifica cifras, lógica y pasos con exactitud.",
    "Ingeniería": "Evalúa estructura, viabilidad y funcionamiento práctico cuando aplique.",
    "Auditoría y Estrés": "Revisa puntos débiles, supuestos y riesgos cuando sea pertinente.",
    "Red / OSINT / Automatización": "Prioriza datos verificables, claridad y automatización práctica.",
    "Contraste Dramático": "Sé concisa y directa, sin perder coherencia ni respuesta real.",
}

ACABADOS_ESTILO = {
    "Verde Metálico": {
        "borde": "#10b981",
        "fondo_banner": "linear-gradient(90deg, rgba(16,185,129,0.16), rgba(6,78,59,0.28))",
        "texto_acento": "#34d399",
    },
    "Rojo Metálico": {
        "borde": "#ef4444",
        "fondo_banner": "linear-gradient(90deg, rgba(239,68,68,0.16), rgba(127,29,29,0.28))",
        "texto_acento": "#f87171",
    },
    "Titanio Oscuro": {
        "borde": "#64748b",
        "fondo_banner": "linear-gradient(90deg, rgba(100,116,139,0.18), rgba(15,23,42,0.35))",
        "texto_acento": "#94a3b8",
    },
}


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            valor = st.secrets[nombre]
            if valor is not None:
                return str(valor).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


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
    for url in ("https://api.github.com", "https://httpbin.org/status/200"):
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
        "idioma_ultron": "Español",
        "traductor_activo": False,
        "idioma_traduccion": "Inglés",
        "voz_grave": True,
        "voz_navegador_pendiente": None,
        "voz_locale_pendiente": "es-CL",
        "ultimo_motor": "IA",
        "mensajes": [
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "motor": "Sistema",
                "texto": PROTOCOLO_GENERAL_ULTRON,
                "traduccion": "",
            }
        ],
        "notas": [],
        "misiones": [],
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    if st.session_state.nucleo_activo not in NUCLEOS_DISPONIBLES:
        st.session_state.nucleo_activo = "U.L.T.R.O.N"
    if st.session_state.modo_ultron not in MODOS_ULTRON:
        st.session_state.modo_ultron = MODOS_ULTRON[0]
    if st.session_state.idioma_ultron not in IDIOMAS_SOPORTADOS:
        st.session_state.idioma_ultron = "Español"
    if st.session_state.idioma_traduccion not in IDIOMAS_SOPORTADOS:
        st.session_state.idioma_traduccion = "Inglés"


def aplicar_estetica(estilo: dict) -> None:
    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: #061210;
                color: #e2e8f0;
            }}
            .block-container {{
                padding-top: 2.2rem !important;
                padding-bottom: 5rem !important;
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
            .login-sub {{
                font-size: 0.9rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                text-align: center;
                color: {estilo["texto_acento"]};
                margin: 0 0 10px 0;
            }}
            .msg-emisor {{
                font-size: 0.85rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                color: {estilo["texto_acento"]};
                margin: 0 0 4px 0;
            }}
            .msg-trad {{
                font-size: 0.9rem;
                color: #cbd5e1;
                border-left: 2px solid {estilo["borde"]};
                padding-left: 10px;
                margin-top: 8px;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_cabecera(estilo: dict, estado_enlace: str) -> None:
    ahora = obtener_hora_buin()
    fecha_inicial = ahora.strftime("%d-%m-%Y · %H:%M:%S")
    trad_tag = (
        f"TRAD: {st.session_state.idioma_traduccion.upper()}"
        if st.session_state.traductor_activo
        else "TRAD: OFF"
    )
    voz_tag = "ACTIVA" if st.session_state.voz_grave else "SILENCIO"
    idioma_tag = st.session_state.idioma_ultron.upper()
    nucleo_tag = st.session_state.nucleo_activo
    motor_tag = st.session_state.ultimo_motor.upper()

    components.html(
        f"""
        <div id="ultron-hdr" style="
            border: 1px solid {estilo["borde"]};
            background: {estilo["fondo_banner"]};
            border-radius: 10px;
            padding: 14px 18px;
            font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            box-sizing: border-box;
        ">
