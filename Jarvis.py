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
    headers = {"User-Agent": "Mozilla/5.0 IA-Autonomo-Buin/3.7", "Accept": "application/json"}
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
                return {"temp_c": round(float(temp), 1), "condicion": describir_clima(code), "fuente": "Open-Meteo"}
    except Exception:
        pass

    try:
        req = urllib.request.Request("https://wttr.in/Buin?format=%C+%t", headers={"User-Agent": "curl/7.68.0"})
        with urllib.request.urlopen(req, timeout=4) as r:
            txt = r.read().decode("utf-8", errors="ignore").strip()
            if txt and "<html" not in txt.lower() and len(txt) < 80:
                return {"temp_c": None, "condicion": txt, "fuente": "wttr.in"}
    except Exception:
        pass

    return {"temp_c": None, "condicion": "sin lectura en vivo", "fuente": "local"}


@st.cache_data(ttl=600)
def obtener_noticias(tema: str = "Chile tecnología", limite: int = 5):
    q = urllib.parse.quote((tema or "Chile tecnología").strip())
    url = f"https://news.google.com/rss/search?q={q}&hl=es-419&gl=CL&ceid=CL:es-419"
    items = []
    try:
        resp = requests.get(url, headers={"User-Agent": "IA-Autonomo-Buin/3.7"}, timeout=4)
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
            f"Ready for conversation, calculations, market rates, Buin weather, news, memory, missions, and voice.{mem_txt}"
        )

    saludo = "Buenos días" if h < 12 else ("Buenas tardes" if h < 20 else "Buenas noches")
    perfiles = {
        "JARVIS": (
            f"[{nucleo}] {saludo}, jefa. Protocolo de presentación activado: soy **{nombre}**, "
            f"núcleo de **IA Autónoma** operativo en el **Nodo Buin, Chile** ({ahora.strftime('%H:%M:%S')}) "
            f"con enlace **{motor_txt}**. Puedo conversar de forma fluida, resolver cálculos, consultar divisas y clima de Buin, "
            f"buscar noticias, gestionar misiones y memoria, y hablar por voz.{mem_txt} ¿En qué te apoyo?"
        ),
        "VIERNES": (
            f"[{nucleo}] ¡{saludo}, jefa! Protocolo de presentación listo: soy **{nombre}**, "
            f"operativa en **Buin, Chile** ({ahora.strftime('%H:%M:%S')}) sobre **{motor_txt}**. "
            f"Lista para ir al grano con cálculos, indicadores, clima, noticias, notas, misiones y voz.{mem_txt} ¿Qué partimos haciendo?"
        ),
        "NOVA": (
            f"[{nucleo}] ¡{saludo}, jefa! Protocolo de presentación completo: soy **{nombre}**, "
            f"en línea desde **Buin, Chile** ({ahora.strftime('%H:%M:%S')}) con **{motor_txt}**. "
            f"Enfocada en exploración, noticias, telemetría, memoria y conversación ágil.{mem_txt} ¿Qué revisamos hoy?"
        ),
        "ARTEX": (
            f"[{nucleo}] ¡{saludo}, jefa! Protocolo de presentación activo: soy **{nombre}**, "
            f"núcleo analítico en **Buin, Chile** ({ahora.strftime('%H:%M:%S')}) vía **{motor_txt}**. "
            f"Preparado para análisis, cálculos exactos, indicadores, memoria y seguimiento.{mem_txt} ¿Qué resolvemos?"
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


def generar_respuesta(nucleo: str, texto: str, idioma_label: str) -> str:
    raw = (texto or "").strip()
    t = raw.lower()
    pref = f"[{nucleo}] "
    lang_info = IDIOMAS.get(idioma_label, IDIOMAS["Español (es-CL)"])

    if any(p in t for p in ["protocolo de presentacion", "protocolo de presentación", "preséntate", "presentate", "quién eres", "quien eres"]):
        return protocolo_presentacion(nucleo, idioma_label)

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

    if cliente_groq is not None:
        try:
            recuerdos = leer_recuerdos(10)
            misiones = obtener_misiones()
            sys_prompt = (
                f"Eres el núcleo {etiqueta_nucleo(nucleo)} ({nucleo}) de IA AUTÓNOMO en el Nodo Buin, Chile. "
                f"Habla con lenguaje fluido, natural, claro y cercano, llamando 'jefa' a la usuaria cuando encaje, "
                f"sin sonar robótico ni repetir fórmulas vacías. Explica conceptos con criterio, orden y contexto práctico. "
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
                temperature=0.82,
                max_tokens=750,
            )
            out = (resp.choices[0].message.content or "").strip()
            if out:
                out = re.sub(r"^\[[^\]]+\]\s*", "", out)
                return f"{pref}{out}"
        except Exception:
            pass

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
        f"{pref}Entendido, jefa: sobre **{raw}**{pista_mem}, puedo ayudarte a analizarlo, "
        f"hacer cálculos, revisar divisas o el clima de Buin, buscar noticias o guardar datos con *'recuerda ...'*."
    )


def limpiar_texto_para_voz(texto: str) -> str:
    limpio = re.sub(r"^\[[^\]]+\]\s*", "", texto or "")
    limpio = re.sub(r"\[[^\]]+\]\([^)]+\)", " enlace ", limpio)
    limpio = re.sub(r"https?://\S+", " enlace ", limpio)
    limpio = re.sub(r"[*_`#>\[\]|]+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:750]


def programar_voz(texto: str):
    if st.session_state.get("voz_activa", True):
        code = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
        limpio = limpiar_texto_para_voz(texto)
        if limpio:
            st.session_state["pendiente_voz"] = {"texto": limpio, "idioma": code}


def reproducir_voz_pendiente():
    pendiente = st.session_state.get("pendiente_voz")
    if not pendiente or not st.session_state.get("voz_activa", True):
        return
    st.session_state["pendiente_voz"] = None
    txt_json = json.dumps(pendiente["texto"])
    lang = pendiente["idioma"]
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
        f"u.lang={json.dumps(lang)};u.rate=1.0;u.pitch=0.92;",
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


def renderizar_microfono_voz(color_main: str, btn_text: str):
    lang_mic = IDIOMAS.get(st.session_state.get("idioma", "Español (es-CL)"), IDIOMAS["Español (es-CL)"])["code"]
    js_mic = "\n".join([
        '<div style="display:flex;align-items:center;gap:8px;margin:4px 0 6px 0;flex-wrap:wrap;">',
        f'<button id="btn-mic-jarvis" type="button" style="background:{color_main};color:{btn_text};',
        f'border:1.5px solid {color_main};border-radius:6px;padding:6px 12px;font-family:monospace;',
        'font-weight:bold;font-size:0.78rem;cursor:pointer;">🎤 Hablar por Voz</button>',
        f'<span id="estado-mic-jarvis" style="color:{color_main};font-family:monospace;',
        f'font-size:0.75rem;opacity:0.88;">Micrófono listo ({lang_mic})</span></div>',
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
    col_b1, col_b2 = st.columns([2, 1])
    with col_b1:
        try:
            components.html(js_mic, height=42)
        except Exception:
            pass
    with col_b2:
        if st.button("📝 Nota de Voz / Transcribir", key="btn_nota_voz_toggle", use_container_width=True):
            st.session_state["panel_nota_voz"] = not st.session_state.get("panel_nota_voz", False)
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


def renderizar_globo_orbital(capa_actual: str, color_main: str):
    html_globo = "\n".join([
        f'<div style="border:1px solid {color_main};background:#040a17;border-radius:6px;padding:6px;font-family:monospace;color:{color_main};text-align:center;">',
        '<canvas id="holo-globe-canvas" width="240" height="100" style="width:100%;height:100px;border-radius:4px;display:block;"></canvas>',
        f'<div style="font-size:0.65rem;margin-top:4px;">ORBITAL LINK • {capa_actual}</div>',
        '<div style="font-size:0.59rem;opacity:0.75;">TELEMETRÍA • -33.73°S, -70.74°W</div>',
        "</div>",
        "<script>(function(){try{",
        'const c=document.getElementById("holo-globe-canvas");',
        "if(!c)return;const ctx=c.getContext('2d');",
        f"const mainColor={json.dumps(color_main)};",
        "let ang=0;",
        "function step(){ang+=0.04;ctx.clearRect(0,0,c.width,c.height);",
        "const cx=c.width/2,cy=c.height/2,r=32;",
        "ctx.strokeStyle=mainColor+'66';ctx.lineWidth=1;",
        "ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.stroke();",
        "ctx.beginPath();ctx.ellipse(cx,cy,r*Math.cos(ang*0.4)||5,r,0,0,Math.PI*2);ctx.stroke();",
        "ctx.beginPath();ctx.ellipse(cx,cy,r,r*0.35,0.25,0,Math.PI*2);ctx.stroke();",
        "const ox=cx+Math.cos(ang)*(r+11);const oy=cy+Math.sin(ang)*10;",
        "ctx.fillStyle='#39ff14';ctx.beginPath();ctx.arc(ox,oy,3,0,Math.PI*2);ctx.fill();",
        "ctx.fillStyle=mainColor;ctx.font='9px monospace';",
        "ctx.fillText('BUIN -33.73°S',6,11);ctx.fillText('SAT-07 [LOCK]',c.width-76,c.height-6);}",
        "if(window.__iaGloboTimer)clearInterval(window.__iaGloboTimer);",
        "window.__iaGloboTimer=setInterval(step,70);step();",
        "}catch(e){}})();</script>",
    ])
    try:
        components.html(html_globo, height=156)
    except Exception:
        pass


def renderizar_camara_nocturna(modo_camara: str, color_tema: str):
    es_ir = "INFRARROJO" in modo_camara
    color_main = color_tema if es_ir else "#39ff14"
    filtro_css = (
        "grayscale(100%) contrast(155%) brightness(115%) sepia(100%) hue-rotate(155deg) saturate(320%)"
        if es_ir
        else "grayscale(100%) contrast(150%) brightness(120%) sepia(100%) hue-rotate(68deg) saturate(350%)"
    )
    html_cam = "\n".join([
        f'<div style="border:1px solid {color_main};background:#030906;border-radius:6px;padding:6px;font-family:monospace;color:{color_main};">',
        '<div style="display:flex;justify-content:space-between;align-items:center;gap:4px;font-size:0.70rem;font-weight:bold;margin-bottom:4px;">',
        "<span>● CAM-01 // BUIN</span>",
        f'<button id="btn-cam-real" type="button" style="background:{color_main};color:#040a07;border:none;border-radius:4px;padding:2px 6px;font-family:monospace;font-size:0.65rem;font-weight:bold;cursor:pointer;">Activar Cámara</button>',
        "</div>",
        '<video id="cam-real-video" autoplay playsinline muted style="display:none;"></video>',
        '<canvas id="cam-nocturna-canvas" width="240" height="125" style="width:100%;height:125px;border-radius:4px;background:#020704;"></canvas>',
        '<div id="estado-cam-jarvis" style="font-size:0.66rem;opacity:0.85;margin-top:3px;">Modo simulado listo • Pulsa "Activar Cámara"</div>',
        "</div>",
        "<script>(function(){try{",
        'const c=document.getElementById("cam-nocturna-canvas");',
        'const v=document.getElementById("cam-real-video");',
        'const btn=document.getElementById("btn-cam-real");',
        'const stEl=document.getElementById("estado-cam-jarvis");',
        "if(!c)return;const ctx=c.getContext('2d');",
        f"const mainColor={json.dumps(color_main)};const filtro={json.dumps(filtro_css)};",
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
        'else{ctx.fillStyle="#030a06";ctx.fillRect(0,0,c.width,c.height);',
        'ctx.strokeStyle=mainColor+"22";ctx.lineWidth=1;',
        "for(let x=0;x<c.width;x+=24){ctx.beginPath();ctx.moveTo(x,0);ctx.lineTo(x,c.height);ctx.stroke();}",
        "for(let y=0;y<c.height;y+=22){ctx.beginPath();ctx.moveTo(0,y);ctx.lineTo(c.width,y);ctx.stroke();}",
        'ctx.fillStyle=mainColor+"33";ctx.fillRect(18,72,48,32);ctx.fillRect(160,64,60,40);',
        "ctx.beginPath();ctx.arc(120+Math.sin(t)*14,58+Math.cos(t*1.3)*6,7,0,Math.PI*2);",
        "ctx.strokeStyle=mainColor;ctx.stroke();}",
        'scanY=(scanY+2.2)%c.height;ctx.strokeStyle=mainColor+"aa";ctx.beginPath();',
        "ctx.moveTo(0,scanY);ctx.lineTo(c.width,scanY);ctx.stroke();",
        'ctx.fillStyle=mainColor;ctx.font="bold 10px monospace";',
        'ctx.fillText(camActiva?"LIVE CAM [●] NIGHT-OPTIC":"SIM [●] IR-GAIN: +24dB",8,14);',
        'ctx.fillText("SECTOR BUIN SUR",8,c.height-8);ctx.restore();}',
        "if(window.__iaCamTimer)clearInterval(window.__iaCamTimer);",
        "window.__iaCamTimer=setInterval(draw,80);draw();",
        "}catch(e){}})();</script>",
    ])
    try:
        components.html(html_cam, height=182)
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
        f
