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
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except Exception:
    Image = None
    ImageDraw = None
    PIL_AVAILABLE = False

st.set_page_config(
    page_title="J.A.R.V.I.S. // IA - NUCLEO TACTICO SUPREMO",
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

PROTOCOLO_CONOCIMIENTO_BASE = (
    "PROTOCOLO DE CONOCIMIENTO SUPREMO COMPARTIDO (APLICABLE A TODOS LOS NUCLEOS): "
    "Responde con rigor tecnico, precision y claridad estructurada en: "
    "(1) Biologia (celular, genetica, fisiologia, evolucion, ecologia); "
    "(2) Matematicas y Aritmetica (algebra, funciones, geometria, trigonometria, estadistica, "
    "probabilidad, porcentajes, proporciones y resolucion paso a paso); "
    "(3) Geografia (geografia fisica, climas, cartografia, recursos, geopolitica y geografia de Chile y del mundo); "
    "(4) Historia (procesos historicos, cronologia, causas y consecuencias, historia universal, de America y de Chile); "
    "(5) Ciencia y Tecnologia (fisica, quimica, astronomia, computacion, algoritmos, redes, sistemas e ingenieria); "
    "(6) Calculos en general (explicar formulas, variables, unidades y verificar resultados); "
    "(7) Conocimiento Religioso y Secular (historia de las religiones, religiones comparadas, simbolos, "
    "tradiciones y etica religiosa, junto con filosofia secular, etica laica, humanismo, pensamiento "
    "critico y convivencia civica). Mantén siempre neutralidad respetuosa, claridad y rigor sin imponer dogmas. "
    "Explica pasos o formulas cuando ayude, respeta unidades y no inventes datos sin confirmar."
)

ESTILO_CONVERSACIONAL_BASE = (
    "ESTILO DE DIALOGO: Habla de forma natural, cercana, espontánea y fluida, como un asistente personal "
    "de confianza que conoce bien a la usuaria (llámala 'jefa' con calidez y naturalidad, sin repetirlo en "
    "cada frase si suena forzado). Nunca repitas textualmente la pregunta del usuario entre comillas. "
    "Evita sonar rígido o como manual técnico en charla casual; conserva un toque sutil de chispa e ironía "
    "elegante cuando encaje, manteniendo siempre empatía, claridad y precisión cuando haya datos o análisis."
)

PIN_SECRETO = "2805"
fn_db = "jarvis_misiones.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422


def leer_secreto_o_env(nombre: str, por_defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre]:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return os.environ.get(nombre, por_defecto).strip()


API_KEY_GROQ = leer_secreto_o_env("GROQ_API_KEY", "")
client_groq = None
motivo_groq = ""
if not GROQ_AVAILABLE:
    motivo_groq = "módulo groq no disponible"
elif not API_KEY_GROQ:
    motivo_groq = "GROQ_API_KEY vacía o no leída"
else:
    try:
        client_groq = Groq(api_key=API_KEY_GROQ)
    except Exception as e:
        motivo_groq = f"error al crear cliente: {e}"

def obtener_hora_chile() -> datetime.datetime:
    tz_chile = datetime.timezone(datetime.timedelta(hours=-3))
    return datetime.datetime.now(tz_chile)


def obtener_saludo_actual(ahora, lang_code="es-CL"):
    hora = ahora.hour
    base_lang = (lang_code or "es-CL").split("-")[0].lower()
    if base_lang == "en":
        if 0 <= hora < 12:
            return "Good morning"
        if 12 <= hora < 20:
            return "Good afternoon"
        return "Good evening"
    if base_lang == "fr":
        return "Bonjour" if 0 <= hora < 18 else "Bonsoir"
    if base_lang == "pt":
        if 0 <= hora < 12:
            return "Bom dia"
        if 12 <= hora < 18:
            return "Boa tarde"
        return "Boa noite"
    if base_lang == "it":
        if 0 <= hora < 12:
            return "Buongiorno"
        if 12 <= hora < 18:
            return "Buon pomeriggio"
        return "Buonasera"
    if base_lang == "de":
        if 0 <= hora < 12:
            return "Guten Morgen"
        if 12 <= hora < 18:
            return "Guten Tag"
        return "Guten Abend"
    if 0 <= hora < 12:
        return "Buenos días"
    if 12 <= hora < 20:
        return "Buenas tardes"
    return "Buenas noches"


def obtener_config_idioma(etiqueta_idioma=None):
    etiqueta = etiqueta_idioma or st.session_state.get("idioma_sistema", "Español (es-CL)")
    if etiqueta not in IDIOMAS_DISPONIBLES:
        etiqueta = "Español (es-CL)"
    return etiqueta, IDIOMAS_DISPONIBLES[etiqueta]


def obtener_saludo_nucleo(nucleo_nombre, etiqueta_idioma=None):
    ahora = obtener_hora_chile()
    _, cfg = obtener_config_idioma(etiqueta_idioma)
    lang_code = cfg["code"]
    base_lang = lang_code.split("-")[0].lower()
    saludo = obtener_saludo_actual(ahora, lang_code)
    pref = f"[{nucleo_nombre}] "

    if base_lang == "en":
        saludos_en = {
            "JARVIS": [
                f"{pref}{saludo}, Boss. Good to have you around; the servers were starting to wonder if you'd forgotten the password.",
                f"{pref}{saludo}, Boss. Ready when you are—what are we tackling first?",
            ],
            "VIERNES": [
                f"{pref}{saludo}, Boss! Let's get things moving. What's on your mind?",
                f"{pref}{saludo}, Boss! All systems warm and ready—what do you need?",
            ],
            "NOVA": [
                f"{pref}{saludo}, Boss! Buin Node is locked in. Where are we pointing our radar today?",
                f"{pref}{saludo}, Boss! Signal's clear from Buin—what shall we explore next?",
            ],
            "ARTEX": [
                f"{pref}{saludo}, Boss! ARTEX is online and sharp. What are we analyzing or building?",
                f"{pref}{saludo}, Boss! Ready for calculations, strategy, or straight talk.",
            ],
        }
        return random.choice(saludos_en.get(nucleo_nombre, [f"{pref}{saludo}, Boss. Right here with you."]))

    if base_lang == "fr":
        return f"{pref}{saludo}, patronne. Noyau {nucleo_nombre} actif à Buin—qu'est-ce qu'on fait ?"
    if base_lang == "pt":
        return f"{pref}{saludo}, chefe. Núcleo {nucleo_nombre} pronto em Buin—por onde começamos?"
    if base_lang == "it":
        return f"{pref}{saludo}, capa. Nucleo {nucleo_nombre} attivo da Buin—da dove partiamo?"
    if base_lang == "de":
        return f"{pref}{saludo}, Chefin. Kern {nucleo_nombre} in Buin ist bereit—woran gehen wir?"

    saludos = {
        "JARVIS": [
            f"{pref}{saludo}, jefa. Qué bueno verla por aquí; los servidores ya pensaban que se habían ido de vacaciones sin avisar.",
            f"{pref}{saludo}, jefa. Aquí estamos, listos para conversar o mover lo que haga falta. ¿Qué traemos hoy?",
            f"{pref}{saludo}, jefa. Un gusto saludarla—¿en qué andamos o qué le damos vuelta ahora?",
        ],
        "VIERNES": [
            f"{pref}¡{saludo}, jefa! Todo andando. ¿Qué encendemos o resolvemos primero?",
            f"{pref}¡{saludo}, jefa! Por acá con toda la pila puesta. ¿Qué tienes en mente?",
        ],
        "NOVA": [
            f"{pref}¡{saludo}, jefa! Enlace firme desde Buin. ¿Qué tema o proyecto exploramos ahora?",
            f"{pref}¡{saludo}, jefa! Radar despejado por acá—¿hacia dónde vamos hoy?",
        ],
        "ARTEX": [
            f"{pref}¡{saludo}, jefa! En línea y afinado. ¿Calculamos, revisamos o conversamos directo?",
            f"{pref}¡{saludo}, jefa! Listo para entrar en materia cuando usted diga.",
        ],
    }
    return random.choice(saludos.get(nucleo_nombre, [f"{pref}{saludo}, jefa. Aquí estoy."]))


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
st.session_state.setdefault("mensajes", [
    {
        "role": "assistant",
        "content": obtener_saludo_nucleo("JARVIS", "Español (es-CL)"),
    }
])


def obtener_tema_actual():
    nombre = st.session_state.get("tema_visual", "CIAN TÁCTICO")
    if nombre not in TEMAS_VISUALES:
        nombre = "CIAN TÁCTICO"
    return nombre, TEMAS_VISUALES[nombre]


def registrar_evento(detalle: str):
    stamp = obtener_hora_chile().strftime("%H:%M:%S")
    st.session_state.setdefault("bitacora_sesion", [])
    st.session_state["bitacora_sesion"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora_sesion"] = st.session_state["bitacora_sesion"][-25:]


def init_db():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        cursor = conn.cursor()
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS misiones ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "tarea TEXT NOT NULL, "
            "estado TEXT DEFAULT 'Pendiente')"
        )
        cursor.execute(
            "CREATE TABLE IF NOT EXISTS memory ("
            "key_id TEXT PRIMARY KEY, "
            "fact_text TEXT, "
            "category TEXT)"
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


init_db()


class JarvisMemory:
    def __init__(self, db_path=fn_db):
        self.db_path = db_path

    def remember_fact(self, key_id: str, fact_text: str):
        try:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=5)
            cursor = conn.cursor()
            cursor.execute(
                "INSERT OR REPLACE INTO memory (key_id, fact_text, category) VALUES (?, ?, ?)",
                (key_id, fact_text, "general"),
            )
            conn.commit()
            conn.close()
        except Exception:
            pass

    def get_recent_facts(self, limit: int = 5):
        try:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=5)
            cursor = conn.cursor()
            cursor.execute("SELECT fact_text FROM memory ORDER BY rowid DESC LIMIT ?", (limit,))
            rows = [r[0] for r in cursor.fetchall() if r and r[0]]
            conn.close()
            return rows
        except Exception:
            return []

    def clear_facts(self):
        try:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=5)
            cursor = conn.cursor()
            cursor.execute("DELETE FROM memory")
            conn.commit()
            conn.close()
        except Exception:
            pass


