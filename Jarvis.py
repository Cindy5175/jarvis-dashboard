import datetime
import io
import json
import math
import os
import random
import re
import sqlite3
import urllib.parse
import xml.etree.ElementTree as ET
import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except Exception:
    Groq = None
    GROQ_AVAILABLE = False

try:
    from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps
    PIL_AVAILABLE = True
except Exception:
    Image = None
    ImageChops = None
    ImageDraw = None
    ImageFilter = None
    ImageOps = None
    PIL_AVAILABLE = False

try:
    import numpy as np
    NUMPY_AVAILABLE = True
except Exception:
    np = None
    NUMPY_AVAILABLE = False

try:
    import cv2
    CV2_AVAILABLE = True
except Exception:
    cv2 = None
    CV2_AVAILABLE = False

try:
    import face_recognition
    FACE_REC_AVAILABLE = True
except Exception:
    face_recognition = None
    FACE_REC_AVAILABLE = False

st.set_page_config(
    page_title="Jarvis IA Autónomo",
    layout="wide",
    initial_sidebar_state="expanded",
)

NUCLEOS_DISPONIBLES = ["JARVIS", "VIERNES", "NOVA", "ARTEX"]

IDIOMAS_DISPONIBLES = {
    "Español (es-CL)": {"code": "es-CL", "nombre": "español (Chile)"},
    "English (en-US)": {"code": "en-US", "nombre": "English"},
    "Français (fr-FR)": {"code": "fr-FR", "nombre": "français"},
    "Português (pt-BR)": {"code": "pt-BR", "nombre": "português"},
    "Italiano (it-IT)": {"code": "it-IT", "nombre": "italiano"},
    "Deutsch (de-DE)": {"code": "de-DE", "nombre": "Deutsch"},
}
OPCIONES_IDIOMA = list(IDIOMAS_DISPONIBLES.keys())

MODELOS_GROQ_RESPALDO = [
    "llama-3.1-8b-instant",
    "llama-3.3-70b-versatile",
]

TEMAS_VISUALES = {
    "CIAN TÁCTICO": {
        "primary": "#00f3ff",
        "hover": "#0088cc",
        "bg": "#060913",
        "card_bg": "rgba(0, 243, 255, 0.06)",
        "grad_start": "#0a1128",
        "btn_text": "#060913",
    },
    "ALERTA ROJA": {
        "primary": "#ff3b3b",
        "hover": "#b30000",
        "bg": "#120507",
        "card_bg": "rgba(255, 59, 59, 0.08)",
        "grad_start": "#26080c",
        "btn_text": "#120507",
    },
    "SIGILO VERDE": {
        "primary": "#39ff14",
        "hover": "#1f9e08",
        "bg": "#040d06",
        "card_bg": "rgba(57, 255, 20, 0.06)",
        "grad_start": "#081c0c",
        "btn_text": "#040d06",
    },
    "ÁMBAR NOCTURNO": {
        "primary": "#ffb000",
        "hover": "#b87d00",
        "bg": "#120b03",
        "card_bg": "rgba(255, 176, 0, 0.07)",
        "grad_start": "#241605",
        "btn_text": "#120b03",
    },
}
OPCIONES_TEMA = list(TEMAS_VISUALES.keys())

PROTOCOLO_CONOCIMIENTO_BASE = " ".join([
    "PROTOCOLO DE CONOCIMIENTO SUPREMO COMPARTIDO (APLICABLE A TODOS LOS NUCLEOS):",
    "Responde con rigor tecnico, precision y claridad estructurada en:",
    "(1) Biologia (celular, genetica, fisiologia, evolucion, ecologia);",
    "(2) Matematicas y Aritmetica (algebra, funciones, geometria, trigonometria, estadistica,",
    "probabilidad, porcentajes, proporciones y resolucion paso a paso);",
    "(3) Geografia (geografia fisica, climas, cartografia, recursos, geopolitica y geografia de Chile y del mundo);",
    "(4) Historia (procesos historicos, cronologia, causas y consecuencias, historia universal, de America y de Chile);",
    "(5) Ciencia y Tecnologia (fisica, quimica, astronomia, computacion, algoritmos, redes, sistemas e ingenieria);",
    "(6) Calculos en general (explicar formulas, variables, unidades y verificar resultados);",
    "(7) Conocimiento Religioso y Secular (historia de las religiones, religiones comparadas, simbolos,",
    "tradiciones y etica religiosa, junto con filosofia secular, etica laica, humanismo, pensamiento",
    "critico y convivencia civica).",
    "Mantén siempre neutralidad respetuosa, claridad y rigor sin imponer dogmas.",
    "Explica pasos o formulas cuando ayude, respeta unidades y no inventes datos sin confirmar.",
])

