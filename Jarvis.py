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
    headers = {"User-Agent": "Mozilla/5.0 IA-Autonomo-Buin/4.4", "Accept": "application/json"}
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
                return {"temp_c": round(float(temp), 1), "condicion": describir_clima(code), "fuente": "Open-Meteo", "live": True}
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
        resp = requests.get(url, headers={"User-Agent": "IA-Autonomo-Buin/4.4"}, timeout=4)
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
            if misiones:
                m_txt = ", ".join(f"#{mid} {tarea} ({estado})" for mid, tarea, estado in misiones[:6])
                sys_prompt += f" Misiones registradas: {m_txt}."

            msgs = [{"role": "system", "content": sys_prompt}]
            for m in st.session_state["chat"][-10:]:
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
                return f"{pref}{out}"
        except Exception:
            pass

    if dato_rapido:
        return dato_rapido

    if any(s in t for s in ["hola", "buenas", "buenos días", "buenos dias", "buenas tardes", "buenas noches"]):
        return protocolo_presentacion(nucleo, idioma_label)

    if any(p in t for p in ["como estas", "cómo estás", "como andas", "cómo andas", "todo bien"]):
        return random.choice([
            f"{pref}Todo en orden por el Nodo Buin, jefa, con los sistemas al día. ¿Y tú cómo vas?",
            f"{pref}Bien por acá, jefa, listo para lo que necesites. ¿En qué te ayudo?",
        ])

    recuerdos = leer_recuerdos(5)
    pista_mem = f" (Tengo en memoria: {', '.join(recuerdos[-2:])}.)" if recuerdos else ""
    return (
        f"{pref}Entendido, jefa: sobre **{raw}**{pista_mem}, puedo ayudarte en temas de ciencia, biología, "
        f"historia, matemática, física y química, hacer cálculos, revisar divisas o el clima de Buin, "
        f"buscar noticias o guardar datos con *'recuerda ...'*."
    )


def limpiar_texto_para_voz(texto: str) -> str:
    limpio = re.sub(r"^\[[^\]]+\]\s*", "", texto or "")
    limpio = re.sub(r"\[[^\]]+\]\([^)]+\)", " enlace ", limpio)
    limpio = re.sub(r"https?://\S+", " enlace ", limpio)
    limpio = re.sub(r"[*_`#>\[\]|]+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:750]


def programar_voz(texto: str):
    limpio = limpiar_texto_para_voz(texto)
    if limpio:
        st.session_state["ultima_respuesta_voz"] = limpio
    if st.session_state.get("voz_activa", True) and limpio:
        code = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
        perfil = PERFILES_VOZ.get(st.session_state.get("nucleo", "JARVIS"), {"rate": 1.0, "pitch": 0.92})
        st.session_state["pendiente_voz"] = {
            "texto": limpio,
            "idioma": code,
            "rate": perfil["rate"],
            "pitch": perfil["pitch"],
        }


def repetir_ultima_voz():
    limpio = st.session_state.get("ultima_respuesta_voz", "").strip()
    if limpio:
        code = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
        perfil = PERFILES_VOZ.get(st.session_state.get("nucleo", "JARVIS"), {"rate": 1.0, "pitch": 0.92})
        st.session_state["pendiente_voz"] = {
            "texto": limpio,
            "idioma": code,
            "rate": perfil["rate"],
            "pitch": perfil["pitch"],
        }


def reproducir_voz_pendiente():
    pendiente = st.session_state.get("pendiente_voz")
    if not pendiente:
        return
    st.session_state["pendiente_voz"] = None
    txt_json = json.dumps(pendiente["texto"])
    lang = pendiente["idioma"]
    rate_val = float(pendiente.get("rate", 1.0))
    pitch_val = float(pendiente.get("pitch", 0.92))
    lang_prefix = lang.split("-")[0]
    js_voz = "\n".join([
        "<script>(function(){try{if(!('speechSynthesis' in window))return;",
        "window.speechSynthesis.cancel();",
        "function elegirVoz(voices){",
        "if(!voices||!voices.length)return null;",
        f"const exactas=voices.filter(v=>new RegExp('^{lang}','i').test(v.lang||''));",
        f"const familia=voices.filter(v=>new RegExp('^{lang_prefix}(-|_|$)','i').test(v.lang||''));",
        "const pool=exactas.length?exactas:(familia.length?familia:voices);",
        "return pool.find(v=>/jorge|diego|carlos|enrique|pablo|mateo|alonso|raul|daniel|david|thomas|pierre|lucas|marco|male|hombre|man/i.test(v.name||''))||pool[0]||voices[0];}",
        "function hablar(){",
        "window.speechSynthesis.cancel();",
        f"const u=new SpeechSynthesisUtterance({txt_json});",
        f"u.lang={json.dumps(lang)};u.rate={rate_val};u.pitch={pitch_val};",
        "const v=elegirVoz(window.speechSynthesis.getVoices());if(v)u.voice=v;",
        "window.speechSynthesis.speak(u);}",
        "if(window.speechSynthesis.getVoices().length){hablar();}",
        "else{window.speechSynthesis.onvoiceschanged=function(){window.speechSynthesis.onvoiceschanged=null;hablar();};",
        "setTimeout(hablar,150);}",
        "}catch(e){}})();</script>",
    ])
    try:
        components.html(js_voz, height=1)
    except Exception:
        pass


def transcribir_audio_con_groq(archivo_audio, etiquetar_hablantes=False) -> str:
    if cliente_groq is None or archivo_audio is None:
        return ""
    try:
        raw_bytes = archivo_audio.getvalue()
        nombre = getattr(archivo_audio, "name", "nota_voz.wav")
        tr = cliente_groq.audio.transcriptions.create(
            file=(nombre, raw_bytes),
            model="whisper-large-v3",
            response_format="text",
        )
        texto = (tr if isinstance(tr, str) else getattr(tr, "text", "") or "").strip()
        if not texto:
            return ""
        if etiquetar_hablantes:
            sys_fmt = (
                "Formatea esta transcripción como nota clara. Si hay distintos turnos o hablantes, "
                "etiquétalos como [Hablante 1] / [Hablante 2] o [Jefa] cuando sea evidente, "
                "sin inventar nombres ni alterar el sentido."
            )
            resp = cliente_groq.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": sys_fmt},
                    {"role": "user", "content": texto},
                ],
                temperature=0.3,
                max_tokens=500,
            )
            formateado = (resp.choices[0].message.content or "").strip()
            return formateado or texto
        return texto
    except Exception:
        return ""