jarvis_mem = JarvisMemory()


def agregar_mision(tarea):
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        cursor = conn.cursor()
        cursor.execute("INSERT INTO misiones (tarea) VALUES (?)", (tarea,))
        conn.commit()
        conn.close()
        registrar_evento(f"Misión añadida: {tarea}")
    except Exception:
        pass


def obtener_misiones():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        cursor = conn.cursor()
        cursor.execute("SELECT id, tarea, estado FROM misiones ORDER BY id ASC")
        rows = cursor.fetchall()
        conn.close()
        return rows
    except Exception:
        return []


def limpiar_misiones():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        cursor = conn.cursor()
        cursor.execute("DELETE FROM misiones")
        conn.commit()
        conn.close()
        registrar_evento("Misiones purgadas")
    except Exception:
        pass


@st.cache_data(ttl=300)
def obtener_indicadores_chile():
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) JARVIS-Dashboard/1.0",
        "Accept": "application/json",
    }
    for _ in range(2):
        try:
            resp = requests.get("https://mindicador.cl/api", headers=headers, timeout=4)
            if resp.status_code == 200:
                data = resp.json()
                dolar = data.get("dolar", {}).get("valor")
                euro = data.get("euro", {}).get("valor")
                uf = data.get("uf", {}).get("valor")
                utm = data.get("utm", {}).get("valor")
                if dolar and euro and uf:
                    return {
                        "dolar": float(dolar),
                        "euro": float(euro),
                        "uf": float(uf),
                        "utm": float(utm) if utm else 0.0,
                        "ok": True,
                        "respaldo": False,
                    }
        except Exception:
            pass

    return {
        "dolar": 950.00,
        "euro": 1030.00,
        "uf": 38000.00,
        "utm": 67000.00,
        "ok": True,
        "respaldo": True,
    }


def describir_clima_codigo(code):
    mapa = {
        0: "despejado",
        1: "mayormente despejado",
        2: "parcialmente nublado",
        3: "nublado",
        45: "con neblina",
        61: "con lluvia leve",
        63: "con lluvia moderada",
        80: "con chubascos",
        95: "con tormenta electrica",
    }
    return mapa.get(code, "condiciones variables")


@st.cache_data(ttl=600)
def obtener_clima_buin():
    url = (
        f"https://api.open-meteo.com/v1/forecast"
        f"?latitude={BUIN_LAT}&longitude={BUIN_LON}"
        f"&current=temperature_2m,weather_code&timezone=America%2FSantiago"
    )
    try:
        resp = requests.get(url, timeout=4)
        if resp.status_code == 200:
            current = resp.json().get("current") or {}
            temp = current.get("temperature_2m")
            code = int(current.get("weather_code", 0))
            if temp is not None:
                return {
                    "temp_c": round(float(temp), 1),
                    "condicion": describir_clima_codigo(code),
                }
    except Exception:
        pass
    return {"temp_c": None, "condicion": "sin lectura en vivo"}


@st.cache_data(ttl=600)
def obtener_noticias_rss(consulta="Chile tecnología finanzas", limite=5):
    q_encoded = urllib.parse.quote(consulta.strip() or "Chile")
    url = f"https://news.google.com/rss/search?q={q_encoded}&hl=es-419&gl=CL&ceid=CL:es-419"
    headers = {"User-Agent": "Mozilla/5.0 (JARVIS-Node-Buin/1.0)"}
    resultados = []
    try:
        resp = requests.get(url, headers=headers, timeout=4)
        if resp.status_code == 200 and resp.content:
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:limite]:
                titulo_el = item.find("title")
                link_el = item.find("link")
                pub_el = item.find("pubDate")
                titulo = (titulo_el.text or "").strip() if titulo_el is not None else ""
                enlace = (link_el.text or "").strip() if link_el is not None else ""
                fecha = (pub_el.text or "")[:16].strip() if pub_el is not None else ""
                if titulo:
                    resultados.append({"titulo": titulo, "link": enlace, "fecha": fecha})
    except Exception:
        pass
    return resultados