ESTILO_CONVERSACIONAL_BASE = " ".join([
    "ESTILO DE DIALOGO: Habla de forma natural, cercana, espontánea y fluida, como un asistente personal",
    "de confianza que conoce bien a la usuaria (llámala 'jefa' con calidez y naturalidad, sin repetirlo en",
    "cada frase si suena forzado). Nunca repitas textualmente la pregunta del usuario entre comillas.",
    "Evita sonar rígido o como manual técnico en charla casual; conserva un toque sutil de chispa,",
    "humor liviano y elegancia seca cuando encaje, manteniendo siempre respeto, calidez y cero ofensas.",
    "Limita las bromas o guiños a una sola frase corta y oportuna en momentos cotidianos",
    "(saludos tarde en la mañana como ~10:30, avisos de comida, despedidas o cambios de idioma),",
    "y sé directo y claro cuando pida cálculos, datos o análisis.",
])

CARPETA_ROSTROS = "rostros_conocidos"
os.makedirs(CARPETA_ROSTROS, exist_ok=True)

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo_activo", "JARVIS")
st.session_state.setdefault("idioma_sistema", "Español (es-CL)")
st.session_state.setdefault("tema_visual", "CIAN TÁCTICO")
st.session_state.setdefault("voz_masculina_activa", True)
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("capa_radar", "SATELITAL // BUIN")
st.session_state.setdefault("notas_rapidas", [])
st.session_state.setdefault("modo_camara", "VISIÓN NOCTURNA")
st.session_state.setdefault("bitacora_sesion", [])
st.session_state.setdefault("alerta_dolar_max", 0.0)
st.session_state.setdefault("alerta_uf_max", 0.0)
st.session_state.setdefault("recordatorio_hora", "")
st.session_state.setdefault("recordatorio_texto", "")
st.session_state.setdefault("noticias_cache_lista", [])
st.session_state.setdefault("panel_nota_voz_abierto", False)
st.session_state.setdefault("borrador_nota_voz", "")
st.session_state.setdefault("detector_personas_activo", True)
st.session_state.setdefault("cooldown_deteccion_seg", 15)
st.session_state.setdefault("ultimo_aviso_persona", {"nombre": "", "ts": 0.0, "resumen": ""})
st.session_state.setdefault("historial_detecciones", [])
st.session_state.setdefault("groq_modelos_lista", [])
st.session_state.setdefault("groq_modelo_select", "")
st.session_state.setdefault("groq_modelo_manual", "")
st.session_state.setdefault("texto_a_traducir", "")
st.session_state.setdefault("resultado_traduccion", "")
st.session_state.setdefault("traduccion_valida", False)

PIN_SECRETO = "2805"
fn_db = "jarvis_misiones.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422


def obtener_api_key_groq() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            val = str(st.secrets["GROQ_API_KEY"]).strip()
            if val:
                return val
    except Exception:
        pass
    return os.environ.get("GROQ_API_KEY", "").strip()


API_KEY_GROQ = obtener_api_key_groq()

client_groq = None
if GROQ_AVAILABLE and API_KEY_GROQ:
    try:
        client_groq = Groq(api_key=API_KEY_GROQ)
    except Exception:
        client_groq = None


