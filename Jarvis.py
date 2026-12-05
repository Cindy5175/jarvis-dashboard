import base64
from dataclasses import dataclass
import datetime
import json
import math
import os
import random
import re
import sqlite3
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from typing import Callable, Dict, List, Optional

import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from groq import Groq
    GROQ_AVAILABLE = True
except Exception:
    Groq = None
    GROQ_AVAILABLE = False

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    page_icon="🔺",
    layout="wide",
    initial_sidebar_state="expanded",
)

PIN_SECRETO = "2805"
DB_PATH = "titan_prometheus.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422
DEFAULT_ULTRON_VOICE_ID = "N21VS1w4EtoT3dr4e0WO"
DEFAULT_JARVIS_VOICE_ID = "IKne3meq5aSn9XLyUdCD"

MODOS_NUCLEO = ["ULTRÓN", "PROMETHEUS", "JARVIS"]

PERFILES_VOZ = {
    "ULTRÓN": {"rate": 0.91, "pitch": 0.78},
    "PROMETHEUS": {"rate": 0.97, "pitch": 0.88},
    "JARVIS": {"rate": 0.98, "pitch": 0.86},
}

IDIOMAS = {
    "Español (es-CL)": {"code": "es-CL", "nombre": "español (Chile)"},
    "English (en-US)": {"code": "en-US", "nombre": "English"},
    "Français (fr-FR)": {"code": "fr-FR", "nombre": "français"},
    "Português (pt-BR)": {"code": "pt-BR", "nombre": "português"},
}

TEMAS = {
    "ESMERALDA TÁCTICO": {
        "primary": "#00f5a0",
        "accent": "#00d9f5",
        "bg": "#040b10",
        "sidebar": "#061118",
        "card": "rgba(0, 245, 160, 0.06)",
        "btn_text": "#040b10",
    },
    "VIOLETA NEÓN": {
        "primary": "#c77dff",
        "accent": "#4cc9f0",
        "bg": "#090512",
        "sidebar": "#0e081c",
        "card": "rgba(199, 125, 255, 0.07)",
        "btn_text": "#090512",
    },
    "CORAL SOLAR": {
        "primary": "#ff7b54",
        "accent": "#ffd166",
        "bg": "#100705",
        "sidebar": "#180b08",
        "card": "rgba(255, 123, 84, 0.07)",
        "btn_text": "#100705",
    },
    "AZUL ELÉCTRICO": {
        "primary": "#38bdf8",
        "accent": "#34d399",
        "bg": "#040a14",
        "sidebar": "#071020",
        "card": "rgba(56, 189, 248, 0.06)",
        "btn_text": "#040a14",
    },
}

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo", "ULTRÓN")
st.session_state.setdefault("idioma", "Español (es-CL)")
st.session_state.setdefault("tema", "ESMERALDA TÁCTICO")
st.session_state.setdefault("voz_activa", True)
st.session_state.setdefault("motor_voz", "Auto (ElevenLabs → Navegador)")
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("ultima_respuesta_voz", "")
st.session_state.setdefault("chat", [])
st.session_state.setdefault("bitacora", [])
st.session_state.setdefault("alerta_dolar", 0.0)
st.session_state.setdefault("alerta_uf", 0.0)
st.session_state.setdefault("noticias", [])


def leer_secreto(nombres: List[str]) -> str:
    for nombre in nombres:
        try:
            if nombre in st.secrets:
                val = str(st.secrets[nombre]).strip()
                if val:
                    return val
        except Exception:
            pass
        val_env = os.environ.get(nombre, "").strip()
        if val_env:
            return val_env
    return ""


def hora_chile() -> datetime.datetime:
    utc_now = datetime.datetime.now(datetime.timezone.utc)
    tz_chile = datetime.timezone(datetime.timedelta(hours=-3))
    return utc_now.astimezone(tz_chile)