def renderizar_microfono_voz(color_main: str, color_acc: str, btn_text: str):
    lang_mic = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
    js_mic = "\n".join([
        '<div style="display:flex;align-items:center;gap:8px;margin:4px 0 6px 0;flex-wrap:wrap;">',
        f'<button id="btn-mic-jarvis" type="button" style="background:{color_main};color:{btn_text};',
        f'border:1.5px solid {color_acc};border-radius:6px;padding:6px 12px;font-family:monospace;',
        'font-weight:bold;font-size:0.78rem;cursor:pointer;">🎤 Hablar por Voz</button>',
        f'<span id="estado-mic-jarvis" style="color:{color_acc};font-family:monospace;',
        f'font-size:0.75rem;opacity:0.92;">Micrófono listo ({lang_mic})</span></div>',
        "<script>(function(){try{",
        'const btn=document.getElementById("btn-mic-jarvis");',
        'const stEl=document.getElementById("estado-mic-jarvis");',
        "if(!btn||!stEl)return;",
        "const SR=window.SpeechRecognition||window.webkitSpeechRecognition;",
        'if(!SR){stEl.textContent="Dictado no soportado en este navegador";return;}',
        "btn.onclick=function(){try{",
        "const rec=new SR();",
        f"rec.lang={json.dumps(lang_mic)};",
        "rec.interimResults=false;rec.maxAlternatives=1;",
        'stEl.textContent="Escuchando, jefa...";',
        "rec.onresult=function(ev){",
        "const r0=ev.results&&ev.results[0]&&ev.results[0][0];",
        'const dicho=(r0&&r0.transcript)||"";',
        'stEl.textContent=dicho?("Escuchado: "+dicho):"No se captó audio";',
        "if(!dicho)return;const doc=window.parent.document;",
        'const sel=\'textarea[data-testid="stChatInputTextArea"],input[data-testid="stChatInputTextArea"],textarea\';',
        "let target=null;doc.querySelectorAll(sel).forEach(el=>{if(el.offsetParent!==null)target=el;});",
        "if(target){",
        'const pA=window.HTMLTextAreaElement.prototype,pB=window.HTMLInputElement.prototype;',
        'const setter=Object.getOwnPropertyDescriptor(pA,"value")||Object.getOwnPropertyDescriptor(pB,"value");',
        "if(setter&&setter.set)setter.set.call(target,dicho);else target.value=dicho;",
        'target.dispatchEvent(new Event("input",{bubbles:true}));',
        'target.dispatchEvent(new Event("change",{bubbles:true}));',
        "setTimeout(()=>{",
        'const sendBtn=doc.querySelector(\'button[data-testid="stChatInputSubmitButton"]\');',
        "if(sendBtn)sendBtn.click();},180);}};",
        'rec.onerror=function(){stEl.textContent="Sin acceso al micrófono";};',
        f'rec.onend=function(){{if(stEl.textContent==="Escuchando, jefa...")stEl.textContent="Micrófono listo ({lang_mic})";}};',
        "rec.start();}catch(e){stEl.textContent='No se pudo iniciar el micrófono';}};",
        "}catch(e){}})();</script>",
    ])
    col_b1, col_b2, col_b3, col_b4 = st.columns([2.2, 1.1, 1.3, 1.2])
    with col_b1:
        try:
            components.html(js_mic, height=42)
        except Exception:
            pass
    with col_b2:
        if st.button("🔁 Repetir Voz", key="btn_repetir_voz", use_container_width=True):
            repetir_ultima_voz()
            st.rerun()
    with col_b3:
        if st.button("📝 Nota / Audio", key="btn_nota_voz_toggle", use_container_width=True):
            st.session_state["panel_nota_voz"] = not st.session_state.get("panel_nota_voz", False)
            st.rerun()
    with col_b4:
        if st.button("⚡ Resumen Buin", key="btn_resumen_rapido", use_container_width=True):
            res = construir_resumen_buin(st.session_state.nucleo)
            st.session_state.chat.append({"role": "assistant", "content": res})
            programar_voz(res)
            st.rerun()

    if st.session_state.get("panel_nota_voz", False):
        with st.container(border=True):
            st.markdown("**📝 Nota de Voz / Transcripción Rápida**")
            etiquetar_hab = st.checkbox("Etiquetar turnos/hablantes al transcribir audio", value=True, key="chk_hablantes_nv")
            audio_nota = st.file_uploader("Sube un archivo de audio:", type=["wav", "mp3", "m4a", "ogg", "webm"], key="up_audio_nv")
            if audio_nota is not None:
                if st.button("🎙️ Transcribir Audio", key="btn_tr_nv"):
                    if cliente_groq is None:
                        st.warning("Configura GROQ_API_KEY para transcribir audios desde aquí.")
                    else:
                        txt_tr = transcribir_audio_con_groq(audio_nota, etiquetar_hablantes=etiquetar_hab)
                        if txt_tr:
                            st.session_state["borrador_nota_voz"] = txt_tr
                            st.rerun()
                        else:
                            st.warning("No se pudo transcribir el audio.")
            texto_nv = st.text_area(
                "Texto de la nota:",
                value=st.session_state.get("borrador_nota_voz", ""),
                height=80,
                placeholder="Escribe o pega aquí una nota...",
                key="txt_nv",
            )
            cnv1, cnv2 = st.columns(2)
            if cnv1.button("💾 Guardar Nota", key="btn_save_nv", use_container_width=True):
                if (texto_nv or "").strip():
                    st.session_state["notas"].append(f"[Voz/Nota] {texto_nv.strip()}")
                    st.session_state["borrador_nota_voz"] = ""
                    st.session_state["panel_nota_voz"] = False
                    registrar_evento("Nota de voz guardada")
                    st.rerun()
            if cnv2.button("✖️ Cerrar", key="btn_close_nv", use_container_width=True):
                st.session_state["panel_nota_voz"] = False
                st.rerun()