def listar_modelos_groq() -> list[str]:
    if client_groq is None:
        return []
    try:
        resp = client_groq.models.list()
        data = getattr(resp, "data", None) or []
        ids = []
        for m in data:
            mid = getattr(m, "id", None) or (m.get("id") if isinstance(m, dict) else None)
            if mid and not any(x in mid.lower() for x in ("whisper", "distil-whisper", "guard", "tts")):
                ids.append(mid)
        return sorted(set(ids))
    except Exception:
        return []


def obtener_modelo_groq_activo() -> str:
    manual = st.session_state.get("groq_modelo_manual", "").strip()
    if manual:
        return manual
    elegido = st.session_state.get("groq_modelo_select", "").strip()
    if elegido:
        return elegido
    disponibles = st.session_state.get("groq_modelos_lista", [])
    if disponibles:
        return disponibles[0]
    try:
        if "GROQ_MODEL" in st.secrets and str(st.secrets["GROQ_MODEL"]).strip():
            return str(st.secrets["GROQ_MODEL"]).strip()
    except Exception:
        pass
    env_m = os.environ.get("GROQ_MODEL", "").strip()
    if env_m:
        return env_m
    return MODELOS_GROQ_RESPALDO[0]


def invocar_chat_groq(mensajes, temperature=0.7, max_tokens=650):
    if client_groq is None:
        return None, "Sin conexión activa a Groq (revisa GROQ_API_KEY)."
    principal = obtener_modelo_groq_activo()
    disponibles = st.session_state.get("groq_modelos_lista", [])
    candidatos = [principal] + [m for m in (disponibles or MODELOS_GROQ_RESPALDO) if m != principal]
    ultimo_error = ""

    for modelo in candidatos:
        try:
            resp = client_groq.chat.completions.create(
                model=modelo,
                messages=mensajes,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            texto = (resp.choices[0].message.content or "").strip()
            if texto:
                return texto, None
        except Exception as e:
            ultimo_error = str(e)
            if "model_not_found" in ultimo_error or "404" in ultimo_error:
                continue
            return None, f"Error con modelo '{modelo}': {ultimo_error}"

    return None, f"Error de modelo en Groq: {ultimo_error}"


def obtener_tema_actual():
    nombre = st.session_state.get("tema_visual", "CIAN TÁCTICO")
    if nombre not in TEMAS_VISUALES:
        nombre = "CIAN TÁCTICO"
    return nombre, TEMAS_VISUALES[nombre]


def obtener_config_idioma(etiqueta_idioma=None):
    etiqueta = etiqueta_idioma or st.session_state.get("idioma_sistema", "Español (es-CL)")
    if etiqueta not in IDIOMAS_DISPONIBLES:
        etiqueta = "Español (es-CL)"
    return etiqueta, IDIOMAS_DISPONIBLES[etiqueta]


def registrar_evento(detalle: str):
    tz_chile = datetime.timezone(datetime.timedelta(hours=-3))
    stamp = datetime.datetime.now(tz_chile).strftime("%H:%M:%S")
    st.session_state.setdefault("bitacora_sesion", [])
    st.session_state["bitacora_sesion"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora_sesion"] = st.session_state["bitacora_sesion"][-25:]


def sanitizar_etiqueta_persona(nombre_raw: str) -> str:
    limpio = re.sub(r"[^A-Za-zÁÉÍÓÚáéíóúÑñ0-9 _-]", "", (nombre_raw or "").strip())
    limpio = re.sub(r"\s+", "_", limpio).strip("_")
    return limpio[:40]


def listar_rostros_conocidos():
    if not os.path.isdir(CARPETA_ROSTROS):
        return []
    exts = {".jpg", ".jpeg", ".png", ".webp"}
    archivos = []
    for fname in sorted(os.listdir(CARPETA_ROSTROS)):
        base, ext = os.path.splitext(fname)
        if ext.lower() in exts and base.strip():
            etiqueta = base.replace("_", " ").strip()
            archivos.append({
                "archivo": fname,
                "ruta": os.path.join(CARPETA_ROSTROS, fname),
                "etiqueta": etiqueta,
            })
    return archivos


def guardar_rostro_conocido(nombre_persona: str, img_bytes: bytes):
    if not PIL_AVAILABLE
