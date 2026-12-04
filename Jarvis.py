import datetime
import io
import json
import math
import os
import random
import re
import sqlite3
import urllib.parse
import urllib.request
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
    from PIL import Image
    PIL_AVAILABLE = True
except Exception:
    Image = None
    PIL_AVAILABLE = False

st.set_page_config(
    page_title="IA AUTÓNOMO // NODO BUIN",
    page_icon="🔺",
    layout="wide",
    initial_sidebar_state="expanded",
)

PIN_SECRETO = "2805"
DB_PATH = "jarvis_misiones.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422

NUCLEOS = ["JARVIS", "VIERNES", "NOVA", "ARTEX"]

PERFILES_VOZ = {
    "JARVIS": {"rate": 0.98, "pitch": 0.88},
    "VIERNES": {"rate": 1.05, "pitch": 1.04},
    "NOVA": {"rate": 1.02, "pitch": 1.00},
    "ARTEX": {"rate": 0.96, "pitch": 0.92},
}

IDIOMAS = {
    "Español (es-CL)": {"code": "es-CL", "nombre": "español (Chile)"},
    "English (en-US)": {"code": "en-US", "nombre": "English"},
    "Français (fr-FR)": {"code": "fr-FR", "nombre": "français"},
    "Português (pt-BR)": {"code": "pt-BR", "nombre": "português"},
    "Italiano (it-IT)": {"code": "it-IT", "nombre": "italiano"},
    "Deutsch (de-DE)": {"code": "de-DE", "nombre": "Deutsch"},
}

TEMAS = {
    "ESMERALDA TÁCTICO": {
        "primary": "#00f5a0",
        "accent": "#00d9f5",
        "bg": "#050d12",
        "card": "rgba(0, 245, 160, 0.08)",
        "btn_text": "#050d12",
    },
    "VIOLETA NEÓN": {
        "primary": "#c77dff",
        "accent": "#4cc9f0",
        "bg": "#0b0614",
        "card": "rgba(199, 125, 255, 0.09)",
        "btn_text": "#0b0614",
    },
    "CORAL SOLAR": {
        "primary": "#ff7b54",
        "accent": "#ffd166",
        "bg": "#120806",
        "card": "rgba(255, 123, 84, 0.09)",
        "btn_text": "#120806",
    },
    "AZUL ELÉCTRICO": {
        "primary": "#38bdf8",
        "accent": "#34d399",
        "bg": "#050b16",
        "card": "rgba(56, 189, 248, 0.08)",
        "btn_text": "#050b16",
    },
}

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo", "JARVIS")
st.session_state.setdefault("idioma", "Español (es-CL)")
st.session_state.setdefault("tema", "ESMERALDA TÁCTICO")
st.session_state.setdefault("voz_activa", True)
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("ultima_respuesta_voz", "")
st.session_state.setdefault("capa_radar", "SATELITAL // BUIN")
st.session_state.setdefault("modo_camara", "VISIÓN NOCTURNA")
st.session_state.setdefault("panel_nota_voz", False)
st.session_state.setdefault("borrador_nota_voz", "")
st.session_state.setdefault("chat", [])
st.session_state.setdefault("notas", [])
st.session_state.setdefault("bitacora", [])
st.session_state.setdefault("alerta_dolar", 0.0)
st.session_state.setdefault("alerta_uf", 0.0)
st.session_state.setdefault("recordatorio_hora", "")
st.session_state.setdefault("recordatorio_msg", "")
st.session_state.setdefault("noticias", [])


def hora_chile() -> datetime.datetime:
    tz = datetime.timezone(datetime.timedelta(hours=-3))
    return datetime.datetime.now(tz)