def fmt_clp(valor):
    return "$" + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def purgar_chat(nucleo_nombre):
    st.session_state["mensajes"] = [
        {
            "role": "assistant",
            "content": obtener_saludo_nucleo(nucleo_nombre, st.session_state.get("idioma_sistema")),
        }
    ]
    st.session_state["pendiente_voz"] = None
    registrar_evento(f"Chat purgado en núcleo {nucleo_nombre}")


def construir_reporte_texto(indicadores, clima_buin):
    ahora = obtener_hora_chile()
    misiones = obtener_misiones()
    recuerdos = jarvis_mem.get_recent_facts(20)
    notas = st.session_state.get("notas_rapidas", [])
    bitacora = st.session_state.get("bitacora_sesion", [])

    lineas = [
        "====================================================",
        f"REPORTE TACTICO // J.A.R.V.I.S. - NUCLEO {st.session_state.nucleo_activo}",
        f"NODO: BUIN, CHILE ({BUIN_LAT}, {BUIN_LON})",
        f"FECHA/HORA CHILE: {ahora.strftime('%d/%m/%Y %H:%M:%S')}",
        f"IDIOMA: {st.session_state.idioma_sistema} | TEMA: {st.session_state.tema_visual}",
        "====================================================",
        "",
        "[1] INDICADORES Y METEOROLOGIA",
        f"- Dolar Observado: {fmt_clp(indicadores['dolar'])}",
        f"- Euro: {fmt_clp(indicadores['euro'])}",
        f"- UF: {fmt_clp(indicadores['uf'])}",
        f"- Clima Buin: {clima_buin.get('temp_c', 'N/D')} C ({clima_buin.get('condicion', 'N/D')})",
        "",
        "[2] MISIONES ACTIVAS",
    ]
    if misiones:
        for mid, tarea, estado in misiones:
            lineas.append(f"- #{mid}: {tarea} [{estado}]")
    else:
        lineas.append("- Sin misiones activas.")

    lineas.append("")
    lineas.append("[3] NOTAS RAPIDAS")
    if notas:
        for idx, n in enumerate(notas, 1):
            lineas.append(f"- {idx}. {n}")
    else:
        lineas.append("- Sin notas rapidas.")

    lineas.append("")
    lineas.append("[4] MEMORIA PERSISTENTE")
    if recuerdos:
        for r in recuerdos:
            lineas.append(f"- {r}")
    else:
        lineas.append("- Sin recuerdos registrados.")

    lineas.append("")
    lineas.append("[5] BITACORA DE SESION")
    if bitacora:
        for ev in bitacora[-15:]:
            lineas.append(f"- {ev}")
    else:
        lineas.append("- Sin eventos en bitacora.")

    return "\n".join(lineas)


def generar_pdf_simple(texto_contenido: str) -> bytes:
    def esc_pdf(s: str) -> str:
        s_ascii = s.encode("latin-1", "replace").decode("latin-1")
        return s_ascii.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    lineas_raw = texto_contenido.splitlines() or ["REPORTE JARVIS NODO BUIN"]
    lineas_envueltas = []
    for ln in lineas_raw:
        if len(ln) <= 84:
            lineas_envueltas.append(ln)
        else:
            for i in range(0, len(ln), 84):
                lineas_envueltas.append(ln[i:i + 84])
    lineas_envueltas = lineas_envueltas[:48]

    ops = ["BT", "/F1 10 Tf", "40 755 Td", "14 TL"]
    for idx, ln in enumerate(lineas_envueltas):
        if idx == 0:
            ops.append(f"({esc_pdf(ln)}) Tj")
        else:
            ops.append(f"T* ({esc_pdf(ln)}) Tj")
    ops.append("ET")
    stream_bytes = "\n".join(ops).encode("latin-1")

    objetos = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1") + stream_bytes + b"\nendstream\nendobj\n",
    ]

    pdf_buf = io.BytesIO()
    pdf_buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objetos:
        offsets.append(pdf_buf.tell())
        pdf_buf.write(obj)

    xref_pos = pdf_buf.tell()
    pdf_buf.write(f"xref\n0 {len(objetos) + 1}\n".encode("latin-1"))
    pdf_buf.write(b"0000000000 65535 f \n")
    for off in offsets[1:]:
        pdf_buf.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    pdf_buf.write(
        f"trailer\n<< /Size {len(objetos) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF".encode("latin-1")
    )
    return pdf_buf.getvalue()


def generar_tarjeta_jpg(indicadores, clima_buin, color_hex="#00f3ff") -> bytes:
    if not PIL_AVAILABLE:
        return b""
    ahora = obtener_hora_chile()
    w, h = 900, 500
    img = Image.new("RGB", (w, h), (6, 9, 19))
    draw = ImageDraw.Draw(img)

    draw.rectangle([16, 16, w - 16, h - 16], outline=color_hex, width=3)
    draw.rectangle([28, 28, w - 28, 96], outline=color_hex, width=2)
    draw.text((48, 46), f"J.A.R.V.I.S. // NUCLEO {st.session_state.nucleo_activo}", fill=color_hex)
    draw.text((48, 70), f"NODO BUIN, CHILE  |  {ahora.strftime('%d/%m/%Y %H:%M:%S')}  |  {st.session_state.capa_radar}", fill=color_hex)

    cx, cy = 690, 275
    for rad in (120, 88, 54):
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], outline=color_hex, width=2)
    draw.line([cx - 135, cy, cx + 135, cy], fill=color_hex, width=1)
    draw.line([cx, cy - 135, cx, cy + 135], fill=color_hex, width=1)
    draw.text((cx - 46, cy + 132), "BUIN -33.73 S", fill=color_hex)

    y_pos = 130
    datos_vis = [
        f"DOLAR OBS : {fmt_clp(indicadores['dolar'])}",
        f"EURO      : {fmt_clp(indicadores['euro'])}",
        f"UF CHILE  : {fmt_clp(indicadores['uf'])}",
        f"CLIMA BUIN: {clima_buin.get('temp_c', 'N/D')} C ({clima_buin.get('condicion', 'N/D')})",
        f"MISIONES  : {len(obtener_misiones())} ACTIVAS",
        f"IDIOMA    : {st.session_state.idioma_sistema}",
    ]
    for linea in datos_vis:
        draw.rectangle([42, y_pos - 6, 510, y_pos + 24], outline=color_hex, width=1)
        draw.text((56, y_pos + 2), linea, fill=color_hex)
        y_pos += 44

    draw.text((48, h - 46), "ARCHIVO TACTICO EXPORTADO DESDE CONSOLA SUPREMA", fill=color_hex)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=92)
    return out.getvalue()


def convertir_imagen_a_jpg(archivo_subido) -> bytes:
    if not PIL_AVAILABLE or archivo_subido is None:
        return b""
    try:
        im = Image.open(archivo_subido)
        if im.mode in ("RGBA", "P", "LA"):
            fondo = Image.new("RGB", im.size, (6, 9, 19))
            if im.mode == "P":
                im = im.convert("RGBA")
            fondo.paste(im, mask=im.split()[-1] if im.mode == "RGBA" else None)
            im = fondo
        else:
            im = im.convert("RGB")
        out = io.BytesIO()
        im.save(out, format="JPEG", quality=92)
        return out.getvalue()
    except Exception:
        return b""