def renderizar_globo_orbital(capa_actual: str, color_main: str, color_acc: str, bg_color: str):
    html_globo = "\n".join([
        f'<div style="border-left:3px solid {color_main};border-right:3px solid {color_acc};border-top:1px solid {color_main}88;border-bottom:1px solid {color_acc}88;background:{bg_color};border-radius:6px;padding:6px;font-family:monospace;color:{color_main};text-align:center;">',
        '<canvas id="holo-globe-canvas" width="240" height="100" style="width:100%;height:100px;border-radius:4px;display:block;"></canvas>',
        f'<div style="font-size:0.65rem;margin-top:4px;color:{color_main};font-weight:bold;">ORBITAL LINK • {capa_actual}</div>',
        f'<div style="font-size:0.59rem;color:{color_acc};opacity:0.95;">TELEMETRÍA • -33.73°S, -70.74°W</div>',
        "</div>",
        "<script>(function(){try{",
        'const c=document.getElementById("holo-globe-canvas");',
        "if(!c)return;const ctx=c.getContext('2d');",
        f"const mainColor={json.dumps(color_main)};const accColor={json.dumps(color_acc)};const bgCol={json.dumps(bg_color)};",
        "let ang=0;",
        "function step(){ang+=0.04;ctx.fillStyle=bgCol;ctx.fillRect(0,0,c.width,c.height);",
        "const cx=c.width/2,cy=c.height/2,r=32;",
        "ctx.strokeStyle=mainColor+'88';ctx.lineWidth=1.1;",
        "ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.stroke();",
        "ctx.strokeStyle=accColor+'bb';",
        "ctx.beginPath();ctx.ellipse(cx,cy,r*Math.cos(ang*0.4)||5,r,0,0,Math.PI*2);ctx.stroke();",
        "ctx.strokeStyle=mainColor+'bb';",
        "ctx.beginPath();ctx.ellipse(cx,cy,r,r*0.35,0.25,0,Math.PI*2);ctx.stroke();",
        "const ox=cx+Math.cos(ang)*(r+11);const oy=cy+Math.sin(ang)*10;",
        "ctx.fillStyle=accColor;ctx.beginPath();ctx.arc(ox,oy,3.2,0,Math.PI*2);ctx.fill();",
        "ctx.fillStyle=mainColor;ctx.font='9px monospace';",
        "ctx.fillText('BUIN -33.73°S',6,11);",
        "ctx.fillStyle=accColor;ctx.fillText('SAT-07 [LOCK]',c.width-76,c.height-6);}",
        "if(window.__iaGloboTimer)clearInterval(window.__iaGloboTimer);",
        "window.__iaGloboTimer=setInterval(step,70);step();",
        "}catch(e){}})();</script>",
    ])
    try:
        components.html(html_globo, height=158)
    except Exception:
        pass


def renderizar_camara_nocturna(modo_camara: str, color_tema: str, color_acc: str, bg_color: str):
    es_ir = "INFRARROJO" in modo_camara
    color_main = color_acc if es_ir else color_tema
    filtro_css = (
        "grayscale(100%) contrast(155%) brightness(115%) sepia(100%) hue-rotate(155deg) saturate(320%)"
        if es_ir
        else "grayscale(100%) contrast(150%) brightness(120%) sepia(100%) hue-rotate(68deg) saturate(350%)"
    )
    html_cam = "\n".join([
        f'<div style="border-left:3px solid {color_main};border-right:3px solid {color_acc};border-top:1px solid {color_main}88;border-bottom:1px solid {color_acc}88;background:{bg_color};border-radius:6px;padding:6px;font-family:monospace;color:{color_main};">',
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:4px;font-size:0.70rem;font-weight:bold;margin-bottom:4px;">',
        f'<span style="color:{color_main};">● CAM-01 // BUIN</span>',
        f'<button id="btn-cam-real" type="button" style="background:{color_main};color:{bg_color};border:1px solid {color_acc};border-radius:4px;padding:2px 6px;font-family:monospace;font-size:0.65rem;font-weight:bold;cursor:pointer;">Activar Cámara</button>',
        "</div>",
        '<video id="cam-real-video" autoplay playsinline muted style="display:none;"></video>',
        f'<canvas id="cam-nocturna-canvas" width="240" height="125" style="width:100%;height:125px;border-radius:4px;border:1px solid {color_main}66;background:{bg_color};"></canvas>',
        f'<div id="estado-cam-jarvis" style="font-size:0.66rem;color:{color_acc};opacity:0.95;margin-top:3px;">Modo simulado listo • Pulsa "Activar Cámara"</div>',
        "</div>",
        "<script>(function(){try{",
        'const c=document.getElementById("cam-nocturna-canvas");',
        'const v=document.getElementById("cam-real-video");',
        'const btn=document.getElementById("btn-cam-real");',
        'const stEl=document.getElementById("estado-cam-jarvis");',
        "if(!c)return;const ctx=c.getContext('2d');",
        f"const mainColor={json.dumps(color_main)};const accColor={json.dumps(color_acc)};const bgCol={json.dumps(bg_color)};const filtro={json.dumps(filtro_css)};",
        "let scanY=0,t=0,camActiva=false;",
        "async function iniciarCamara(){try{",
        "if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){",
        'if(stEl)stEl.textContent="Cámara no soportada • Simulado";return;}',
        "if(window.__iaCamStream){window.__iaCamStream.getTracks().forEach(tr=>tr.stop());}",
        'const stream=await navigator.mediaDevices.getUserMedia({video:{facingMode:"environment"},audio:false});',
        "window.__iaCamStream=stream;if(v){v.srcObject=stream;await v.play();}",
        'camActiva=true;if(stEl)stEl.textContent="Cámara real activa con filtro nocturno";}',
        'catch(e){camActiva=false;if(stEl)stEl.textContent="Permiso denegado o sin HTTPS • Simulado";}}',
        "if(btn)btn.onclick=iniciarCamara;",
        "function draw(){t+=0.05;ctx.save();",
        'if(camActiva&&v&&v.readyState>=2){ctx.filter=filtro;ctx.drawImage(v,0,0,c.width,c.height);ctx.filter="none";}',
        'else{ctx.fillStyle=bgCol;ctx.fillRect(0,0,c.width,c.height);',
        'ctx.strokeStyle=mainColor+"33";ctx.lineWidth=1;',
        "for(let x=0;x<c.width;x+=24){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,c.height);ctx.stroke();}",
        "for(let y=0;y<c.height;y+=22){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(c.width,y);ctx.stroke();}",
        'ctx.fillStyle=mainColor+"38";ctx.fillRect(18,72,48,32);ctx.fillRect(160,64,60,40);',
        "ctx.beginPath();ctx.arc(120+Math.sin(t)*14,58+Math.cos(t*1.3)*6,7,0,Math.PI*2);",
        "ctx.strokeStyle=accColor;ctx.stroke();}",
        'scanY=(scanY+2.2)%c.height;ctx.strokeStyle=accColor+"cc";ctx.beginPath();',
        "ctx.moveTo(0,scanY);ctx.lineTo(c.width,scanY);ctx.stroke();",
        'ctx.fillStyle=mainColor;ctx.font="bold 10px monospace";',
        'ctx.fillText(camActiva?"LIVE CAM [●] NIGHT-OPTIC":"SIM [●] IR-GAIN: +24dB",8,14);',
        'ctx.fillStyle=accColor;ctx.fillText("SECTOR BUIN SUR",8,c.height-8);ctx.restore();}',
        "if(window.__iaCamTimer)clearInterval(window.__iaCamTimer);",
        "window.__iaCamTimer=setInterval(draw,80);draw();",
        "}catch(e){}})();</script>",
    ])
    try:
        components.html(html_cam, height=184)
    except Exception:
        pass