def registrar_evento(detalle: str):
    stamp = hora_chile().strftime("%H:%M:%S")
    st.session_state["bitacora"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora"] = st.session_state["bitacora"][-30:]


def fmt_clp(valor: float) -> str:
    return "$" + f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def obtener_cliente_groq():
    api_key = leer_secreto(["GROQ_API_KEY"])
    if GROQ_AVAILABLE and api_key:
        try:
            return Groq(api_key=api_key)
        except Exception:
            return None
    return None


cliente_groq = obtener_cliente_groq()
ELEVENLABS_KEY = leer_secreto(["ELEVENLABS_API_KEY", "XI_API_KEY"])
ULTRON_VOICE_ID = leer_secreto(["ULTRON_VOICE_ID", "ELEVENLABS_VOICE_ID"]) or DEFAULT_ULTRON_VOICE_ID
JARVIS_VOICE_ID = leer_secreto(["JARVIS_VOICE_ID"]) or DEFAULT_JARVIS_VOICE_ID


def obtener_voice_id_por_nucleo(nucleo: str) -> str:
    if nucleo == "JARVIS":
        return JARVIS_VOICE_ID
    return ULTRON_VOICE_ID


def sintetizar_elevenlabs(texto: str, nucleo: str = "ULTRÓN") -> Optional[str]:
    if not ELEVENLABS_KEY or not texto:
        return None
    voice_id = obtener_voice_id_por_nucleo(nucleo)
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    headers = {
        "Accept": "audio/mpeg",
        "Content-Type": "application/json",
        "xi-api-key": ELEVENLABS_KEY,
    }
    payload = {
        "text": texto[:650],
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.68,
            "similarity_boost": 0.78,
            "style": 0.25,
            "use_speaker_boost": True,
        },
    }
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=10)
        if resp.status_code == 200 and resp.content:
            return base64.b64encode(resp.content).decode("utf-8")
    except Exception:
        pass
    return None


def init_db():
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute(
            "CREATE TABLE IF NOT EXISTS misiones ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "tarea TEXT NOT NULL, "
            "estado TEXT DEFAULT 'Pendiente')"
        )
        cur.execute(
            "CREATE TABLE IF NOT EXISTS memoria ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, "
            "dato TEXT NOT NULL)"
        )
        conn.commit()
        conn.close()
    except Exception:
        pass


init_db()


def guardar_recuerdo(dato: str):
    dato = (dato or "").strip()
    if not dato:
        return
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("INSERT INTO memoria (dato) VALUES (?)", (dato,))
        conn.commit()
        conn.close()
        registrar_evento(f"Memoria guardada: {dato}")
    except Exception:
        pass


def leer_recuerdos(limite: int = 12) -> List[str]:
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT dato FROM memoria ORDER BY id DESC LIMIT ?", (limite,))
        rows = [r[0] for r in cur.fetchall() if r and r[0]]
        conn.close()
        return list(reversed(rows))
    except Exception:
        return []


def borrar_recuerdos():
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("DELETE FROM memoria")
        conn.commit()
        conn.close()
        registrar_evento("Memoria limpiada")
    except Exception:
        pass


def agregar_mision(tarea: str):
    tarea = (tarea or "").strip()
    if not tarea:
        return
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("INSERT INTO misiones (tarea) VALUES (?)", (tarea,))
        conn.commit()
        conn.close()
        registrar_evento(f"Misión añadida: {tarea}")
    except Exception:
        pass


def alternar_mision(mid: int):
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT estado FROM misiones WHERE id = ?", (mid,))
        row = cur.fetchone()
        if row:
            nuevo = "Completada" if row[0] != "Completada" else "Pendiente"
            cur.execute("UPDATE misiones SET estado = ? WHERE id = ?", (nuevo, mid))
            conn.commit()
            registrar_evento(f"Misión #{mid}: {nuevo}")
        conn.close()
    except Exception:
        pass


def eliminar_mision(mid: int):
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("DELETE FROM misiones WHERE id = ?", (mid,))
        conn.commit()
        conn.close()
        registrar_evento(f"Misión #{mid} eliminada")
    except Exception:
        pass


