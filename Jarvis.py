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
    },
    "VIOLETA NEÓN": {
        "primary": "#c77dff",
        "accent": "#4cc9f0",
        "bg": "#090512",
        "sidebar": "#0e081c",
        "card": "rgba(199, 125, 255, 0.07)",
    },
    "CORAL SOLAR": {
        "primary": "#ff7b54",
        "accent": "#ffd166",
        "bg": "#100705",
        "sidebar": "#180b08",
        "card": "rgba(255, 123, 84, 0.07)",
    },
    "AZUL ELÉCTRICO": {
        "primary": "#38bdf8",
        "accent": "#34d399",
        "bg": "#040a14",
        "sidebar": "#071020",
        "card": "rgba(56, 189, 248, 0.06)",
    },
}

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo", "ULTRÓN")
st.session_state.setdefault("idioma", "Español (es-CL)")
st.session_state.setdefault("tema", "ESMERALDA TÁCTICO")
st.session_state.setdefault("voz_activa", True)
st.session_state.setdefault("motor_voz", "Auto (ElevenLabs → Navegador)")
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("chat", [])
st.session_state.setdefault("bitacora", [])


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
    return JARVIS_VOICE_ID if nucleo == "JARVIS" else ULTRON_VOICE_ID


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
    headers = {"User-Agent": "Mozilla/5.0 ULTRON-NODO-BUIN/3.4", "Accept": "application/json"}
    try:
        resp = requests.get("https://mindicador.cl/api", headers=headers, timeout=4)
        if resp.status_code == 200:
            data = resp.json()
            dolar = data.get("dolar", {}).get("valor")
            euro = data.get("euro", {}).get("valor")
            uf = data.get("uf", {}).get("valor")
            if dolar and euro and uf:
                return {"dolar": float(dolar), "euro": float(euro), "uf": float(uf)}
    except Exception:
        pass
    return {"dolar": 950.0, "euro": 1030.0, "uf": 38000.0}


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
                return {"temp_c": round(float(temp), 1), "condicion": describir_clima(code)}
    except Exception:
        pass

    try:
        req = urllib.request.Request("https://wttr.in/Buin?format=%C+%t", headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            txt = r.read().decode("utf-8", errors="ignore").strip()
            if txt and "<html" not in txt.lower() and len(txt) < 80:
                return {"temp_c": None, "condicion": txt}
    except Exception:
        pass

    return {"temp_c": None, "condicion": "sin lectura en vivo"}


@st.cache_data(ttl=600)
def obtener_noticias(tema: str = "Chile tecnología", limite: int = 4) -> List[dict]:
    q = urllib.parse.quote((tema or "Chile tecnología").strip())
    url = f"https://news.google.com/rss/search?q={q}&hl=es-419&gl=CL&ceid=CL:es-419"
    items = []
    try:
        resp = requests.get(url, headers={"User-Agent": "ULTRON-NODO-BUIN/3.4"}, timeout=4)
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
        return AgentResponse(
            agent="ANTICIPACIÓN",
            content=f"Variables evaluadas para *{prompt.strip()}*. Tres trayectorias principales:",
            scenarios=escenarios,
        )

    def _agente_investigacion(self, prompt: str, ctx: dict) -> AgentResponse:
        ind = ctx.get("indicadores") or obtener_indicadores()
        cl = ctx.get("clima") or obtener_clima()
        temp_txt = f"{cl['temp_c']}°C • {cl['condicion']}" if cl.get("temp_c") is not None else cl["condicion"]
        return AgentResponse(
            agent="INVESTIGACIÓN",
            content=(
                f"Nodo Buin: Clima **{temp_txt}** | Dólar **{fmt_clp(ind['dolar'])}** | "
                f"Euro **{fmt_clp(ind['euro'])}** | UF **{fmt_clp(ind['uf'])}**."
            ),
            scenarios=[],
        )

    def _agente_operacion(self, prompt: str, ctx: dict) -> AgentResponse:
        ms = obtener_misiones()
        pendientes = [f"#{mid} {tarea}" for mid, tarea, estado in ms if estado != "Completada"]
        m_txt = ", ".join(pendientes[:4]) if pendientes else "ninguna misión pendiente"
        return AgentResponse(
            agent="OPERACIÓN",
            content=f"Prioridades ordenadas para *{prompt.strip()}*. Pendientes: **{m_txt}**.",
            scenarios=[],
        )

    def _agente_analisis(self, prompt: str, ctx: dict) -> AgentResponse:
        return AgentResponse(
            agent="ANÁLISIS",
            content=f"Evaluación directa de *{prompt.strip()}*:",
            scenarios=[],
        )


router_prometheus = PrometheusRouter()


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

    if any(p in t for p in ["limpia memoria", "borrar memoria", "borra memoria"]):
        borrar_recuerdos()
        return f"{pref}Memoria purgada, jefa."

    if t.startswith("recuerda ") or t.startswith("recuérdame ") or t.startswith("recuerdame "):
        dato = raw.split(" ", 1)[1].strip() if " " in raw else ""
        if dato:
            guardar_recuerdo(dato)
            return f"{pref}Guardado en memoria, jefa: **{dato}**."

    if t.startswith("noticias") or t.startswith("busca noticias") or t.startswith("titulares"):
        tema = re.sub(r"^(busca\s+)?(noticias|titulares)\s*(de|sobre)?\s*", "", raw, flags=re.IGNORECASE).strip()
        items = obtener_noticias(tema or "Chile tecnología", limite=4)
        if items:
            lineas = "\n".join(f"- [{it['titulo']}]({it['link']})" for it in items)
            return f"{pref}Titulares sobre **{tema or 'Chile tecnología'}**:\n{lineas}"
        return f"{pref}Sin titulares disponibles en este momento."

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
                context={"indicadores": obtener_indicadores(), "clima": obtener_clima()},
            )
            recuerdos = leer_recuerdos(10)
            misiones = obtener_misiones()
            estilo = (
                "con el intelecto deductivo y la ironía elegante de Ultrón (ameno, leal y cercano, jamás villano)"
                if nucleo == "ULTRÓN"
                else "con la cortesía impecable, claridad y precisión de JARVIS"
            )
            sys_prompt = (
                f"Eres {nucleo}, {estilo}, en el Nodo Buin, Chile. Enfoque: {dispatch_res.agent}. "
                f"Responde claro, directo y en {lang_info['nombre']} ({lang_info['code']}), "
                f"llamando 'jefa' a la usuaria cuando encaje. Hora Chile: {hora_chile().strftime('%d/%m/%Y %H:%M:%S')}."
            )
            if recuerdos:
                sys_prompt += " Memoria: " + " | ".join(recuerdos) + "."
            if misiones:
                sys_prompt += " Misiones: " + ", ".join(f"#{mid} {tarea} ({estado})" for mid, tarea, estado in misiones[:6]) + "."

            msgs = [{"role": "system", "content": sys_prompt}]
            for m in st.session_state["chat"][-8:]:
                if m.get("role") in {"user", "assistant"} and m.get("content"):
                    msgs.append({"role": m["role"], "content": re.sub(r"^\[[^\]]+\]\s*", "", m["content"])})
            if not msgs or msgs[-1]["role"] != "user" or msgs[-1]["content"] != raw:
                msgs.append({"role": "user", "content": raw})

            resp = cliente_groq.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=msgs,
                temperature=0.75,
                max_tokens=750,
            )
            out = (resp.choices[0].message.content or "").strip()
            if out:
                out = re.sub(r"^\[[^\]]+\]\s*", "", out)
                if dispatch_res.scenarios:
                    esc_txt = "\n".join(f"- {s}" for s in dispatch_res.scenarios)
                    return f"{pref}{out}\n\n**Escenarios proyectados:**\n{esc_txt}"
                return f"{pref}{out}"
        except Exception:
            pass

    if any(s in t for s in ["hola", "buenas", "buenos días", "buenos dias", "buenas tardes", "buenas noches"]):
        return random.choice([
            f"{pref}Listo en el Nodo Buin, jefa. ¿Qué movemos primero?",
            f"{pref}Operativo, jefa. Dime qué quieres revisar.",
        ])

    dispatch_res = router_prometheus.dispatch(
        raw,
        context={"indicadores": obtener_indicadores(), "clima": obtener_clima()},
    )
    if dispatch_res.scenarios:
        esc_txt = "\n".join(f"- {s}" for s in dispatch_res.scenarios)
        return f"{pref}**[{dispatch_res.agent}]** {dispatch_res.content}\n{esc_txt}"
    return f"{pref}**[{dispatch_res.agent}]** {dispatch_res.content}"


