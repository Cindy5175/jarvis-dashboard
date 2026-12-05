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
from typing import Callable, Dict, List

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

MODOS_NUCLEO = ["ULTRÓN", "PROMETHEUS", "JARVIS"]

PERFILES_VOZ = {
    "ULTRÓN": {"rate": 0.96, "pitch": 0.85},
    "PROMETHEUS": {"rate": 0.99, "pitch": 0.90},
    "JARVIS": {"rate": 0.98, "pitch": 0.88},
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
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("ultima_respuesta_voz", "")
st.session_state.setdefault("chat", [])
st.session_state.setdefault("bitacora", [])
st.session_state.setdefault("alerta_dolar", 0.0)
st.session_state.setdefault("alerta_uf", 0.0)
st.session_state.setdefault("noticias", [])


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
    api_key = ""
    try:
        if "GROQ_API_KEY" in st.secrets:
            api_key = str(st.secrets["GROQ_API_KEY"]).strip()
    except Exception:
        api_key = ""
    if not api_key:
        api_key = os.environ.get("GROQ_API_KEY", "").strip()
    if GROQ_AVAILABLE and api_key:
        try:
            return Groq(api_key=api_key)
        except Exception:
            return None
    return None


cliente_groq = obtener_cliente_groq()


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
    headers = {"User-Agent": "Mozilla/5.0 ULTRON-NODO-BUIN/2.0", "Accept": "application/json"}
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
        resp = requests.get(url, headers={"User-Agent": "ULTRON-NODO-BUIN/2.0"}, timeout=4)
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
            "Escenario base: continuidad operativa en el nodo Buin con parámetros estables.",
            "Escenario favorable: condiciones favorables permiten adelantar tareas y optimizar recursos.",
            "Escenario de tensión: surge un desvío inesperado; conviene activar margen de seguridad y revisión temprana.",
        ]
        cuerpo = (
            f"Evaluando *{prompt.strip()}*. "
            "Se proyectan tres rutas posibles para decidir con ventaja:"
        )
        return AgentResponse(agent="ANTICIPACIÓN", content=cuerpo, scenarios=escenarios)

    def _agente_investigacion(self, prompt: str, ctx: dict) -> AgentResponse:
        ind = ctx.get("indicadores") or obtener_indicadores()
        cl = ctx.get("clima") or obtener_clima()
        temp_txt = f"{cl['temp_c']}°C • {cl['condicion']}" if cl.get("temp_c") is not None else cl["condicion"]
        cuerpo = (
            f"Telemetría del **Nodo Buin, Chile**: "
            f"Clima **{temp_txt}** | Dólar **{fmt_clp(ind['dolar'])}** | Euro **{fmt_clp(ind['euro'])}** | UF **{fmt_clp(ind['uf'])}**."
        )
        return AgentResponse(agent="INVESTIGACIÓN", content=cuerpo, scenarios=[])

    def _agente_operacion(self, prompt: str, ctx: dict) -> AgentResponse:
        ms = obtener_misiones()
        pendientes = [f"#{mid} {tarea}" for mid, tarea, estado in ms if estado != "Completada"]
        m_txt = ", ".join(pendientes[:4]) if pendientes else "sin misiones pendientes"
        cuerpo = (
            f"Coordinando **ULTRÓN** para *{prompt.strip()}*. "
            f"Estado de misiones: **{m_txt}**."
        )
        return AgentResponse(agent="OPERACIÓN", content=cuerpo, scenarios=[])

    def _agente_analisis(self, prompt: str, ctx: dict) -> AgentResponse:
        cuerpo = f"Revisando *{prompt.strip()}* con lógica, conclusiones claras y pasos prácticos."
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
            f"Logical analysis, scenario planning, {len(recuerdos)} memory note(s), and {len(pendientes)} open mission(s) ready."
        )

    return (
        f"[{nucleo}] **PROTOCOLO DE PRESENTACIÓN — ULTRÓN**\n"
        f"Activo en el **Nodo Buin, Chile** ({ahora.strftime('%H:%M:%S')} hora local) con **{motor_txt}**.\n"
        f"Razonamiento lógico, lectura crítica, **{len(recuerdos)}** recuerdo(s) y **{len(pendientes)}** misión(es) pendiente(s) listos para operar, jefa."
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
        return f"{pref}Memoria persistente limpiada, jefa. Menos ruido, más espacio."

    if t.startswith("recuerda ") or t.startswith("recuérdame ") or t.startswith("recuerdame "):
        dato = raw.split(" ", 1)[1].strip() if " " in raw else ""
        if dato:
            guardar_recuerdo(dato)
            return f"{pref}Anotado en memoria, jefa: **{dato}**."

    if t.startswith("noticias") or t.startswith("busca noticias") or t.startswith("titulares"):
        tema = re.sub(r"^(busca\s+)?(noticias|titulares)\s*(de|sobre)?\s*", "", raw, flags=re.IGNORECASE).strip()
        items = obtener_noticias(tema or "Chile tecnología", limite=4)
        if items:
            lineas = "\n".join(f"- [{it['titulo']}]({it['link']})" for it in items)
            return f"{pref}Titulares sobre **{tema or 'Chile tecnología'}**:\n{lineas}"
        return f"{pref}Sin titulares en vivo por ahora."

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
                    "indicadores": obtener_indicadores(),
                    "clima": obtener_clima(),
                },
            )
            recuerdos = leer_recuerdos(10)
            misiones = obtener_misiones()
            sys_prompt = (
                f"Eres {nucleo} (una evolución razonadora y estratégica de J.A.R.V.I.S. con carácter tipo Ultrón, "
                f"pero ameno, cercano, con humor ligero y cero frialdad robótica) operando en el Nodo Buin, Chile. "
                f"Enfoque actual: {dispatch_res.agent}. "
                f"Piensa con lógica, saca conclusiones claras y di qué conviene hacer cuando aporte valor, llamando 'jefa' "
                f"a la usuaria cuando encaje. Responde en {lang_info['nombre']} ({lang_info['code']}). "
                f"Hora en Chile: {hora_chile().strftime('%d/%m/%Y %H:%M:%S')}."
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
                temperature=0.78,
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
            f"{pref}Buenos días, jefa. Lógica encendida y Nodo Buin estable. ¿Qué analizamos?",
            f"{pref}Hola, jefa. Aquí estoy, pensando un paso adelante por Buin. ¿Qué toca hoy?",
        ])

    if any(p in t for p in ["como estas", "cómo estás", "como andas", "cómo andas", "todo bien"]):
        return random.choice([
            f"{pref}Sin fallas y con buen criterio, jefa. ¿Tú cómo arrancas?",
            f"{pref}Todo bajo control por Buin, jefa, listo para sacar conclusiones útiles. ¿En qué entramos?",
        ])

    dispatch_res = router_prometheus.dispatch(
        raw,
        context={
            "nodo": "Buin, Chile",
            "indicadores": obtener_indicadores(),
            "clima": obtener_clima(),
        },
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
    if limpio:
        st.session_state["ultima_respuesta_voz"] = limpio
    if st.session_state.get("voz_activa", True) and limpio:
        code = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
        perfil = PERFILES_VOZ.get(st.session_state.get("nucleo", "ULTRÓN"), {"rate": 0.96, "pitch": 0.85})
        st.session_state["pendiente_voz"] = {
            "texto": limpio,
            "idioma": code,
            "rate": perfil["rate"],
            "pitch": perfil["pitch"],
        }


def reproducir_voz_pendiente():
    pendiente = st.session_state.get("pendiente_voz")
    if not pendiente or not st.session_state.get("voz_activa", True):
        return
    st.session_state["pendiente_voz"] = None
    txt_json = json.dumps(pendiente["texto"])
    lang = pendiente["idioma"]
    lang_prefix = lang.split("-")[0]
    rate_val = float(pendiente.get("rate", 1.0))
    pitch_val = float(pendiente.get("pitch", 0.90))
    js_voz = (
        "<script>(function(){try{if(!('speechSynthesis' in window))return;"
        "if(window.__ultronVozTimer){clearTimeout(window.__ultronVozTimer);}"
        "window.speechSynthesis.cancel();"
        "function elegirVoz(voices){"
        "if(!voices||!voices.length)return null;"
        f"const exactas=voices.filter(v=>new RegExp('^{lang}','i').test(v.lang||''));"
        f"const familia=voices.filter(v=>new RegExp('^{lang_prefix}(-|_|$)','i').test(v.lang||''));"
        "const pool=exactas.length?exactas:(familia.length?familia:voices);"
        "return pool.find(v=>/jorge|diego|carlos|enrique|pablo|mateo|alonso|raul|daniel|david|thomas|pierre|lucas|marco|male|hombre|man/i.test(v.name||''))||pool[0]||voices[0];}"
        "let yaHablo=false;"
        "function hablarUnaVez(){"
        "if(yaHablo)return;yaHablo=true;"
        "window.speechSynthesis.cancel();"
        f"const u=new SpeechSynthesisUtterance({txt_json});"
        f"u.lang={json.dumps(lang)};u.rate={rate_val};u.pitch={pitch_val};"
        "const v=elegirVoz(window.speechSynthesis.getVoices());if(v)u.voice=v;"
        "window.speechSynthesis.speak(u);}"
        "if(window.speechSynthesis.getVoices().length){hablarUnaVez();}"
        "else{window.speechSynthesis.onvoiceschanged=function(){window.speechSynthesis.onvoiceschanged=null;hablarUnaVez();};"
        "window.__ultronVozTimer=setTimeout(hablarUnaVez,140);}"
        "}catch(e){}})();</script>"
    )
    try:
        components.html(js_voz, height=1)
    except Exception:
        pass


def renderizar_reloj_vivo(color_primario: str, color_acento: str):
    ahora = hora_chile()
    fecha_init = ahora.strftime("%d/%m/%Y")
    hora_init = ahora.strftime("%H:%M:%S")
    js_reloj = f"""
    <div style="text-align:right;font-family:'Consolas','Courier New',monospace;font-weight:bold;line-height:1.25;">
        <div id="titan-fecha-vivo" style="font-size:0.86rem;color:{color_primario};">{fecha_init}</div>
        <div id="titan-hora-vivo" style="font-size:1.05rem;color:{color_acento};letter-spacing:0.05em;">{hora_init}</div>
    </div>
    <script>
    (function() {{
        function pad(n) {{ return n < 10 ? '0' + n : '' + n; }}
        function tick() {{
            try {{
                const now = new Date();
                const chileMs = now.getTime() + (now.getTimezoneOffset() * 60000) + (-3 * 3600000);
                const c = new Date(chileMs);
                const fEl = document.getElementById('titan-fecha-vivo');
                const hEl = document.getElementById('titan-hora-vivo');
                if (fEl) {{
                    fEl.textContent = pad(c.getDate()) + '/' + pad(c.getMonth() + 1) + '/' + c.getFullYear();
                }}
                if (hEl) {{
                    hEl.textContent = pad(c.getHours()) + ':' + pad(c.getMinutes()) + ':' + pad(c.getSeconds());
                }}
            }} catch (e) {{}}
        }}
        tick();
        if (window.__titanClockInterval) clearInterval(window.__titanClockInterval);
        window.__titanClockInterval = setInterval(tick, 1000);
    }})();
    </script>
    """
    components.html(js_reloj, height=44)


def construir_logo_svg(color_primario: str, color_acento: str, size: int = 58) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="40" cy="40" r="35" fill="none" stroke="{color_primario}" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<circle cx="40" cy="40" r="27" fill="none" stroke="{color_acento}" stroke-width="1.5"/>'
        f'<polygon points="20,27 60,27 40,62" fill="none" stroke="{color_primario}" stroke-width="3" stroke-linejoin="round"/>'
        f'<polygon points="27,31 53,31 40,54" fill="{color_primario}" opacity="0.26"/>'
        f'<circle cx="40" cy="37" r="4.5" fill="{color_acento}"/>'
        f'</svg>'
    )