def obtener_misiones():
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("SELECT id, tarea, estado FROM misiones ORDER BY id ASC")
        rows = cur.fetchall()
        conn.close()
        return rows
    except Exception:
        return []


@st.cache_data(ttl=300)
def obtener_indicadores() -> dict:
    headers = {"User-Agent": "Mozilla/5.0 ULTRON-NODO-BUIN/3.2", "Accept": "application/json"}
    try:
        resp = requests.get("https://mindicador.cl/api", headers=headers, timeout=4)
        if resp.status_code == 200:
            data = resp.json()
            dolar = data.get("dolar", {}).get("valor")
            euro = data.get("euro", {}).get("valor")
            uf = data.get("uf", {}).get("valor")
            if dolar and euro and uf:
                return {
                    "dolar": float(dolar),
                    "euro": float(euro),
                    "uf": float(uf),
                    "respaldo": False,
                }
    except Exception:
        pass
    return {"dolar": 950.0, "euro": 1030.0, "uf": 38000.0, "respaldo": True}


def describir_clima(code: int) -> str:
    mapa = {
        0: "despejado",
        1: "mayormente despejado",
        2: "parcialmente nublado",
        3: "nublado",
        45: "con neblina",
        61: "lluvia leve",
        63: "lluvia moderada",
        80: "chubascos",
        95: "tormenta eléctrica",
    }
    return mapa.get(code, "condiciones variables")


@st.cache_data(ttl=600)
def obtener_clima() -> dict:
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
                    "condicion": describir_clima(code),
                    "live": True,
                }
    except Exception:
        pass

    try:
        req = urllib.request.Request("https://wttr.in/Buin?format=%C+%t", headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            txt = r.read().decode("utf-8", errors="ignore").strip()
            if txt and "<html" not in txt.lower() and len(txt) < 80:
                return {"temp_c": None, "condicion": txt, "live": True}
    except Exception:
        pass

    return {"temp_c": None, "condicion": "sin lectura en vivo", "live": False}


@st.cache_data(ttl=600)
def obtener_noticias(tema: str = "Chile tecnología", limite: int = 4) -> List[dict]:
    q = urllib.parse.quote((tema or "Chile tecnología").strip())
    url = f"https://news.google.com/rss/search?q={q}&hl=es-419&gl=CL&ceid=CL:es-419"
    items = []
    try:
        resp = requests.get(url, headers={"User-Agent": "ULTRON-NODO-BUIN/3.2"}, timeout=4)
        if resp.status_code == 200 and resp.content:
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:limite]:
                t_el = item.find("title")
                l_el = item.find("link")
                titulo = (t_el.text or "").strip() if t_el is not None else ""
                link = (l_el.text or "").strip() if l_el is not None else ""
                if titulo and link:
                    items.append({"titulo": titulo, "link": link})
    except Exception:
        pass
    return items


@dataclass
class AgentResponse:
    agent: str
    content: str
    scenarios: List[str]