def registrar_evento(detalle: str):
    stamp = hora_chile().strftime("%H:%M:%S")
    st.session_state["bitacora"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora"] = st.session_state["bitacora"][-25:]


def fmt_clp(valor: float) -> str:
    return "$" + f"{float(valor):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def etiqueta_nucleo(nucleo: str) -> str:
    return "J.A.R.V.I.S." if nucleo == "JARVIS" else nucleo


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


def leer_recuerdos(limite: int = 12):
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


def limpiar_misiones():
    try:
        conn = sqlite3.connect(DB_PATH, check_same_thread=False, timeout=5)
        cur = conn.cursor()
        cur.execute("DELETE FROM misiones")
        conn.commit()
        conn.close()
        registrar_evento("Misiones limpiadas")
    except Exception:
        pass


@st.cache_data(ttl=300)
def obtener_indicadores():
    headers = {"User-Agent": "Mozilla/5.0 IA-Autonomo-Buin/4.6", "Accept": "application/json"}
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
def obtener_clima():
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
                    "fuente": "Open-Meteo",
                    "live": True,
                }
    except Exception:
        pass

    try:
        req = urllib.request.Request("https://wttr.in/Buin?format=%C+%t", headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            txt = r.read().decode("utf-8", errors="ignore").strip()
            if txt and "<html" not in txt.lower() and len(txt) < 80:
                return {"temp_c": None, "condicion": txt, "fuente": "wttr.in", "live": True}
    except Exception:
        pass

    return {"temp_c": None, "condicion": "sin lectura en vivo", "fuente": "local", "live": False}


@st.cache_data(ttl=600)
def obtener_noticias(tema: str = "Chile tecnología", limite: int = 5):
    q = urllib.parse.quote((tema or "Chile tecnología").strip())
    url = f"https://news.google.com/rss/search?q={q}&hl=es-419&gl=CL&ceid=CL:es-419"
    items = []
    try:
        resp = requests.get(url, headers={"User-Agent": "IA-Autonomo-Buin/4.6"}, timeout=4)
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


def construir_resumen_buin(nucleo: str) -> str:
    ahora = hora_chile()
    ind = obtener_indicadores()
    cl = obtener_clima()
    misiones = obtener_misiones()
    pendientes = [f"#{mid} {tarea}" for mid, tarea, estado in misiones if estado != "Completada"]
    noticias = obtener_noticias("Chile tecnología", limite=2)

    temp_txt = f"{cl['temp_c']}°C • {cl['condicion']}" if cl.get("temp_c") is not None else cl["condicion"]
    m_line = ", ".join(pendientes[:4]) if pendientes else "ninguna pendiente"
    n_lines = "\n".join(f"  - [{it['titulo']}]({it['link']})" for it in noticias) if noticias else "  - Sin titulares en este momento"

    return (
        f"[{nucleo}] **Resumen del Nodo Buin** ({ahora.strftime('%d/%m/%Y %H:%M:%S')}):\n"
        f"- **Clima Buin:** {temp_txt}\n"
        f"- **Divisas:** Dólar {fmt_clp(ind['dolar'])} | Euro {fmt_clp(ind['euro'])} | UF {fmt_clp(ind['uf'])}\n"
        f"- **Misiones pendientes:** {m_line}\n"
        f"- **Titulares:**\n{n_lines}"
    )


def protocolo_presentacion(nucleo: str, idioma_label: str) -> str:
    ahora = hora_chile()
    nombre = etiqueta_nucleo(nucleo)
    code = IDIOMAS.get(idioma_label, IDIOMAS["Español (es-CL)"])["code"]
    h = ahora.hour
    motor_txt = "Groq LLM" if cliente_groq is not None else "núcleo local"
    recuerdos = leer_recuerdos(4)
    mem_txt = f" Tengo {len(recuerdos)} recuerdo(s) activo(s)." if recuerdos else ""

    if code.startswith("en"):
        saludo = "Good morning" if h < 12 else ("Good afternoon" if h < 20 else "Good evening")
        return (
            f"[{nucleo}] {saludo}, Boss. Presentation protocol complete: **{nombre}** is online "
            f"at **Buin Node, Chile** ({ahora.strftime('%H:%M:%S')}) running on **{motor_txt}**. "
            f"Ready for conversation, science, history, math, physics, chemistry, market rates, Buin weather, news, memory, missions, and voice.{mem_txt}"
        )

    saludo = "Buenos días" if h < 12 else ("Buenas tardes" if h < 20 else "Buenas noches")
    perfiles = {
        "JARVIS": (
            f"[{nucleo}] {saludo}, jefa. Protocolo de presentación activado: soy **{nombre}**, "
            f"núcleo de **IA Autónoma** operativo en el **Nodo Buin, Chile** ({ahora.strftime('%H:%M:%S')}) "
            f"con enlace **{motor_txt}**. Domino conversación fluida, ciencia, biología, historia, matemática, física y química, "
            f"además de divisas, clima de Buin, noticias, misiones, memoria y voz.{mem_txt} ¿En qué te apoyo?"
        ),
        "VIERNES": (
            f"[{nucleo}] ¡{saludo}, jefa! Protocolo de presentación listo: soy **{nombre}**, "
            f"operativa en **Buin, Chile** ({ahora.strftime('%H:%M:%S')}) sobre **{motor_txt}**. "
            f"Lista para ciencia, historia, cálculo, química, física, indicadores, clima, noticias, misiones y voz.{mem_txt} ¿Qué partimos haciendo?"
        ),
        "NOVA": (
            f"[{nucleo}] ¡{saludo}, jefa! Protocolo de presentación completo: soy **{nombre}**, "
            f"en línea desde **Buin, Chile** ({ahora.strftime('%H:%M:%S')}) con **{motor_txt}**. "
            f"Enfocada en exploración, ciencia, historia, noticias, telemetría, memoria y conversación ágil.{mem_txt} ¿Qué revisamos hoy?"
        ),
        "ARTEX": (
            f"[{nucleo}] ¡{saludo}, jefa! Protocolo de presentación activo: soy **{nombre}**, "
            f"núcleo analítico en **Buin, Chile** ({ahora.strftime('%H:%M:%S')}) vía **{motor_txt}**. "
            f"Preparado para matemática, física, química, biología, historia, indicadores y seguimiento.{mem_txt} ¿Qué resolvemos?"
        ),
    }
    return perfiles.get(
        nucleo,
        f"[{nucleo}] {saludo}, jefa. Protocolo de presentación listo desde **Buin, Chile** ({ahora.strftime('%H:%M:%S')}). ¿En qué te ayudo?",
    )


def saludo_nucleo(nucleo: str, idioma_label: str) -> str:
    return protocolo_presentacion(nucleo, idioma_label)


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


def conocimiento_rapido(texto: str, nucleo: str):
    t = (texto or "").strip().lower()
    pref = f"[{nucleo}] "
    if ("patas" in t or "patas tiene" in t) and ("mosca" in t or "insecto" in t):
        return (
            f"{pref}Una mosca tiene **6 patas** (3 pares articulados unidos al tórax), "
            f"como todo insecto adulto, y en sus extremos tiene almohadillas adhesivas que le permiten caminar incluso boca abajo."
        )
    if "velocidad de la luz" in t:
        return f"{pref}En el vacío, la luz viaja a unos **299.792 km/s** (aproximadamente **300.000 km/s**)."
    if "agua" in t and ("fórmula" in t or "formula" in t or "química" in t or "quimica" in t):
        return f"{pref}La fórmula química del agua es **H₂O**: dos átomos de hidrógeno unidos covalentemente a un átomo de oxígeno."
    if "independencia de chile" in t:
        return f"{pref}El proceso de independencia de Chile se inició con la **Primera Junta Nacional de Gobierno el 18 de septiembre de 1810** y se consolidó en **1818**."
    if "gravedad" in t and ("tierra" in t or "aceleración" in t or "aceleracion" in t):
        return f"{pref}La aceleración estándar de gravedad cerca de la superficie terrestre es de aproximadamente **9,81 m/s²**."
    return None


def generar_respuesta(nucleo: str, texto: str, idioma_label: str) -> str:
    raw = (texto or "").strip()
    t = raw.lower()
    pref = f"[{nucleo}] "
    lang_info = IDIOMAS.get(idioma_label, IDIOMAS["Español (es-CL)"])

    if any(p in t for p in ["protocolo de presentacion", "protocolo de presentación", "preséntate", "presentate", "quién eres", "quien eres"]):
        return protocolo_presentacion(nucleo, idioma_label)

    if any(p in t for p in ["resumen del día", "resumen del dia", "resumen buin", "resumen"]):
        return construir_resumen_buin(nucleo)

    if t in {"misiones", "ver misiones", "mis misiones"}:
        ms = obtener_misiones()
        if not ms:
            return f"{pref}No tienes misiones registradas ahora mismo, jefa."
        lineas = "\n".join(f"- **#{mid}** {tarea} *({estado})*" for mid, tarea, estado in ms)
        return f"{pref}Misiones actuales:\n{lineas}"

    if t in {"notas", "ver notas", "mis notas"}:
        ns = st.session_state.get("notas", [])
        if not ns:
            return f"{pref}No tienes notas rápidas guardadas en esta sesión, jefa."
        lineas = "\n".join(f"- **{i}.** {n}" for i, n in enumerate(ns, 1))
        return f"{pref}Notas rápidas:\n{lineas}"

    if any(p in t for p in ["limpia memoria", "borrar memoria", "borra memoria"]):
        borrar_recuerdos()
        return f"{pref}Memoria persistente limpiada, jefa."

    if t.startswith("recuerda ") or t.startswith("recuérdame ") or t.startswith("recuerdame "):
        dato = raw.split(" ", 1)[1].strip() if " " in raw else ""
        if dato:
            guardar_recuerdo(dato)
            return f"{pref}Anotado, jefa: guardé **{dato}** en memoria."

    if t.startswith("noticias") or t.startswith("busca noticias") or t.startswith("titulares"):
        tema = re.sub(r"^(busca\s+)?(noticias|titulares)\s*(de|sobre)?\s*", "", raw, flags=re.IGNORECASE).strip()
        items = obtener_noticias(tema or "Chile tecnología", limite=4)
        if items:
            lineas = "\n".join(f"- [{it['titulo']}]({it['link']})" for it in items)
            return f"{pref}Titulares sobre **{tema or 'Chile tecnología'}**:\n{lineas}"
        return f"{pref}No pude obtener titulares en vivo ahora mismo."

    if any(k in t for k in ["dólar", "dolar", "euro", "uf", "divisa", "moneda"]):
        ind = obtener_indicadores()
        nota = " (respaldo)" if ind.get("respaldo") else ""
        return f"{pref}Indicadores{nota}: Dólar **{fmt_clp(ind['dolar'])}**, Euro **{fmt_clp(ind['euro'])}**, UF **{fmt_clp(ind['uf'])}**."

    if any(k in t for k in ["clima", "temperatura", "lluvia", "tiempo"]):
        cl = obtener_clima()
        temp = f" **{cl['temp_c']}°C**," if cl.get("temp_c") is not None else ""
        return f"{pref}En Buin:{temp} **{cl['condicion']}**."

    if any(k in t for k in ["hora", "fecha", "día de hoy", "dia de hoy", "segundero"]):
        ahora = hora_chile()
        return f"{pref}Son las **{ahora.strftime('%H:%M:%S')}** del **{ahora.strftime('%d/%m/%Y')}** (hora de Chile)."

    calc = resolver_calculo(raw)
    if calc:
        registrar_evento(f"Cálculo: {raw}")
        return f"{pref}{calc}"

    dato_rapido = conocimiento_rapido(raw, nucleo)
    if dato_rapido and cliente_groq is None:
        return dato_rapido

    if cliente_groq is not None:
        try:
            recuerdos = leer_recuerdos(10)
            misiones = obtener_misiones()
            sys_prompt = (
                f"Eres el núcleo {etiqueta_nucleo(nucleo)} ({nucleo}) de IA AUTÓNOMO en el Nodo Buin, Chile. "
                f"Habla con lenguaje fluido, natural, claro y cercano, llamando 'jefa' a la usuaria cuando encaje, "
                f"sin sonar robótico ni repetir fórmulas vacías. Tienes sólido conocimiento general en ciencia, biología, "
                f"historia, matemática, física y química, y respondes con precisión y claridad. "
                f"Responde en {lang_info['nombre']} ({lang_info['code']}). "
                f"Hora actual en Chile: {hora_chile().strftime('%d/%m/%Y %H:%M:%S')}."
            )
            if recuerdos:
                sys_prompt += " Memoria persistente de la usuaria: " + " | ".join(recuerdos) + "."
            if m