def limpiar_texto_para_voz(texto: str) -> str:
    limpio = re.sub(r"^\[[^\]]+\]\s*", "", texto or "")
    limpio = re.sub(r"\[[^\]]+\]\([^)]+\)", " enlace ", limpio)
    limpio = re.sub(r"[*_`#>\[\]|]+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:700]


def programar_voz(texto: str):
    limpio = limpiar_texto_para_voz(texto)
    if not st.session_state.get("voz_activa", True) or not limpio:
        return
    nucleo_actual = st.session_state.get("nucleo", "ULTRÓN")
    code = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
    perfil = PERFILES_VOZ.get(nucleo_actual, {"rate": 0.91, "pitch": 0.78})
    audio_b64 = None
    if st.session_state.get("motor_voz", "").startswith("Auto") and ELEVENLABS_KEY:
        audio_b64 = sintetizar_elevenlabs(limpio, nucleo=nucleo_actual)
    st.session_state["pendiente_voz"] = {
        "texto": limpio,
        "idioma": code,
        "rate": perfil["rate"],
        "pitch": perfil["pitch"],
        "audio_b64": audio_b64,
    }


def reproducir_voz_pendiente():
    pendiente = st.session_state.get("pendiente_voz")
    if not pendiente:
        return
    st.session_state["pendiente_voz"] = None
    audio_b64 = pendiente.get("audio_b64")
    if audio_b64:
        st.markdown(
            f'<audio autoplay style="display:none;"><source src="data:audio/mpeg;base64,{audio_b64}" type="audio/mpeg"></audio>',
            unsafe_allow_html=True,
        )
        return
    txt_json = json.dumps(pendiente["texto"])
    lang = pendiente["idioma"]
    rate_val = float(pendiente.get("rate", 0.91))
    pitch_val = float(pendiente.get("pitch", 0.78))
    js_voz = f"""
    <script>
    (function() {{
        try {{
            if (!('speechSynthesis' in window)) return;
            window.speechSynthesis.cancel();
            const u = new SpeechSynthesisUtterance({txt_json});
            u.lang = {json.dumps(lang)};
            u.rate = {rate_val};
            u.pitch = {pitch_val};
            window.speechSynthesis.speak(u);
        }} catch (e) {{}}
    }})();
    </script>
    """
    try:
        components.html(js_voz, height=1)
    except Exception:
        pass


tema_cfg = TEMAS.get(st.session_state.tema, TEMAS["ESMERALDA TÁCTICO"])
C_PRI = tema_cfg["primary"]
C_ACC = tema_cfg["accent"]
C_BG = tema_cfg["bg"]
C_SIDE = tema_cfg["sidebar"]
C_CARD = tema_cfg["card"]

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {C_BG};
        color: {C_PRI};
    }}
    section[data-testid="stSidebar"] {{
        background-color: {C_SIDE} !important;
    }}
    div[data-testid="stChatInput"] textarea,
    div[data-testid="stChatInput"] input {{
        background-color: #ffffff !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.autorizado:
    st.title("🔺 ULTRÓN // NODO BUIN")
    st.caption("Nodo Buin, Chile • Acceso restringido")
    with st.form("login_titan"):
        pin = st.text_input("PIN Secreto", type="password", placeholder="••••")
        if st.form_submit_button("Iniciar ULTRÓN"):
            if pin.strip() == PIN_SECRETO:
                st.session_state.autorizado = True
                st.session_state.chat = []
                registrar_evento("Sesión iniciada")
                st.rerun()
            else:
                st.error("PIN incorrecto.")
else:
    indicadores = obtener_indicadores()
    clima = obtener_clima()

    with st.sidebar:
        st.header("🔺 Panel de Control")
        if st.button("🧹 Limpiar Chat", use_container_width=True):
            st.session_state.chat = []
            st.session_state.pendiente_voz = None
            st.rerun()
        if st.button("🔒 Bloquear", use_container_width=True):
            st.session_state.autorizado = False
            st.rerun()

        st.session_state.voz_activa = st.checkbox("🔊 Voz activa", value=bool(st.session_state.voz_activa))
        motores_voz = ["Auto (ElevenLabs → Navegador)", "Solo Navegador"]
        st.session_state.motor_voz = st.selectbox(
            "Motor de voz",
            motores_voz,
            index=motores_voz.index(st.session_state.motor_voz) if st.session_state.motor_voz in motores_voz else 0,
        )
        st.session_state.nucleo = st.selectbox("Núcleo activo", MODOS_NUCLEO, index=MODOS_NUCLEO.index(st.session_state.nucleo))
        st.session_state.idioma = st.selectbox("Idioma", list(IDIOMAS.keys()), index=list(IDIOMAS.keys()).index(st.session_state.idioma))
        st.session_state.tema = st.selectbox("Tema visual", list(TEMAS.keys()), index=list(TEMAS.keys()).index(st.session_state.tema))

        with st.expander("🎯 Misiones"):
            nueva_m = st.text_input("Nueva misión", placeholder="Ej. Revisar pendientes")
            if st.button("➕ Añadir", use_container_width=True):
                agregar_mision(nueva_m)
                st.rerun()
            for mid, tarea, estado in obtener_misiones():
                c1, c2, c3 = st.columns([5, 1.2, 1.2])
                c1.markdown(f"**#{mid}** {tarea} *({estado})*")
                if c2.button("✔", key=f"done_{mid}", use_container_width=True):
                    alternar_mision(mid)
                    st.rerun()
                if c3.button("✕", key=f"del_{mid}", use_container_width=True):
                    eliminar_mision(mid)
                    st.rerun()

        with st.expander("🧠 Memoria"):
            for r in leer_recuerdos(6):
                st.markdown(f"• {r}")
            if st.button("🧹 Borrar Memoria", use_container_width=True):
                borrar_recuerdos()
                st.rerun()

    st.title("🔺 ULTRÓN // NODO BUIN")
    st.caption(f"Buin, Chile • Hora local: {hora_chile().strftime('%d/%m/%Y %H:%M:%S')} • Núcleo: {st.session_state.nucleo}")

    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Dólar", fmt_clp(indicadores["dolar"]))
    k2.metric("Euro", fmt_clp(indicadores["euro"]))
    k3.metric("UF", fmt_clp(indicadores["uf"]))
    t_lbl = f"{clima['temp_c']}°C • {clima['condicion']}" if clima.get("temp_c") is not None else clima["condicion"]
    k4.metric("Clima Buin", t_lbl)

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    entrada = st.chat_input("Escribe una orden, consulta o pide analizar escenarios...")
    if entrada:
        st.session_state.chat.append({"role": "user", "content": entrada})
        respuesta = generar_respuesta(st.session_state.nucleo, entrada, st.session_state.idioma)
        st.session_state.chat.append({"role": "assistant", "content": respuesta})
        registrar_evento(f"Consulta: {entrada[:35]}")
        programar_voz(respuesta)
        st.rerun()

    reproducir_voz_pendiente()