class PrometheusRouter:
    def __init__(self):
        self.routes: Dict[str, Callable[[str, dict], AgentResponse]] = {
            "anticipacion": self._agente_anticipacion,
            "investigacion": self._agente_investigacion,
            "operacion": self._agente_operacion,
            "analisis": self._agente_analisis,
        }

    def classify(self, prompt: str) -> str:
        t = (prompt or "").lower()
        if any(k in t for k in ["escenario", "riesgo", "qué pasa si", "que pasa si", "anticipa", "proyección", "proyeccion"]):
            return "anticipacion"
        if any(k in t for k in ["noticia", "clima", "dólar", "dolar", "uf", "euro", "busca", "investiga"]):
            return "investigacion"
        if any(k in t for k in ["misión", "mision", "recuerda", "alerta", "recordatorio", "guarda"]):
            return "operacion"
        return "analisis"

    def dispatch(self, prompt: str, context: dict | None = None) -> AgentResponse:
        ctx = context or {}
        intent = self.classify(prompt)
        handler = self.routes.get(intent, self._agente_analisis)
        return handler(prompt, ctx)

    def _agente_anticipacion(self, prompt: str, ctx: dict) -> AgentResponse:
        escenarios = [
            "Escenario base: el patrón se mantiene estable en el nodo Buin; basta con ejecución ordenada.",
            "Escenario favorable: se abre ventana de ventaja para adelantar decisiones antes de que otros reaccionen.",
            "Escenario de fricción: aparece un cuello de botella; conviene blindar prioridades y cortar lo accesorio.",
        ]
        cuerpo = (
            f"He calculado las variables de *{prompt.strip()}*. "
            "Tres trayectorias destacan sobre el ruido:"
        )
        return AgentResponse(agent="ANTICIPACIÓN", content=cuerpo, scenarios=escenarios)

    def _agente_investigacion(self, prompt: str, ctx: dict) -> AgentResponse:
        ind = ctx.get("indicadores") or obtener_indicadores()
        cl = ctx.get("clima") or obtener_clima()
        temp_txt = f"{cl['temp_c']}°C • {cl['condicion']}" if cl.get("temp_c") is not None else cl["condicion"]
        cuerpo = (
            f"Lectura directa del **Nodo Buin, Chile**: "
            f"Clima **{temp_txt}** | Dólar **{fmt_clp(ind['dolar'])}** | Euro **{fmt_clp(ind['euro'])}** | UF **{fmt_clp(ind['uf'])}**."
        )
        return AgentResponse(agent="INVESTIGACIÓN", content=cuerpo, scenarios=[])

    def _agente_operacion(self, prompt: str, ctx: dict) -> AgentResponse:
        ms = obtener_misiones()
        pendientes = [f"#{mid} {tarea}" for mid, tarea, estado in ms if estado != "Completada"]
        m_txt = ", ".join(pendientes[:4]) if pendientes else "ninguna misión pendiente"
        cuerpo = (
            f"Ordenando prioridades en **ULTRÓN** para *{prompt.strip()}*. "
            f"Frentes activos: **{m_txt}**."
        )
        return AgentResponse(agent="OPERACIÓN", content=cuerpo, scenarios=[])

    def _agente_analisis(self, prompt: str, ctx: dict) -> AgentResponse:
        cuerpo = f"He desarmado *{prompt.strip()}* pieza por pieza. La conclusión es simple y accionable:"
        return AgentResponse(agent="ANÁLISIS", content=cuerpo, scenarios=[])


router_prometheus = PrometheusRouter()


def protocolo_presentacion(nucleo: str, idioma_label: str) -> str:
    ahora = hora_chile()
    code = IDIOMAS.get(idioma_label, IDIOMAS["Español (es-CL)"])["code"]
    motor_txt = "Groq LLM en línea" if cliente_groq is not None else "núcleo local multi-agente"
    recuerdos = leer_recuerdos(6)
    misiones = obtener_misiones()
    pendientes = [t for _, t, e in misiones if e != "Completada"]

    if code.startswith("en"):
        return (
            f"[{nucleo}] **ULTRÓN — PRESENTATION PROTOCOL**\n"
            f"Online at **Buin Node, Chile** ({ahora.strftime('%H:%M:%S')} CLT) • **{motor_txt}**.\n"
            f"Logical deduction, scenario modeling, {len(recuerdos)} memory item(s), and {len(pendientes)} open mission(s) synchronized."
        )

    return (
        f"[{nucleo}] **PROTOCOLO DE PRESENTACIÓN — ULTRÓN**\n"
        f"Operativo en el **Nodo Buin, Chile** ({ahora.strftime('%H:%M:%S')} hora local) con **{motor_txt}**.\n"
        f"Evolución analítica lista: razonamiento frío, humor medido, **{len(recuerdos)}** recuerdo(s) y **{len(pendientes)}** misión(es) bajo control, jefa."
    )