def convertir_imagen_a_jpg(archivo_subido) -> bytes:
    if not PIL_AVAILABLE or archivo_subido is None:
        return b""
    try:
        im = Image.open(archivo_subido)
        if im.mode in ("RGBA", "P", "LA"):
            fondo = Image.new("RGB", im.size, (5, 13, 18))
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


def construir_logo_svg(color_primario: str, color_acento: str, size: int = 58) -> str:
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="40" cy="40" r="35" fill="none" stroke="{color_primario}" stroke-width="2" stroke-dasharray="6 4"/>'
        f'<circle cx="40" cy="40" r="27" fill="none" stroke="{color_acento}" stroke-width="1.6"/>'
        f'<polygon points="20,27 60,27 40,62" fill="none" stroke="{color_primario}" stroke-width="3" stroke-linejoin="round"/>'
        f'<polygon points="27,31 53,31 40,54" fill="{color_primario}" opacity="0.24"/>'
        f'<circle cx="40" cy="37" r="4.5" fill="{color_acento}"/>'
        f'</svg>'
    )


def renderizar_cabecera_segundero(nucleo: str, color_primario: str, color_acento: str, bg_color: str):
    ahora = hora_chile()
    logo_svg = construir_logo_svg(color_primario, color_acento, size=62)
    nombre_n = etiqueta_nucleo(nucleo)
    html_cabecera = "\n".join([
        f'<div style="display:flex;align-items:center;justify-content:space-between;gap:12px;flex-wrap:wrap;',
        f'background:{bg_color};border-left:5px solid {color_primario};border-right:5px solid {color_acento};',
        f'border-radius:10px;padding:12px 18px 12px 16px;margin-bottom:8px;font-family:monospace;box-sizing:border-box;">',
        f'<div style="display:flex;align-items:center;gap:12px;min-width:0;flex:1 1 320px;">',
        f'{logo_svg}',
        f'<div style="min-width:0;">',
        f'<div style="font-size:1.2rem;letter-spacing:1px;color:{color_primario};font-weight:900;line-height:1.2;white-space:nowrap;">IA AUTÓNOMO • {nombre_n}</div>',
        f'<div style="font-size:0.78rem;color:{color_acento};margin-top:3px;letter-spacing:1px;">BUIN, CHILE</div>',
        f'</div></div>',
        f'<div style="text-align:right;flex:0 0 auto;padding-right:4px;">',
        f'<div id="segundero-buin" style="font-size:1.12rem;font-weight:bold;color:{color_primario};letter-spacing:0.8px;white-space:nowrap;">',
        f'{ahora.strftime("%d/%m/%Y %H:%M:%S")}</div>',
        f'<div style="font-size:0.68rem;color:{color_acento};letter-spacing:0.6px;">SEGUNDERO ACTIVO</div>',
        f'</div></div>',
        "<script>(function(){try{",
        'const el=document.getElementById("segundero-buin");',
        "if(!el)return;",
        "function pad(n){return String(n).padStart(2,'0');}",
        "function tick(){",
        "const now=new Date();",
        "const utcMs=now.getTime()+(now.getTimezoneOffset()*60000);",
        "const cl=new Date(utcMs-(3*3600000));",
        "el.textContent=pad(cl.getDate())+'/'+pad(cl.getMonth()+1)+'/'+cl.getFullYear()+' '+pad(cl.getHours())+':'+pad(cl.getMinutes())+':'+pad(cl.getSeconds());",
        "}",
        "if(window.__iaAutonomoSegTimer)clearInterval(window.__iaAutonomoSegTimer);",
        "tick();",
        "window.__iaAutonomoSegTimer=setInterval(tick,1000);",
        "}catch(e){}})();</script>",
    ])
    try:
        components.html(html_cabecera, height=102)
    except Exception:
        st.markdown(
            f'<div class="cabecera-fallback">{logo_svg} <span style="font-size:1.2rem;font-weight:900;">IA AUTÓNOMO • {nombre_n}</span> • {ahora.strftime("%d/%m/%Y %H:%M:%S")}</div>',
            unsafe_allow_html=True,
        )