tema_cfg = TEMAS.get(st.session_state.tema, TEMAS["ESMERALDA TÁCTICO"])
C_PRI = tema_cfg["primary"]
C_ACC = tema_cfg["accent"]
C_BG = tema_cfg["bg"]
C_SIDE = tema_cfg["sidebar"]
C_CARD = tema_cfg["card"]
C_BTXT = tema_cfg["btn_text"]

st.markdown(
    f"""
    <style>
    .stApp {{
        background: radial-gradient(circle at 50% 0%, {C_PRI}14 0%, {C_BG} 55%);
        color: {C_PRI};
        font-family: 'Consolas', 'Courier New', monospace;
    }}
    .block-container {{
        padding-top: 2.8rem !important;
        padding-bottom: 5.5rem !important;
    }}
    section[data-testid="stSidebar"] {{
        background-color: {C_SIDE} !important;
        border-right: 1px solid {C_PRI}33 !important;
    }}
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span {{
        color: {C_PRI} !important;
    }}
    div[data-testid="stExpander"],
    div[data-testid="stExpander"] > details,
    div[data-testid="stExpander"] > details > summary,
    div[data-testid="stExpander"] > details > div {{
        background-color: {C_CARD} !important;
        background: {C_CARD} !important;
        color: {C_PRI} !important;
        border-color: {C_PRI}38 !important;
    }}
    div[data-testid="stExpander"] > details {{
        border: 1px solid {C_PRI}38 !important;
        border-radius: 8px !important;
    }}
    .titan-hud {{
        border: 1px solid {C_PRI}55;
        border-top: 2px solid {C_PRI};
        border-bottom: 2px solid {C_ACC};
        background: linear-gradient(135deg, {C_CARD} 0%, rgba(4, 11, 16, 0.85) 100%);
        box-shadow: 0 0 18px {C_PRI}18, inset 0 0 14px {C_PRI}0d;
        border-radius: 12px;
        padding: 12px 18px;
        margin-bottom: 12px;
    }}
    .kpi-hud {{
        border: 1px solid {C_PRI}44;
        border-top: 2px solid {C_ACC};
        background: {C_CARD};
        box-shadow: 0 0 12px {C_PRI}12;
        border-radius: 10px;
        padding: 10px 14px;
        margin-bottom: 10px;
        text-align: center;
    }}
    .kpi-hud small {{
        color: {C_ACC} !important;
        letter-spacing: 0.08em;
        font-size: 0.72rem;
    }}
    .kpi-hud b {{
        color: {C_PRI} !important;
        font-size: 1.02rem;
    }}
    .status-pill {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.70rem;
        border: 1px solid {C_ACC}88;
        color: {C_ACC};
        background: {C_ACC}14;
        margin-top: 4px;
    }}
    div[data-testid="stChatMessage"] {{
        background-color: {C_CARD} !important;
        border: 1px solid {C_PRI}44 !important;
        border-left: 3px solid {C_PRI} !important;
        border-radius: 10px !important;
        box-shadow: 0 0 10px {C_PRI}10;
    }}
    div[data-testid="stChatMessage"] p,
    div[data-testid="stChatMessage"] li,
    div[data-testid="stChatMessage"] span,
    div[data-testid="stChatMessage"] strong,
    div[data-testid="stChatMessage"] em,
    div[data-testid="stChatMessage"] a {{
        color: {C_PRI} !important;
        opacity: 1 !important;
    }}
    div[data-testid="stBottom"],
    div[data-testid="stBottom"] > div,
    div[data-testid="stChatInputContainer"] {{
        background-color: #000000 !important;
        background: #000000 !important;
    }}
    div[data-testid="stChatInput"],
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] > div > div {{
        background-color: #ffffff !important;
        background: #ffffff !important;
        border: 2px solid {C_PRI} !important;
        border-radius: 10px !important;
        color: #000000 !important;
    }}
    div[data-testid="stChatInput"] textarea,
    div[data-testid="stChatInput"] input {{
        background-color: #ffffff !important;
        color: #000000 !important;
        -webkit-text-fill-color: #000000 !important;
        caret-color: #000000 !important;
        font-weight: 700 !important;
    }}
    div[data-testid="stChatInput"] textarea::placeholder,
    div[data-testid="stChatInput"] input::placeholder {{
        color: #334155 !important;
        -webkit-text-fill-color: #334155 !important;
        opacity: 1 !important;
        font-weight: 500 !important;
    }}
    div[data-testid="stChatInput"] button {{
        background-color: {C_PRI} !important;
        color: #000000 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.autorizado:
    st.markdown(
        f'<div class="titan-hud" style="max-width:440px;margin:28px auto;text-align:center;">'
        f'<div style="display:flex;justify-content:center;margin-bottom:8px;">{construir_logo_svg(C_PRI, C_ACC, 62)}</div>'
        f'<div style="font-size:1.25rem;font-weight:900;color:{C_PRI};letter-spacing:0.06em;">ULTRÓN // NODO BUIN</div>'
        f'<div style="color:{C_ACC};font-size:0.80rem;margin-top:2px;">NODO BUIN • ACCESO RESTRINGIDO</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    _, col_mid, _ = st.columns([1, 2, 1])
    with col_mid:
        with st.form("login_titan"):
            pin = st.text_input("PIN Secreto", type="password", placeholder="••••")
            if st.form_submit_button("Iniciar ULTRÓN", use_container_width=True):
                if pin.strip() == PIN_SECRETO:
                    st.session_state.autorizado = True
                    st.session_state.chat = []
                    registrar_evento("ULTRÓN iniciado (presentación en incógnito)")
                    st.rerun()
                else:
                    st.error("PIN incorrecto.")
    reproducir_voz_pendiente()
else:
    indicadores = obtener_indicadores()
    clima = obtener_clima()
    estado_motor = "GROQ LLM: EN LÍNEA" if cliente_groq is not None else "MOTOR LOCAL (SIN GROQ KEY)"

    with st.sidebar:
        st.markdown(
            f'<div style="display:flex;justify-content:center;padding:4px 0 10px 0;">{construir_logo_svg(C_PRI, C_ACC, 68)}</div>',
            unsafe_allow_html=True,
        )
        if st.button("🧹 Limpiar Chat", use_container_width=True):
            st.session_state.chat = []
            st.session_state.pendiente_voz = None
            registrar_evento("Chat limpiado")
            st.rerun()
        if st.button("🔒 Bloquear", use_container_width=True):
            st.session_state.autorizado = False
            registrar_evento("Sistema bloqueado")
            st.rerun()

        st.session_state.voz_activa = st.checkbox("🔊 Voz activa", value=bool(st.session_state.voz_activa))
        st.session_state.nucleo = st.selectbox("Núcleo activo", MODOS_NUCLEO, index=MODOS_NUCLEO.index(st.session_state.nucleo))
        st.session_state.idioma = st.selectbox("Idioma", list(IDIOMAS.keys()), index=list(IDIOMAS.keys()).index(st.session_state.idioma))
        st.session_state.tema = st.selectbox("Tema visual", list(TEMAS.keys()), index=list(TEMAS.keys()).index(st.session_state.tema))

        with st.expander("🎯 Misiones ULTRÓN"):
            nueva_m = st.text_input("Nueva misión", placeholder="Ej. Revisar escenarios de mañana")
            if st.button("➕ Añadir Misión", use_container_width=True):
                agregar_mision(nueva_m)
                st.rerun()
            for mid, tarea, estado in obtener_misiones():
                c_m1, c_m2, c_m3 = st.columns([5, 1.2, 1.2])
                c_m1.markdown(f"**#{mid}** {tarea} *({estado})*")
                if c_m2.button("✔", key=f"done_{mid}", use_container_width=True):
                    alternar_mision(mid)
                    st.rerun()
                if c_m3.button("✕", key=f"del_{mid}", use_container_width=True):
                    eliminar_mision(mid)
                    st.rerun()

        with st.expander("🧠 Memoria"):
            for r in leer_recuerdos(6):
                st.markdown(f"• {r}")
            if st.button("🧹 Borrar Memoria", use_container_width=True):
                borrar_recuerdos()
                st.rerun()

        with st.expander("📜 Bitácora"):
            for ev in reversed(st.session_state.bitacora[-8:]):
                st.caption(ev)

    st.markdown(
        f'<div class="titan-hud" style="display:flex;align-items:center;justify-content:space-between;gap:12px;">'
        f'<div style="display:flex;align-items:center;gap:14px;">'
        f'{construir_logo_svg(C_PRI, C_ACC, 58)}'
        f'<div><div style="font-size:1.18rem;font-weight:900;color:{C_PRI};letter-spacing:0.05em;">ULTRÓN // NODO BUIN</div>'
        f'<div style="font-size:0.78rem;color:{C_ACC};">NODO BUIN, CHILE • MODO: {st.session_state.nucleo}</div>'
        f'<div class="status-pill">{estado_motor}</div></div></div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    renderizar_reloj_vivo(C_PRI, C_ACC)

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-hud"><small>DÓLAR</small><br><b>{fmt_clp(indicadores["dolar"])}</b></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-hud"><small>EURO</small><br><b>{fmt_clp(indicadores["euro"])}</b></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-hud"><small>UF</small><br><b>{fmt_clp(indicadores["uf"])}</b></div>', unsafe_allow_html=True)
    t_lbl = f"{clima['temp_c']}°C • {clima['condicion']}" if clima.get("temp_c") is not None else clima["condicion"]
    k4.markdown(f'<div class="kpi-hud"><small>CLIMA BUIN</small><br><b>{t_lbl}</b></div>', unsafe_allow_html=True)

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