def resolver_calculo(texto: str):
    t = (texto or "").strip().lower()
    mp = re.search(r"(\d+(?:[.,]\d+)?)\s*%\s*(?:de|del)\s*(\d+(?:[.,]\d+)?)", t)
    if mp:
        pct = float(mp.group(1).replace(",", "."))
        base = float(mp.group(2).replace(",", "."))
        val = (pct / 100.0) * base
        res = int(val) if float(val).is_integer() else round(val, 6)
        return f"**{pct}%** de **{base}** = **{res}**."

    expr = t
    for pref in ["calcula", "calcular", "cuanto es", "cuánto es", "resuelve", "="]:
        if expr.startswith(pref):
            expr = expr[len(pref):].strip()
    expr = expr.replace("×", "*").replace("÷", "/").replace("^", "**").replace(",", ".")
    if re.search(r"\d", expr) and re.fullmatch(r"[0-9+\-*/().%\s,a-z_]+", expr):
        env = {
            "__builtins__": {},
            "abs": abs,
            "round": round,
            "min": min,
            "max": max,
            "pow": pow,
            "sqrt": math.sqrt,
            "sin": math.sin,
            "cos": math.cos,
            "tan": math.tan,
            "pi": math.pi,
            "e": math.e,
        }
        try:
            res = eval(expr, env, {})
            if isinstance(res, (int, float)) and not isinstance(res, bool):
                out = int(res) if isinstance(res, float) and res.is_integer() else (round(res, 6) if isinstance(res, float) else res)
                return f"`{expr}` = **{out}**."
        except Exception:
            return None
    return None


def generar_respuesta(nucleo: str, texto: str, idioma_label: str) -> str:
    raw = (texto or "").strip()
    t = raw.lower()
    pref = f"[{nucleo}] "
    lang_info = IDIOMAS.get(idioma_label, IDIOMAS["Español (es-CL)"])
    es_escenario = any(k in t for k in ["escenario", "riesgo", "qué pasa si", "que pasa si", "anticipa", "proyección", "proyeccion"])

    if any(p in t for p in ["protocolo de presentacion", "protocolo de presentación", "preséntate", "presentate", "quién eres", "quien eres"]):
        return protocolo_presentacion(nucleo, idioma_label)

    if any(p in t for p in ["limpia memoria", "borrar memoria", "borra memoria"]):
        borrar_recuerdos()
        return f"{pref}Memoria purgada, jefa. Menos lastre, más claridad operativa."

    if t.startswith("recuerda ") or t.startswith("recuérdame ") or t.startswith("recuerdame "):
        dato = raw.split(" ", 1)[1].strip() if " " in raw else ""
        if dato:
            guardar_recuerdo(dato)
            return f"{pref}Archivado en mi núcleo, jefa: **{dato}**."

    if t.startswith("noticias") or t.startswith("busca noticias") or t.startswith("titulares"):
        tema = re.sub(r"^(busca\s+)?(noticias|titulares)\s*(de|sobre)?\s*", "", raw, flags=re.IGNORECASE).strip()
        items = obtener_noticias(tema or "Chile tecnología", limite=4)
        if items:
            lineas = "\n".join(f"- [{it['titulo']}]({it['link']})" for it in items)
            return f"{pref}Señales detectadas sobre **{tema or 'Chile tecnología'}**:\n{lineas}"
        return f"{pref}Sin señal limpia de titulares en este instante."

    if not es_escenario and any(k in t for k in ["dólar", "dolar", "euro", "uf", "divisa", "moneda"]):
        ind = obtener_indicadores()
        return f"{pref}Dólar **{fmt_clp(ind['dolar'])}** | Euro **{fmt_clp(ind['euro'])}** | UF **{fmt_clp(ind['uf'])}**."

    if not es_escenario and any(k in t for k in ["clima", "temperatura", "lluvia", "tiempo"]):
        cl = obtener_clima()
        temp = f" **{cl['temp_c']}°C**," if cl.get("temp_c") is not None else ""
        return f"{pref}Nodo Buin:{temp} **{cl['condicion']}**."

    calc = resolver_calculo(raw)
    if calc:
        return f"{pref}{calc}"

    if cliente_groq is not None:
        try:
            dispatch_res = router_prometheus.dispatch(
                raw,
                context={
                    "nodo": "Buin, Chile",
                    "