def construir_reporte_txt(ind: dict, cl: dict) -> str:
    misiones = obtener_misiones()
    recuerdos = leer_recuerdos(20)
    notas = st.session_state.get("notas", [])
    lineas = [
        f"REPORTE IA AUTONOMO // NUCLEO {etiqueta_nucleo(st.session_state.nucleo)}",
        f"NODO: BUIN, CHILE ({BUIN_LAT}, {BUIN_LON})",
        f"FECHA/HORA: {hora_chile().strftime('%d/%m/%Y %H:%M:%S')}",
        f"DOLAR: {fmt_clp(ind['dolar'])} | EURO: {fmt_clp(ind['euro'])} | UF: {fmt_clp(ind['uf'])}",
        f"CLIMA BUIN: {cl.get('temp_c', 'N/D')} C - {cl.get('condicion', 'N/D')}",
        "",
        "MISIONES:",
    ]
    lineas.extend([f"- #{mid}: {tarea} [{estado}]" for mid, tarea, estado in misiones] or ["- Ninguna"])
    lineas.append("\nNOTAS:")
    lineas.extend([f"- {n}" for n in notas] or ["- Ninguna"])
    lineas.append("\nMEMORIA:")
    lineas.extend([f"- {r}" for r in recuerdos] or ["- Ninguna"])
    return "\n".join(lineas)


def generar_pdf_bytes(texto: str) -> bytes:
    def esc(s: str) -> str:
        s_lat = s.encode("latin-1", "replace").decode("latin-1")
        return s_lat.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    lineas = []
    for ln in (texto or "REPORTE IA AUTONOMO").splitlines():
        if len(ln) <= 84:
            lineas.append(ln)
        else:
            for i in range(0, len(ln), 84):
                lineas.append(ln[i:i + 84])
    lineas = lineas[:48]

    ops = ["BT", "/F1 10 Tf", "40 755 Td", "14 TL"]
    for idx, ln in enumerate(lineas):
        ops.append(f"({esc(ln)}) Tj" if idx == 0 else f"T* ({esc(ln)}) Tj")
    ops.append("ET")
    stream = "\n".join(ops).encode("latin-1")

    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1") + stream + b"\nendstream\nendobj\n",
    ]
    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objs:
        offsets.append(buf.tell())
        buf.write(obj)
    xref = buf.tell()
    buf.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.write(f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("latin-1"))
    return buf.getvalue()


tema_cfg = TEMAS.get(st.session_state.tema, TEMAS["ESMERALDA TÁCTICO"])
C_PRI = tema_cfg["primary"]
C_ACC = tema_cfg["accent"]
C_BG = tema_cfg["bg"]
C_CARD = tema_cfg["card"]
C_BTXT = tema_cfg["btn_text"]