def construir_emblema_nucleo_svg(color_main="#00f3ff", size=54):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" '
        f'style="flex-shrink:0;" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="40" cy="40" r="36" fill="none" stroke="{color_main}" stroke-width="1.8" stroke-dasharray="7 4"/>'
        f'<circle cx="40" cy="40" r="29" fill="none" stroke="{color_main}" stroke-width="2.2"/>'
        f'<circle cx="40" cy="40" r="23" fill="none" stroke="{color_main}" stroke-width="1.2" stroke-dasharray="3 3" opacity="0.8"/>'
        f'<polygon points="21,28 59,28 40,61" fill="none" stroke="{color_main}" stroke-width="3" stroke-linejoin="round"/>'
        f'<polygon points="27,31 53,31 40,54" fill="{color_main}" opacity="0.28"/>'
        f'<polygon points="33,34 47,34 40,46" fill="{color_main}" opacity="0.55"/>'
        f'<circle cx="40" cy="37" r="4.2" fill="#ffffff"/>'
        f'</svg>'
    )


def renderizar_banner_vivo(nucleo_activo, capa_radar, color_main="#00f3ff", grad_start="#0a1128", bg_dark="#060913"):
    ahora_chile = obtener_hora_chile()
    emblema_svg = construir_emblema_nucleo_svg(color_main=color_main, size=56)
    html_banner = (
        f'<div style="border:1.5px solid {color_main};background:linear-gradient(135deg,{grad_start} 0%,{bg_dark} 100%);'
        f'padding:14px 18px;border-radius:10px;margin:0 auto 14px auto;max-width:860px;font-family:monospace;color:{color_main};">'
        f'<div style="display:flex;justify-content:space-between;align-items:center;font-size:0.68rem;letter-spacing:1px;opacity:0.85;margin-bottom:8px;border-bottom:1px solid {color_main}33;padding-bottom:5px;">'
        f'<span>STARK-HUD // NODO BUIN (-33.73°S, -70.74°W)</span>'
        f'<span>POWER 100% • ARC-CORE LOCKED</span>'
        f'</div>'
        f'<div style="display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap;">'
        f'{emblema_svg}'
        f'<div style="text-align:left;">'
        f'<h2 style="margin:0;color:{color_main};font-size:1.5rem;letter-spacing:1px;">J.A.R.V.I.S. // {nucleo_activo}</h2>'
        f'<div id="reloj-vivo-buin" style="font-size:0.84rem;opacity:0.94;color:{color_main};margin-top:3px;">'
        f'NODO BUIN, CHILE • {ahora_chile.strftime("%d/%m/%Y %H:%M:%S")} • {capa_radar}</div>'
        f'</div>'
        f'</div>'
        f'</div>'
        "<script>(function(){try{"
        'const el=document.getElementById("reloj-vivo-buin");'
        f'const capa={json.dumps(capa_radar)};'
        "function pad(n){return String(n).padStart(2,'0');}"
        "function actualizarReloj(){"
        "if(!el)return;"
        "const now=new Date();"
        "const utcMs=now.getTime()+(now.getTimezoneOffset()*60000);"
        "const cl=new Date(utcMs-(3*3600000));"
        "const fecha=pad(cl.getDate())+'/'+pad(cl.getMonth()+1)+'/'+cl.getFullYear();"
        "const hora=pad(cl.getHours())+':'+pad(cl.getMinutes())+':'+pad(cl.getSeconds());"
        "el.textContent='NODO BUIN, CHILE • '+fecha+' '+hora+' • '+capa;"
        "}"
        "if(window.__jarvisRelojTimer)clearInterval(window.__jarvisRelojTimer);"
        "actualizarReloj();"
        "window.__jarvisRelojTimer=setInterval(actualizarReloj,1000);"
        "}catch(e){}})();</script>"
    )
    try:
        components.html(html_banner, height=122)
    except Exception:
        st.markdown(
            f'<div style="border:1px solid {color_main};padding:12px;border-radius:8px;">'
            f'<h2 style="margin:0;">J.A.R.V.I.S. // {nucleo_activo}</h2>'
            f'<div>NODO BUIN, CHILE • {ahora_chile.strftime("%d/%m/%Y %H:%M:%S")} • {capa_radar}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )


def renderizar_globo_orbital(capa_actual, color_main="#00f3ff"):
    html_globo = (
        f'<div style="border:1px solid {color_main};background:#040a17;border-radius:6px;padding:6px;font-family:monospace;color:{color_main};text-align:center;box-sizing:border-box;">'
        '<canvas id="holo-globe-canvas" width="250" height="106" style="width:100%;height:106px;border-radius:4px;display:block;"></canvas>'
        f'<div style="font-size:0.65rem;line-height:1.25;opacity:0.92;margin-top:4px;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">ORBITAL LINK • {capa_actual}</div>'
        '<div style="font-size:0.59rem;line-height:1.2;opacity:0.75;margin-top:2px;">TELEMETRÍA ORBITAL • -33.73°S, -70.74°W</div>'
        "</div>"
        "<script>(function(){try{"
        'const c=document.getElementById("holo-globe-canvas");'
        "if(!c)return;const ctx=c.getContext('2d');"
        f'const mainColor={json.dumps(color_main)};'
        "let ang=0;"
        "function step(){ang+=0.04;ctx.clearRect(0,0,c.width,c.height);"
        "const cx=c.width/2,cy=c.height/2,r=34;"
        "ctx.strokeStyle=mainColor+'66';ctx.lineWidth=1;"
        "ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.stroke();"
        "ctx.beginPath();ctx.ellipse(cx,cy,r*Math.cos(ang*0.4)||5,r,0,0,Math.PI*2);ctx.stroke();"
        "ctx.beginPath();ctx.ellipse(cx,cy,r,r*0.35,0.25,0,Math.PI*2);ctx.stroke();"
        "const ox=cx+Math.cos(ang)*(r+12);const oy=cy+Math.sin(ang)*11;"
        "ctx.fillStyle='#39ff14';ctx.beginPath();ctx.arc(ox,oy,3,0,Math.PI*2);ctx.fill();"
        "ctx.fillStyle=mainColor;ctx.font='9px monospace';"
        "ctx.fillText('BUIN -33.73°S',6,11);ctx.fillText('SAT-07 [LOCK]',c.width-76,c.height-6);}"
        "if(window.__jarvisGloboTimer)clearInterval(window.__jarvisGloboTimer);"
        "step();window.__jarvisGloboTimer=setInterval(step,80);"
        "}catch(e){}})();</script>"
    )
    components.html(html_globo, height=144)


def renderizar_camara_nocturna(modo_cam, color_tema="#00f3ff"):
    tinte = "#39ff14" if modo_cam == "VISIÓN NOCTURNA" else "#ff5500"
    html_cam = (
        f'<div style="border:1px solid {color_tema};background:#05080f;border-radius:6px;padding:6px;font-family:monospace;color:{tinte};">'
        f'<div style="font-size:0.68rem;margin-bottom:4px;">CAM-01 // {modo_cam} // BUIN</div>'
        f'<div style="height:68px;border:1px dashed {tinte}66;border-radius:4px;display:flex;align-items:center;justify-content:center;font-size:0.72rem;background:radial-gradient(circle,{tinte}18,transparent 75%);">'
        f'SCANNING SECTOR -33.7325, -70.7422'
        f'</div></div>'
    )
    components.html(html_cam, height=106)


def renderizar_microfono_voz(color_main="#00f3ff", btn_text="#060913"):
    _, cfg_lang = obtener_config_idioma()
    lang_code = cfg_lang["code"]
    html_mic = (
        f'<div style="display:flex;align-items:center;gap:10px;margin:6px 0 12px 0;font-family:monospace;">'
        f'<button id="btn-voz-jarvis" type="button" style="background:{color_main};color:{btn_text};border:none;padding:7px 14px;border-radius:6px;font-weight:700;cursor:pointer;">'
        f'🎤 Dictar orden ({lang_code})</button>'
        f'<span id="estado-voz-jarvis" style="font-size:0.78rem;color:{color_main};opacity:0.9;">Listo para dictar</span>'
        f'</div>'
        "<script>(function(){try{"
        "const btn=document.getElementById('btn-voz-jarvis');"
        "const stEl=document.getElementById('estado-voz-jarvis');"
        "const SR=window.SpeechRecognition||window.webkitSpeechRecognition;"
        "if(!btn||!stEl)return;"
        "if(!SR){stEl.textContent='Micrófono no soportado en este navegador';return;}"
        "btn.onclick=function(){"
        "const rec=new SR();"
        f"rec.lang={json.dumps(lang_code)};"
        "rec.interimResults=false;rec.maxAlternatives=1;"
        "stEl.textContent='Escuchando...';"
        "rec.onresult=function(ev){"
        "const txt=(ev.results[0]&&ev.results[0][0]&&ev.results[0][0].transcript)||'';"
        "stEl.textContent=txt?'Dictado: \"'+txt+'\" (cópialo o pégalo en el chat)':'Sin voz detectada';"
        "};"
        "rec.onerror=function(){stEl.textContent='Error al capturar audio';};"
        "rec.start();"
        "};"
        "}catch(e){}})();</script>"
    )
    components.html(html_mic, height=48)


def programar_voz(texto: str):
    if st.session_state.get("voz_masculina_activa", True) and texto:
        st.session_state["pendiente_voz"] = str(texto)[:600]


def reproducir_voz_pendiente():
    txt = st.session_state.get("pendiente_voz")
    if not txt or not st.session_state.get("voz_masculina_activa", True):
        return
    st.session_state["pendiente_voz"] = None
    _, cfg_lang = obtener_config_idioma()
    lang_code = cfg_lang["code"]
    html_tts = (
        "<script>(function(){try{"
        "if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        f"const u=new SpeechSynthesisUtterance({json.dumps(txt)});"
        f"u.lang={json.dumps(lang_code)};"
        "u.pitch=0.65;u.rate=1.0;"
        "const voices=window.speechSynthesis.getVoices()||[];"
        "const langPrefix=u.lang.split('-')[0].toLowerCase();"
        "const cand=voices.find(v=>(v.lang||'').toLowerCase().startsWith(langPrefix)&&/male|jorge|diego|pablo|carlos|david|daniel/i.test(v.name||''))"
        "||voices.find(v=>(v.lang||'').toLowerCase().startsWith(langPrefix));"
        "if(cand)u.voice=cand;"
        "window.speechSynthesis.speak(u);"
        "}catch(e){}})();</script>"
    )
    components.html(html_tts, height=0)


def generar_respuesta_coherente(nucleo_nombre: str, texto_usuario: str, etiqueta_idioma: str = "Español (es-CL)") -> str:
    _, cfg_idioma = obtener_config_idioma(etiqueta_idioma)
    idioma_txt = cfg_idioma.get("nombre", "español (Chile)")
    recuerdos = jarvis_mem.get_recent_facts(6)
    recuerdos_txt = "; ".join(recuerdos) if recuerdos else "Ninguno registrado."

    system_prompt = (
        f"Eres {nucleo_nombre}, operando desde el Nodo Buin, Chile. "
        f"Responde siempre en {idioma_txt}. "
        f"{PROTOCOLO_CONOCIMIENTO_BASE} "
        f"{ESTILO_CONVERSACIONAL_BASE} "
        f"Contexto de memoria persistente: {recuerdos_txt}"
    )

    mensajes_api = [{"role": "system", "content": system_prompt}]
    for m in st.session_state.get("mensajes", [])[-8:]:
        rol = m.get("role")
        contenido = m.get("content")
        if rol in ("user", "assistant") and contenido:
            mensajes_api.append({"role": rol, "content": contenido})

    if client_groq is not None:
        modelos_candidatos = [
            "llama-3.3-70b-versatile",
            "llama-3.1-8b-instant",
        ]
        ultimo_error = None
        for modelo in modelos_candidatos:
            try:
                completion = client_groq.chat.completions.create(
                    model=modelo,
                    messages=mensajes_api,
                    temperature=0.65,
                    max_tokens=1200,
                )
                salida = (completion.choices[0].message.content or "").strip()
                if salida:
                    return salida
            except Exception as exc:
                ultimo_error = exc
                continue

        registrar_evento(f"Error Groq en {nucleo_nombre}: {ultimo_error}")
        return (
            f"[{nucleo_nombre}] Tuve un problema al consultar el motor Groq en este momento, jefa "
            f"({ultimo_error}). Si quieres, intentamos de nuevo en unos segundos."
        )

    return (
        f"[{nucleo_nombre}] El enlace con Groq no está activo ahora mismo (revisa `GROQ_API_KEY` "
        f"o la instalación de `groq`), así que solo puedo operar con funciones locales en Buin."
    )


_, tema_cfg = obtener_tema_actual()
C_PRI = tema_cfg["primary"]
C_HOV = tema_cfg["hover"]
C_BG = tema_cfg["bg"]
C_CARD = tema_cfg["card_bg"]
C_GRAD = tema_cfg["grad_start"]
C_BTXT = tema_cfg["btn_text"]

st.markdown(
    f"""
    <style>
    .stApp {{
        background: radial-gradient(circle at 50% 0%, {C_GRAD} 0%, {C_BG} 70%);
        color: {C_PRI};
    }}
    [data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {C_GRAD} 0%, {C_BG} 100%);
        border-right: 1px solid {C_PRI}55;
    }}
    [data-testid="stSidebar"] * {{
        color: {C_PRI};
    }}
    .stButton > button, .stDownloadButton > button {{
        background: linear-gradient(135deg, {C_PRI} 0%, {C_HOV} 100%);
        color: {C_BTXT} !important;
        border: 1px solid {C_PRI};
        font-weight: 700;
        border-radius: 6px;
        font-family: monospace;
    }}
    .stButton > button:hover, .stDownloadButton > button:hover {{
        filter: brightness(1.12);
        border-color: #ffffff;
    }}
    [data-testid="stExpander"] {{
        border: 1px solid {C_PRI}66 !important;
        background: {C_CARD} !important;
        border-radius: 8px !important;
        margin-bottom: 8px;
    }}
    [data-testid="stExpander"] summary {{
        color: {C_PRI} !important;
        font-family: monospace;
        font-weight: 700;
    }}
    [data-testid="stExpander"] summary:hover {{
        color: #ffffff !important;
    }}
    .stTextInput input, .stNumberInput input, div[data-baseweb="select"] > div {{
        background-color: {C_BG} !important;
        color: {C_PRI} !important;
        border-color: {C_PRI}77 !important;
        font-family: monospace;
    }}
    [data-testid="stChatMessage"] {{
        background: {C_CARD} !important;
        border: 1px solid {C_PRI}55 !important;
        border-radius: 10px !important;
        padding: 8px 12px !important;
        margin-bottom: 10px !important;
    }}
    [data-testid="stChatMessage"] p, [data-testid="stChatMessage"] li, [data-testid="stChatMessage"] span {{
        color: #e8f8ff !important;
    }}
    [data-testid="stChatInput"] textarea {{
        background-color: {C_BG} !important;
        color: {C_PRI} !important;
        border: 1.5px solid {C_PRI}88 !important;
        border-radius: 8px !important;
        font-family: monospace;
    }}
    [data-testid="stChatInput"] button {{
        color: {C_PRI} !important;
    }}
    .econ-card {{
        border: 1px solid {C_PRI}88;
        background: linear-gradient(145deg, {C_CARD}, {C_BG});
        border-radius: 8px;
        padding: 10px 12px;
        font-family: monospace;
        margin-bottom: 8px;
        box-shadow: 0 0 12px {C_PRI}18;
    }}
    .econ-label {{
        display: block;
        font-size: 0.72rem;
        opacity: 0.9;
        color: {C_PRI};
    }}
    .econ-val {{
        display: block;
        font-size: 1.05rem;
        font-weight: 700;
        margin-top: 2px;
        color: #ffffff;
    }}
    a.tactical-link-btn {{
        display: block;
        text-decoration: none;
        color: {C_PRI};
        border: 1px solid {C_PRI}77;
        background: {C_CARD};
        padding: 6px 10px;
        border-radius: 6px;
        margin-bottom: 6px;
        font-family: monospace;
        font-size: 0.82rem;
    }}
    a.tactical-link-btn:hover {{
        background: {C_HOV}44;
        color: #ffffff;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state["autorizado"]:
    st.markdown(
        f'<div style="max-width:440px;margin:48px auto;padding:24px;border:1.5px solid {C_PRI};'
        f'border-radius:10px;background:{C_CARD};font-family:monospace;">'
        f'<div style="display:flex;align-items:center;gap:12px;margin-bottom:12px;">'
        f'{construir_emblema_nucleo_svg(color_main=C_PRI, size=48)}'
        f'<div><h2 style="margin:0;color:{C_PRI};">J.A.R.V.I.S. // ACCESO</h2>'
        f'<div style="font-size:0.78rem;opacity:0.85;">NODO BUIN, CHILE</div></div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    with st.form("form_pin_jarvis"):
        pin_ingresado = st.text_input("PIN de acceso", type="password", placeholder="Ingresa el PIN")
        entrar_btn = st.form_submit_button("🔓 Desbloquear Consola", use_container_width=True)
    if entrar_btn:
        if pin_ingresado.strip() == PIN_SECRETO:
            st.session_state["autorizado"] = True
            registrar_evento("Acceso concedido al Nodo Buin")
            st.rerun()
        else:
            st.error("PIN incorrecto.")
else:
    indicadores_base = obtener_indicadores_chile()
    clima_buin = obtener_clima_buin()

    with st.sidebar:
        st.markdown(f"### ⚙️ CONTROL // {st.session_state.nucleo_activo}")

        nucleo_sel = st.selectbox(
            "Núcleo activo:",
            NUCLEOS_DISPONIBLES,
            index=NUCLEOS_DISPONIBLES.index(st.session_state.nucleo_activo),
        )
        if nucleo_sel != st.session_state.nucleo_activo:
            st.session_state.nucleo_activo = nucleo_sel
            purgar_chat(nucleo_sel)
            st.rerun()

        idioma_sel = st.selectbox(
            "Idioma:",
            OPCIONES_IDIOMA,
            index=OPCIONES_IDIOMA.index(st.session_state.idioma_sistema),
        )
        if idioma_sel != st.session_state.idioma_sistema:
            st.session_state.idioma_sistema = idioma_sel
            registrar_evento(f"Idioma cambiado a {idioma_sel}")
            st.rerun()

        tema_sel = st.selectbox(
            "Tema visual:",
            OPCIONES_TEMA,
            index=OPCIONES_TEMA.index(st.session_state.tema_visual),
        )
        if tema_sel != st.session_state.tema_visual:
            st.session_state.tema_visual = tema_sel
            registrar_evento(f"Tema visual cambiado a {tema_sel}")
            st.rerun()

        st.session_state.voz_masculina_activa = st.checkbox(
            "🔊 Síntesis de voz activa",
            value=st.session_state.voz_masculina_activa,
        )

        cs1, cs2 = st.columns(2)
        if cs1.button("🧹 Limpiar Chat", use_container_width=True):
            purgar_chat(st.session_state.nucleo_activo)
            st.rerun()
        if cs2.button("🔒 Bloquear", use_container_width=True):
            st.session_state.autorizado = False
            registrar_evento("Consola bloqueada")
            st.rerun()

        with st.expander("🌐 Globo Orbital Buin"):
            renderizar_globo_orbital(st.session_state.capa_radar, color_main=C_PRI)

        with st.expander("🛰️ Radar y Capas"):
            capa_sel = st.selectbox(
                "Capa activa:",
                ["SATELITAL // BUIN", "METEOROLOGÍA // OPEN-METEO", "FINANZAS // MINDICADOR"],
                index=["SATELITAL // BUIN", "METEOROLOGÍA // OPEN-METEO", "FINANZAS // MINDICADOR"].index(
                    st.session_state.capa_radar
                ),
            )
            if capa_sel != st.session_state.capa_radar:
                st.session_state.capa_radar = capa_sel
                registrar_evento(f"Capa de radar: {capa_sel}")
                st.rerun()
            st.markdown(
                '<a class="tactical-link-btn" href="https://osirisai.live/" target="_blank">🌐 osirisai.live Radar</a>',
                unsafe_allow_html=True,
            )

        with st.expander("📰 Noticias y Búsqueda Web"):
            query_news = st.text_input("Tema o palabra clave:", value="Chile tecnología", key="input_news_sidebar")
            if st.button("🔍 Buscar Titulares", use_container_width=True):
                st.session_state.noticias_cache_lista = obtener_noticias_rss(query_news, limite=5)
                registrar_evento(f"Noticias consultadas: {query_news}")
            if not st.session_state.noticias_cache_lista:
                st.session_state.noticias_cache_lista = obtener_noticias_rss("Chile tecnología", limite=4)
            for n_item in st.session_state.noticias_cache_lista[:5]:
                st.markdown(f"- [{n_item['titulo']}]({n_item['link']})")

        with st.expander("⏰ Alertas y Recordatorios"):
            st.session_state.alerta_dolar_max = st.number_input(
                "Alerta Dólar mayor a (CLP):",
                min_value=0.0,
                value=float(st.session_state.alerta_dolar_max),
                step=5.0,
                format="%.2f",
            )
            st.session_state.alerta_uf_max = st.number_input(
                "Alerta UF mayor a (CLP):",
                min_value=0.0,
                value=float(st.session_state.alerta_uf_max),
                step=100.0,
                format="%.2f",
            )
            rec_hora_in = st.text_input(
                "Hora recordatorio (HH:MM):",
                value=st.session_state.recordatorio_hora,
                placeholder="Ej. 18:30",
            )
            rec_txt_in = st.text_input(
                "Mensaje recordatorio:",
                value=st.session_state.recordatorio_texto,
                placeholder="Ej. Revisar cierre de mercado",
            )
            ca_r1, ca_r2 = st.columns(2)
            if ca_r1.button("💾 Fijar Alerta", use_container_width=True):
                st.session_state.recordatorio_hora = rec_hora_in.strip()
                st.session_state.recordatorio_texto = rec_txt_in.strip()
                registrar_evento(f"Recordatorio fijado: {st.session_state.recordatorio_hora}")
                st.rerun()
            if ca_r2.button("🧹 Quitar", use_container_width=True):
                st.session_state.alerta_dolar_max = 0.0
                st.session_state.alerta_uf_max = 0.0
                st.session_state.recordatorio_hora = ""
                st.session_state.recordatorio_texto = ""
                st.rerun()

        with st.expander("📥 Descarga de Archivos"):
            formato_exp = st.selectbox(
                "Formato a generar:",
                [
                    "TXT (Reporte Táctico)",
                    "PDF (Documento Táctico)",
                    "JPG (Tarjeta Telemetría HD)",
                    "JPG (Convertir Imagen Subida)",
                    "JSON (Respaldo Completo)",
                ],
            )
            stamp_file = obtener_hora_chile().strftime("%Y%m%d_%H%M%S")
            if formato_exp == "TXT (Reporte Táctico)":
                data_txt = construir_reporte_texto(indicadores_base, clima_buin).encode("utf-8")
                st.download_button(
                    "⬇️ Descargar TXT",
                    data=data_txt,
                    file_name=f"jarvis_buin_{stamp_file}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )
            elif formato_exp == "PDF (Documento Táctico)":
                data_pdf = generar_pdf_simple(construir_reporte_texto(indicadores_base, clima_buin))
                st.download_button(
                    "⬇️ Descargar PDF",
                    data=data_pdf,
                    file_name=f"jarvis_buin_{stamp_file}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                )
            elif formato_exp == "JPG (Tarjeta Telemetría HD)":
                data_jpg = generar_tarjeta_jpg(indicadores_base, clima_buin, color_hex=C_PRI)
                if data_jpg:
                    st.download_button(
                        "⬇️ Descargar JPG",
                        data=data_jpg,
                        file_name=f"jarvis_telemetria_{stamp_file}.jpg",
                        mime="image/jpeg",
                        use_container_width=True,
                    )
                else:
                    st.caption("Instala Pillow para exportar JPG.")
            elif formato_exp == "JPG (Convertir Imagen Subida)":
                img_up = st.file_uploader("Sube PNG/WEBP/JPG:", type=["png", "jpg", "jpeg", "webp"], key="up_jpg_conv")
                if img_up is not None:
                    jpg_conv = convertir_imagen_a_jpg(img_up)
                    if jpg_conv:
                        st.download_button(
                            "⬇️ Descargar como JPG",
                            data=jpg_conv,
                            file_name=f"jarvis_img_{stamp_file}.jpg",
                            mime="image/jpeg",
                            use_container_width=True,
                        )
            else:
                payload_json = json.dumps(
                    {
                        "nodo": "Buin, Chile",
                        "nucleo": st.session_state.nucleo_activo,
                        "idioma": st.session_state.idioma_sistema,
                        "tema": st.session_state.tema_visual,
                        "indicadores": indicadores_base,
                        "clima": clima_buin,
                        "misiones": obtener_misiones(),
                        "notas": st.session_state.notas_rapidas,
                        "memoria": jarvis_mem.get_recent_facts(50),
                    },
                    ensure_ascii=False,
                    indent=2,
                ).encode("utf-8")
                st.download_button(
                    "⬇️ Descargar JSON",
                    data=payload_json,
                    file_name=f"jarvis_backup_{stamp_file}.json",
                    mime="application/json",
                    use_container_width=True,
                )

        with st.expander("📡 Enlaces Financieros"):
            st.markdown(
                '<a class="tactical-link-btn" href="https://osirisai.live/" target="_blank">🌐 osirisai.live</a>'
                '<a class="tactical-link-btn" href="https://finviz.com/" target="_blank">📈 Finviz Screener</a>'
                '<a class="tactical-link-btn" href="https://www.nasdaq.com/" target="_blank">📊 Nasdaq Markets</a>'
                '<a class="tactical-link-btn" href="https://mindicador.cl/" target="_blank">🇨🇱 Mindicador CL</a>',
                unsafe_allow_html=True,
            )

        with st.expander("💱 Conversor CLP / Divisas"):
            monto_conv = st.number_input("Monto", min_value=0.0, value=100.0, step=10.0, format="%.2f")
            par_conv = st.selectbox(
                "Conversión:",
                ["USD → CLP", "EUR → CLP", "UF → CLP", "CLP → USD", "CLP → UF"],
            )
            if par_conv == "USD → CLP":
                res_div = fmt_clp(monto_conv * indicadores_base["dolar"])
            elif par_conv == "EUR → CLP":
                res_div = fmt_clp(monto_conv * indicadores_base["euro"])
            elif par_conv == "UF → CLP":
                res_div = fmt_clp(monto_conv * indicadores_base["uf"])
            elif par_conv == "CLP → USD":
                usd_val = monto_conv / indicadores_base["dolar"] if indicadores_base["dolar"] else 0.0
                res_div = f"US$ {usd_val:,.2f}"
            else:
                uf_val = monto_conv / indicadores_base["uf"] if indicadores_base["uf"] else 0.0
                res_div = f"{uf_val:,.4f} UF"
            st.markdown(f"**Equivalente:** `{res_div}`")

        with st.expander("🌙 Cámara Nocturna"):
            modo_cam = st.selectbox(
                "Modo visor:",
                ["VISIÓN NOCTURNA", "INFRARROJO TÁCTICO"],
                index=["VISIÓN NOCTURNA", "INFRARROJO TÁCTICO"].index(st.session_state.modo_camara),
            )
            if modo_cam != st.session_state.modo_camara:
                st.session_state.modo_camara = modo_cam
                st.rerun()
            renderizar_camara_nocturna(st.session_state.modo_camara, color_tema=C_PRI)

        with st.expander("📝 Notas Rápidas"):
            nota_txt = st.text_input("Nueva nota:", placeholder="Escribe un apunte...")
            cn1, cn2 = st.columns(2)
            if cn1.button("💾 Guardar Nota", use_container_width=True):
                if nota_txt.strip():
                    st.session_state.notas_rapidas.append(nota_txt.strip())
                    registrar_evento(f"Nota guardada: {nota_txt.strip()}")
                    st.rerun()
            if cn2.button("🧹 Borrar Notas", use_container_width=True):
                st.session_state.notas_rapidas = []
                registrar_evento("Notas rápidas limpiadas")
                st.rerun()
            if st.session_state.notas_rapidas:
                for idx, n_item in enumerate(st.session_state.notas_rapidas[-6:], 1):
                    st.markdown(f"- **{idx}.** {n_item}")
            else:
                st.caption("Sin notas rápidas.")

        with st.expander("🧮 Calculadora Táctil"):
            ca1, ca2 = st.columns(2)
            num_a = ca1.number_input("Valor A", value=0.0, step=1.0, format="%.2f")
            num_b = ca2.number_input("Valor B", value=0.0, step=1.0, format="%.2f")
            op_calc = st.selectbox("Operación", ["+", "-", "×", "÷", "^"])
            if st.button("⚡ Calcular", use_container_width=True):
                res_calc = None
                if op_calc == "+":
                    res_calc = num_a + num_b
                elif op_calc == "-":
                    res_calc = num_a - num_b
                elif op_calc == "×":
                    res_calc = num_a * num_b
                elif op_calc == "÷":
                    res_calc = "Error: div/0" if num_b == 0 else num_a / num_b
                elif op_calc == "^":
                    res_calc = num_a ** num_b
                registrar_evento(f"Calc táctil: {num_a} {op_calc} {num_b} = {res_calc}")
                st.markdown(f"**Resultado:** `{res_calc}`")

        with st.expander("📊 Telemetría del Sistema"):
            estado_groq = "ONLINE" if client_groq is not None else "RESPALDO LOCAL"
            st.markdown(f"- **Nodo:** Buin ({BUIN_LAT}, {BUIN_LON})")
            st.markdown(f"- **Núcleo:** {st.session_state.nucleo_activo}")
            st.markdown(f"- **Idioma:** {st.session_state.idioma_sistema}")
            st.markdown(f"- **Tema:** {st.session_state.tema_visual}")
            st.markdown(f"- **Motor IA:** {estado_groq}")
            st.markdown(f"- **Misiones:** {len(obtener_misiones())}")
            st.markdown(f"- **Recuerdos SQLite:** {len(jarvis_mem.get_recent_facts(50))}")

        with st.expander("🎯 Misiones Activas"):
            mision_txt = st.text_input("Nueva misión:", placeholder="Ej. Revisar indicadores...")
            c1, c2 = st.columns(2)
            if c1.button("➕ Añadir", use_container_width=True):
                if mision_txt.strip():
                    agregar_mision(mision_txt.strip())
                    st.rerun()
            if c2.button("🗑️ Borrar", use_container_width=True):
                limpiar_misiones()
                st.rerun()

            misiones_actuales = obtener_misiones()
            if misiones_actuales:
                for mid, tarea, estado in misiones_actuales:
                    st.markdown(f"- **#{mid}** {tarea} *({estado})*")
            else:
                st.caption("Sin misiones activas.")

        with st.expander("🧠 Memoria del Núcleo"):
            recuerdos = jarvis_mem.get_recent_facts(5)
            if recuerdos:
                for r_item in recuerdos:
                    st.markdown(f"- {r_item}")
            else:
                st.caption("Sin recuerdos guardados aún.")
            if st.button("🧹 Limpiar Memoria", use_container_width=True):
                jarvis_mem.clear_facts()
                registrar_evento("Memoria SQLite limpiada")
                st.rerun()

        with st.expander("📜 Bitácora de Sesión"):
            eventos = st.session_state.get("bitacora_sesion", [])
            if eventos:
                for ev in reversed(eventos[-8:]):
                    st.caption(ev)
            else:
                st.caption("Sin eventos registrados.")
            if st.button("🧹 Limpiar Bitácora", use_container_width=True):
                st.session_state.bitacora_sesion = []
                st.rerun()

    indicadores = indicadores_base

    renderizar_banner_vivo(
        st.session_state.nucleo_activo,
        st.session_state.capa_radar,
        color_main=C_PRI,
        grad_start=C_GRAD,
        bg_dark=C_BG,
    )

    c_ind1, c_ind2, c_ind3, c_ind4 = st.columns(4)
    with c_ind1:
        st.markdown(
            f'<div class="econ-card"><span class="econ-label">DÓLAR</span><span class="econ-val">{fmt_clp(indicadores["dolar"])}</span></div>',
            unsafe_allow_html=True,
        )
    with c_ind2:
        st.markdown(
            f'<div class="econ-card"><span class="econ-label">EURO</span><span class="econ-val">{fmt_clp(indicadores["euro"])}</span></div>',
            unsafe_allow_html=True,
        )
    with c_ind3:
        st.markdown(
            f'<div class="econ-card"><span class="econ-label">UF</span><span class="econ-val">{fmt_clp(indicadores["uf"])}</span></div>',
            unsafe_allow_html=True,
        )
    with c_ind4:
        temp_label = f"{clima_buin['temp_c']}°C" if clima_buin.get("temp_c") is not None else "N/D"
        st.markdown(
            f'<div class="econ-card"><span class="econ-label">BUIN ({clima_buin["condicion"]})</span><span class="econ-val">{temp_label}</span></div>',
            unsafe_allow_html=True,
        )

    alertas_activas = []
    if st.session_state.alerta_dolar_max > 0 and indicadores["dolar"] >= st.session_state.alerta_dolar_max:
        alertas_activas.append(
            f"ALERTA DÓLAR: {fmt_clp(indicadores['dolar'])} alcanzó el umbral de {fmt_clp(st.session_state.alerta_dolar_max)}"
        )
    if st.session_state.alerta_uf_max > 0 and indicadores["uf"] >= st.session_state.alerta_uf_max:
        alertas_activas.append(
            f"ALERTA UF: {fmt_clp(indicadores['uf'])} alcanzó el umbral de {fmt_clp(st.session_state.alerta_uf_max)}"
        )
    hora_actual_hm = obtener_hora_chile().strftime("%H:%M")
    if st.session_state.recordatorio_hora and st.session_state.recordatorio_hora == hora_actual_hm:
        msg_rec = st.session_state.recordatorio_texto or "Recordatorio programado en Nodo Buin"
        alertas_activas.append(f"RECORDATORIO ({hora_actual_hm}): {msg_rec}")

    for al_txt in alertas_activas:
        st.warning(f"⚠️ {al_txt}")

    renderizar_microfono_voz(color_main=C_PRI, btn_text=C_BTXT)

    for msg in st.session_state.mensajes:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    prompt_usuario = st.chat_input("Escribe tu orden o conversa con el núcleo activo...")
    if prompt_usuario:
        st.session_state.mensajes.append({"role": "user", "content": prompt_usuario})
        respuesta = generar_respuesta_coherente(
            st.session_state.nucleo_activo,
            prompt_usuario,
            st.session_state.idioma_sistema,
        )
        st.session_state.mensajes.append({"role": "assistant", "content": respuesta})
        programar_voz(respuesta)
        st.rerun()

    reproducir_voz_pendiente()