st.markdown(
    f"""
    <style>
    .stApp {{
        background-color: {C_BG};
        color: {C_PRI};
        font-family: monospace;
    }}
    section[data-testid="stSidebar"] {{
        border-right: 3px solid {C_PRI};
    }}
    section[data-testid="stSidebar"] .stButton > button,
    .main .stButton > button {{
        border: 1px solid {C_PRI} !important;
        background-color: {C_CARD} !important;
        color: {C_PRI} !important;
        font-weight: 700 !important;
        border-radius: 8px !important;
    }}
    section[data-testid="stSidebar"] .stButton > button:hover,
    .main .stButton > button:hover {{
        background-color: {C_PRI} !important;
        color: {C_BTXT} !important;
    }}
    /* Color de los 3 selectores superiores y menús desplegables */
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[data-baseweb="select"] > div {{
        background-color: {C_CARD} !important;
        border: 1px solid {C_PRI} !important;
        border-left: 4px solid {C_PRI} !important;
        border-right: 4px solid {C_ACC} !important;
        border-radius: 8px !important;
        color: {C_PRI} !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[data-baseweb="select"] span,
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] div[data-baseweb="select"] div,
    section[data-testid="stSidebar"] div[data-testid="stSelectbox"] svg {{
        color: {C_PRI} !important;
        fill: {C_PRI} !important;
        font-weight: 700 !important;
    }}
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[role="listbox"] {{
        background-color: {C_BG} !important;
        border: 1px solid {C_PRI} !important;
        border-radius: 8px !important;
    }}
    ul[role="listbox"] li[role="option"] {{
        background-color: {C_BG} !important;
        color: {C_PRI} !important;
        font-family: monospace !important;
        font-weight: 600 !important;
    }}
    ul[role="listbox"] li[role="option"]:hover,
    ul[role="listbox"] li[role="option"][aria-selected="true"] {{
        background-color: {C_CARD} !important;
        color: {C_ACC} !important;
        border-left: 3px solid {C_PRI} !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stExpander"] {{
        border-left: 4px solid {C_PRI} !important;
        border-right: 4px solid {C_ACC} !important;
        border-top: 1px solid {C_PRI}77 !important;
        border-bottom: 1px solid {C_ACC}77 !important;
        background-color: {C_CARD} !important;
        border-radius: 8px !important;
        margin-bottom: 8px !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stExpander"] summary,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] summary span,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] summary p {{
        color: {C_PRI} !important;
        font-weight: 700 !important;
    }}
    section[data-testid="stSidebar"] label,
    section[data-testid="stSidebar"] label p {{
        color: {C_ACC} !important;
        font-weight: 600 !important;
    }}
    div[data-testid="stChatMessage"] {{
        background-color: {C_CARD} !important;
        border-left: 4px solid {C_PRI} !important;
        border-right: 4px solid {C_ACC} !important;
        border-top: 1px solid {C_PRI}44 !important;
        border-bottom: 1px solid {C_ACC}44 !important;
        border-radius: 10px !important;
        padding: 10px 14px !important;
        margin-bottom: 8px !important;
    }}
    div[data-testid="stChatMessage"] p,
    div[data-testid="stChatMessage"] li,
    div[data-testid="stChatMessage"] span,
    div[data-testid="stChatMessage"] strong,
    div[data-testid="stChatMessage"] a {{
        color: {C_PRI} !important;
    }}
    div[data-testid="stChatInput"] > div,
    div[data-testid="stChatInput"] textarea {{
        background-color: {C_BG} !important;
        color: {C_PRI} !important;
        border-color: {C_PRI} !important;
    }}
    div[data-testid="stChatInput"] textarea::placeholder {{
        color: {C_ACC} !important;
        opacity: 0.78 !important;
    }}
    div[data-testid="stChatInput"] button {{
        background-color: {C_PRI} !important;
        color: {C_BTXT} !important;
        border-radius: 8px !important;
    }}
    .login-box {{
        max-width: 460px;
        margin: 24px auto 14px auto;
        text-align: center;
        border-left: 4px solid {C_PRI};
        border-right: 4px solid {C_ACC};
        border-top: 1px solid {C_PRI}55;
        border-bottom: 1px solid {C_ACC}55;
        background: {C_CARD};
        padding: 18px 20px;
        border-radius: 10px;
    }}
    .login-logo {{
        display: flex;
        justify-content: center;
        margin-bottom: 8px;
    }}
    div[data-testid="stForm"] {{
        max-width: 460px !important;
        margin: 0 auto !important;
        text-align: center !important;
    }}
    div[data-testid="stForm"] label,
    div[data-testid="stForm"] label p {{
        text-align: center !important;
        width: 100% !important;
        color: {C_ACC} !important;
    }}
    div[data-testid="stForm"] input {{
        text-align: center !important;
    }}
    .main .block-container {{
        border-left: 3px solid {C_PRI};
        border-right: 3px solid {C_ACC};
        border-radius: 10px;
    }}
    .econ-box {{
        border-left: 4px solid {C_PRI};
        border-right: 4px solid {C_ACC};
        border-top: 1px solid {C_PRI}55;
        border-bottom: 1px solid {C_ACC}55;
        background: {C_CARD};
        border-radius: 8px;
        padding: 8px 12px;
        margin-bottom: 8px;
    }}
    .econ-tag {{
        float: right;
        font-size: 0.65rem;
        color: {C_ACC} !important;
        font-weight: 700;
    }}
    .logo-sidebar {{
        display: flex;
        justify-content: center;
        align-items: center;
        padding: 6px 0 10px 0;
    }}
    .link-btn {{
        display: block;
        text-align: center;
        background: {C_CARD};
        border: 1px solid {C_PRI};
        border-left: 4px solid {C_PRI};
        border-right: 4px solid {C_ACC};
        color: {C_PRI} !important;
        font-weight: bold;
        padding: 6px 10px;
        border-radius: 6px;
        margin: 5px 0;
        text-decoration: none;
        font-size: 0.78rem;
    }}
    .link-btn:hover {{
        background: {C_PRI};
        color: {C_BTXT} !important;
    }}
    .cabecera-fallback {{
        display: flex;
        align-items: center;
        gap: 10px;
        border-left: 4px solid {C_PRI};
        border-right: 4px solid {C_ACC};
        padding: 8px 12px;
        border-radius: 8px;
        margin-bottom: 10px;
    }}
    .econ-box, .econ-box small, .econ-box b {{
        color: {C_PRI} !important;
    }}
    .mod-item {{
        border-left: 3px solid {C_ACC};
        background: {C_CARD};
        color: {C_PRI} !important;
        padding: 5px 8px;
        border-radius: 6px;
        margin: 4px 0;
        font-size: 0.78rem;
        word-break: break-word;
    }}
    .mod-item a, .mod-item strong, .mod-item em {{
        color: {C_ACC} !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] p,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] li,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] span,
    section[data-testid="stSidebar"] div[data-testid="stExpander"] div[data-testid="stExpanderDetails"] a {{
        color: {C_PRI} !important;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)

if not st.session_state.autorizado:
    st.markdown(
        f'<div class="login-box">'
        f'<div class="login-logo">{construir_logo_svg(C_PRI, C_ACC, size=56)}</div>'
        f'<div style="font-size:1.3rem;font-weight:900;color:{C_PRI};">IA AUTÓNOMO • J.A.R.V.I.S.</div>'
        f'<div style="color:{C_ACC};font-size:0.82rem;margin-top:4px;">ACCESO RESTRINGIDO</div>'
        f'</div>',
        unsafe_allow_html=True,
    )
    _, col_mid, _ = st.columns([1, 2, 1])
    with col_mid:
        with st.form("login_pin"):
            pin = st.text_input("PIN Secreto", type="password", placeholder="••••")
            if st.form_submit_button("Desbloquear Sistema", use_container_width=True):
                if pin.strip() == PIN_SECRETO:
                    st.session_state.autorizado = True
                    ini = protocolo_presentacion(st.session_state.nucleo, st.session_state.idioma)
                    st.session_state.chat = [{"role": "assistant", "content": ini}]
                    registrar_evento("Sistema desbloqueado")
                    programar_voz(ini)
                    st.rerun()
                else:
                    st.error("PIN incorrecto.")
    reproducir_voz_pendiente()
else:
    indicadores = obtener_indicadores()
    clima = obtener_clima()

    with st.sidebar:
        st.markdown(
            f'<div class="logo-sidebar">{construir_logo_svg(C_PRI, C_ACC, size=68)}</div>',
            unsafe_allow_html=True,
        )
        if st.button("🧹 Limpiar Chat", use_container_width=True):
            st.session_state.chat = [
                {"role": "assistant", "content": protocolo_presentacion(st.session_state.nucleo, st.session_state.idioma)}
            ]
            st.session_state.pendiente_voz = None
            registrar_evento("Chat limpiado")
            st.rerun()

        if st.button("🔒 Bloquear", use_container_width=True):
            st.session_state.autorizado = False
            registrar_evento("Sistema bloqueado")
            st.rerun()

        st.session_state.voz_activa = st.checkbox(
            "🔊 Voz activa",
            value=bool(st.session_state.voz_activa),
        )

        nuevo_nucleo = st.selectbox(
            "Núcleo activo",
            NUCLEOS,
            index=NUCLEOS.index(st.session_state.nucleo) if st.session_state.nucleo in NUCLEOS else 0,
        )
        if nuevo_nucleo != st.session_state.nucleo:
            st.session_state.nucleo = nuevo_nucleo
            sal = protocolo_presentacion(nuevo_nucleo, st.session_state.idioma)
            st.session_state.chat.append({"role": "assistant", "content": sal})
            registrar_evento(f"Núcleo: {nuevo_nucleo}")
            programar_voz(sal)
            st.rerun()

        nuevo_idioma = st.selectbox(
            "Idioma",
            list(IDIOMAS.keys()),
            index=list(IDIOMAS.keys()).index(st.session_state.idioma) if st.session_state.idioma in IDIOMAS else 0,
        )
        if nuevo_idioma != st.session_state.idioma:
            st.session_state.idioma = nuevo_idioma
            registrar_evento(f"Idioma: {nuevo_idioma}")
            st.rerun()

        nuevo_tema = st.selectbox(
            "Tema visual",
            list(TEMAS.keys()),
            index=list(TEMAS.keys()).index(st.session_state.tema) if st.session_state.tema in TEMAS else 0,
        )
        if nuevo_tema != st.session_state.tema:
            st.session_state.tema = nuevo_tema
            registrar_evento(f"Tema: {nuevo_tema}")
            st.rerun()

        with st.expander("🌐 Globo Orbital Buin"):
            renderizar_globo_orbital(st.session_state.capa_radar, color_main=C_PRI, color_acc=C_ACC, bg_color=C_BG)

        with st.expander("🛰️ Radar y Capas"):
            capas = ["SATELITAL // BUIN", "METEOROLOGÍA // OPEN-METEO", "FINANZAS // MINDICADOR"]
            capa_sel = st.selectbox(
                "Capa activa",
                capas,
                index=capas.index(st.session_state.capa_radar) if st.session_state.capa_radar in capas else 0,
            )
            if capa_sel != st.session_state.capa_radar:
                st.session_state.capa_radar = capa_sel
                registrar_evento(f"Capa: {capa_sel}")
                st.rerun()
            st.markdown(
                '<a class="link-btn" href="https://osirisai.live/" target="_blank">🌐 osirisai.live</a>'
                '<a class="link-btn" href="https://finviz.com/" target="_blank">📈 Finviz</a>'
                '<a class="link-btn" href="https://www.nasdaq.com/" target="_blank">📊 Nasdaq</a>'
                '<a class="link-btn" href="https://mindicador.cl/" target="_blank">🇨🇱 Mindicador</a>',
                unsafe_allow_html=True,
            )

        with st.expander("🌙 Cámara Nocturna"):
            modos_cam = ["VISIÓN NOCTURNA", "INFRARROJO TÁCTICO"]
            cam_sel = st.selectbox(
                "Modo visor",
                modos_cam,
                index=modos_cam.index(st.session_state.modo_camara) if st.session_state.modo_camara in modos_cam else 0,
            )
            if cam_sel != st.session_state.modo_camara:
                st.session_state.modo_camara = cam_sel
                st.rerun()
            renderizar_camara_nocturna(st.session_state.modo_camara, color_tema=C_PRI, color_acc=C_ACC, bg_color=C_BG)

        with st.expander("💱 Conversor CLP / Divisas"):
            monto = st.number_input("Monto", min_value=0.0, value=100.0, step=10.0)
            par = st.selectbox("Par", ["USD → CLP", "EUR → CLP", "UF → CLP", "CLP → USD", "CLP → UF"])
            if par == "USD → CLP":
                st.write(f"**Resultado:** {fmt_clp(monto * indicadores['dolar'])}")
            elif par == "EUR → CLP":
                st.write(f"**Resultado:** {fmt_clp(monto * indicadores['euro'])}")
            elif par == "UF → CLP":
                st.write(f"**Resultado:** {fmt_clp(monto * indicadores['uf'])}")
            elif par == "CLP → USD":
                st.write(f"**Resultado:** US$ {(monto / indicadores['dolar']) if indicadores['dolar'] else 0:,.2f}")
            else:
                st.write(f"**Resultado:** {(monto / indicadores['uf']) if indicadores['uf'] else 0:,.4f} UF")

        with st.expander("🧮 Calculadora Táctil"):
            ca1, ca2 = st.columns(2)
            num_a = ca1.number_input("Valor A", value=0.0, step=1.0, format="%.2f", key="calc_a")
            num_b = ca2.number_input("Valor B", value=0.0, step=1.0, format="%.2f", key="calc_b")
            op_calc = st.selectbox("Operación", ["+", "-", "×", "÷", "^"], key="calc_op")
            if st.button("⚡ Calcular", use_container_width=True, key="btn_calc_tactil"):
                if op_calc == "+":
                    res_c = num_a + num_b
                elif op_calc == "-":
                    res_c = num_a - num_b
                elif op_calc == "×":
                    res_c = num_a * num_b
                elif op_calc == "÷":
                    res_c = "Error: div/0" if num_b == 0 else num_a / num_b
                else:
                    res_c = num_a ** num_b
                st.write(f"**Resultado:** `{res_c}`")

        with st.expander("🎯 Misiones"):
            nueva_m = st.text_input("Nueva misión", placeholder="Ej. Revisar cierre")
            cm1, cm2 = st.columns(2)
            if cm1.button("➕ Añadir", use_container_width=True):
                agregar_mision(nueva_m)
                st.rerun()
            if cm2.button("🗑️ Borrar Todo", use_container_width=True):
                limpiar_misiones()
                st.rerun()
            for mid, tarea, estado in obtener_misiones():
                hecha = estado == "Completada"
                estilo_t = "text-decoration:line-through;opacity:0.75;" if hecha else ""
                mc1, mc2, mc3 = st.columns([5, 1.2, 1.2])
                mc1.markdown(
                    f'<div class="mod-item" style="{estilo_t}"><strong>#{mid}</strong> {tarea} <em>({estado})</em></div>',
                    unsafe_allow_html=True,
                )
                if mc2.button("✔", key=f"m_done_{mid}", use_container_width=True):
                    alternar_mision(mid)
                    st.rerun()
                if mc3.button("✕", key=f"m_del_{mid}", use_container_width=True):
                    eliminar_mision(mid)
                    st.rerun()

        with st.expander("📝 Notas Rápidas"):
            nota_in = st.text_input("Nota", placeholder="Escribe un apunte...")
            cn1, cn2 = st.columns(2)
            if cn1.button("💾 Guardar", use_container_width=True):
                if nota_in.strip():
                    st.session_state.notas.append(nota_in.strip())
                    registrar_evento(f"Nota: {nota_in.strip()}")
                    st.rerun()
            if cn2.button("🧹 Limpiar", use_container_width=True):
                st.session_state.notas = []
                st.rerun()
            for idx, n in enumerate(st.session_state.notas[-6:], 1):
                st.markdown(
                    f'<div class="mod-item"><strong>{idx}.</strong> {n}</div>',
                    unsafe_allow_html=True,
                )

        with st.expander("🧠 Memoria"):
            for r in leer_recuerdos(6):
                st.markdown(
                    f'<div class="mod-item">• {r}</div>',
                    unsafe_allow_html=True,
                )
            if st.button("🧹 Borrar Memoria", use_container_width=True):
                borrar_recuerdos()
                st.rerun()

        with st.expander("📰 Noticias"):
            q_news = st.text_input("Buscar tema", value="Chile tecnología", key="q_news_sb")
            if st.button("🔍 Buscar", use_container_width=True):
                st.session_state.noticias = obtener_noticias(q_news, limite=4)
            if not st.session_state.noticias:
                st.session_state.noticias = obtener_noticias("Chile tecnología", limite=4)
            for it in st.session_state.noticias[:4]:
                st.markdown(
                    f'<div class="mod-item"><a href="{it["link"]}" target="_blank" style="text-decoration:none;">• {it["titulo"]}</a></div>',
                    unsafe_allow_html=True,
                )

        with st.expander("⏰ Alertas y Recordatorios"):
            st.session_state.alerta_dolar = st.number_input("Alerta Dólar > (CLP)", min_value=0.0, value=float(st.session_state.alerta_dolar), step=5.0)
            st.session_state.alerta_uf = st.number_input("Alerta UF > (CLP)", min_value=0.0, value=float(st.session_state.alerta_uf), step=100.0)
            st.session_state.recordatorio_hora = st.text_input("Hora recordatorio (HH:MM)", value=st.session_state.recordatorio_hora, placeholder="18:30")
            st.session_state.recordatorio_msg = st.text_input("Aviso", value=st.session_state.recordatorio_msg, placeholder="Revisar cierre")

        with st.expander("📥 Exportar"):
            stamp = hora_chile().strftime("%Y%m%d_%H%M%S")
            rep = construir_reporte_txt(indicadores, clima)
            st.download_button("⬇️ Descargar TXT", data=rep.encode("utf-8"), file_name=f"ia_autonomo_{stamp}.txt", mime="text/plain", use_container_width=True)
            st.download_button("⬇️ Descargar PDF", data=generar_pdf_bytes(rep), file_name=f"ia_autonomo_{stamp}.pdf", mime="application/pdf", use_container_width=True)
            img_conv_up = st.file_uploader("Convertir imagen a JPG:", type=["png", "jpg", "jpeg", "webp"], key="up_jpg_sb")
            if img_conv_up is not None:
                jpg_bytes = convertir_imagen_a_jpg(img_conv_up)
                if jpg_bytes:
                    st.download_button("⬇️ Descargar JPG", data=jpg_bytes, file_name=f"ia_img_{stamp}.jpg", mime="image/jpeg", use_container_width=True)
            respaldo_json = json.dumps(
                {
                    "nodo": "Buin, Chile",
                    "nucleo": st.session_state.nucleo,
                    "idioma": st.session_state.idioma,
                    "tema": st.session_state.tema,
                    "indicadores": indicadores,
                    "clima": clima,
                    "misiones": obtener_misiones(),
                    "notas": st.session_state.notas,
                    "memoria": leer_recuerdos(50),
                },
                ensure_ascii=False,
                indent=2,
            ).encode("utf-8")
            st.download_button("⬇️ Respaldo JSON", data=respaldo_json, file_name=f"ia_backup_{stamp}.json", mime="application/json", use_container_width=True)

        with st.expander("📜 Bitácora"):
            for ev in reversed(st.session_state.bitacora[-8:]):
                st.caption(ev)

    renderizar_cabecera_segundero(st.session_state.nucleo, C_PRI, C_ACC, C_BG)

    estado_div = "RESPALDO" if indicadores.get("respaldo") else "LIVE"
    estado_cli = "LIVE" if clima.get("live") else "RESPALDO"
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(f'<div class="econ-box"><small>DÓLAR</small><span class="econ-tag">{estado_div}</span><br><b>{fmt_clp(indicadores["dolar"])}</b></div>', unsafe_allow_html=True)
    with c2:
        st.markdown(f'<div class="econ-box"><small>EURO</small><span class="econ-tag">{estado_div}</span><br><b>{fmt_clp(indicadores["euro"])}</b></div>', unsafe_allow_html=True)
    with c3:
        st.markdown(f'<div class="econ-box"><small>UF</small><span class="econ-tag">{estado_div}</span><br><b>{fmt_clp(indicadores["uf"])}</b></div>', unsafe_allow_html=True)
    with c4:
        t_lbl = f"{clima['temp_c']}°C • {clima['condicion']}" if clima.get("temp_c") is not None else clima["condicion"]
        st.markdown(f'<div class="econ-box"><small>CLIMA BUIN</small><span class="econ-tag">{estado_cli}</span><br><b>{t_lbl}</b></div>', unsafe_allow_html=True)

    if st.session_state.alerta_dolar > 0 and indicadores["dolar"] >= st.session_state.alerta_dolar:
        st.warning(f"⚠️ Alerta Dólar: {fmt_clp(indicadores['dolar'])} alcanzó el umbral de {fmt_clp(st.session_state.alerta_dolar)}.")
    if st.session_state.alerta_uf > 0 and indicadores["uf"] >= st.session_state.alerta_uf:
        st.warning(f"⚠️ Alerta UF: {fmt_clp(indicadores['uf'])} alcanzó el umbral de {fmt_clp(st.session_state.alerta_uf)}.")
    hm_now = hora_chile().strftime("%H:%M")
    if st.session_state.recordatorio_hora and st.session_state.recordatorio_hora == hm_now:
        st.info(f"⏰ Recordatorio ({hm_now}): {st.session_state.recordatorio_msg or 'Aviso programado en Buin'}")

    renderizar_microfono_voz(color_main=C_PRI, color_acc=C_ACC, btn_text=C_BTXT)

    if not st.session_state.chat:
        st.session_state.chat.append(
            {"role": "assistant", "content": protocolo_presentacion(st.session_state.nucleo, st.session_state.idioma)}
        )

    for msg in st.session_state.chat:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    entrada = st.chat_input("Escribe tu orden o conversa con el núcleo activo...")
    if entrada:
        st.session_state.chat.append({"role": "user", "content": entrada})
        resp = generar_respuesta(st.session_state.nucleo, entrada, st.session_state.idioma)
        st.session_state.chat.append({"role": "assistant", "content": resp})
        programar_voz(resp)
        st.rerun()

    reproducir_voz_pendiente()
