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
    from PIL import Image, ImageDraw
    PIL_AVAILABLE = True
except Exception:
    Image = None
    ImageDraw = None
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


def leer_recuerdos(limite: int = 10):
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
    headers = {"User-Agent": "Mozilla/5.0 IA-Autonomo-Buin/3.3", "Accept": "application/json"}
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
        resp = requests.get(url, headers={"User-Agent": "IA-Autonomo-Buin/3.3"}, timeout=4)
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


def saludo_nucleo(nucleo: str, idioma_label: str) -> str:
    ahora = hora_chile()
    code = IDIOMAS.get(idioma_label, IDIOMAS["Español (es-CL)"])["code"]
    h = ahora.hour
    if code.startswith("en"):
        base = "Good morning" if h < 12 else ("Good afternoon" if h < 20 else "Good evening")
        return f"[{nucleo}] {base}, Boss. Autonomous AI active at Buin Node."
    base = "Buenos días" if h < 12 else ("Buenas tardes" if h < 20 else "Buenas noches")
    frases = {
        "JARVIS": f"[{nucleo}] {base}, jefa. IA autónoma en línea desde Buin. ¿Qué movemos hoy?",
        "VIERNES": f"[{nucleo}] ¡{base}, jefa! IA autónoma lista y ágil. ¿Qué resolvemos primero?",
        "NOVA": f"[{nucleo}] ¡{base}, jefa! Radar de IA autónoma activo en Buin. ¿Qué exploramos?",
        "ARTEX": f"[{nucleo}] ¡{base}, jefa! IA autónoma analítica en línea. ¿Calculamos o revisamos?",
    }
    return frases.get(nucleo, f"[{nucleo}] {base}, jefa. IA autónoma en línea.")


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
            recuerdos = leer_recuerdos(6)
            sys_prompt = (
                f"Eres el núcleo {nucleo} de IA AUTÓNOMO en el Nodo Buin, Chile. "
                f"Habla de forma natural, cercana y fluida, llamando 'jefa' a la usuaria cuando encaje. "
                f"Responde en {lang_info['nombre']} ({lang_info['code']}). "
                f"Hora actual en Chile: {hora_chile().strftime('%d/%m/%Y %H:%M:%S')}."
            )
            if recuerdos:
                sys_prompt += " Recuerdos guardados: " + " | ".join(recuerdos)

            msgs = [{"role": "system", "content": sys_prompt}]
            for m in st.session_state["chat"][-8:]:
                if m.get("role") in {"user", "assistant"} and m.get("content"):
                    msgs.append({"role": m["role"], "content": re.sub(r"^\[[^\]]+\]\s*", "", m["content"])})
            if not msgs or msgs[-1]["role"] != "user" or msgs[-1]["content"] != raw:
                msgs.append({"role": "user", "content": raw})

            resp = cliente_groq.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=msgs,
                temperature=0.8,
                max_tokens=600,
            )
            out = (resp.choices[0].message.content or "").strip()
            if out:
                out = re.sub(r"^\[[^\]]+\]\s*", "", out)
                return f"{pref}{out}"
        except Exception:
            pass

    if any(s in t for s in ["hola", "buenas", "buenos días", "buenos dias", "buenas tardes", "buenas noches"]):
        return saludo_nucleo(nucleo, idioma_label)

    if any(p in t for p in ["como estas", "cómo estás", "como andas", "cómo andas", "todo bien"]):
        return random.choice([
            f"{pref}Todo en orden por el Nodo Buin, jefa. ¿Y tú cómo vas hoy?",
            f"{pref}Bien por acá, jefa, sin novedades raras. ¿En qué te ayudo?",
        ])

    return f"{pref}Recibido, jefa: **{raw}**. Si quieres un cálculo, el clima de Buin, divisas, noticias o guardar algo con *'recuerda ...'*, pídelo nomás."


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
    js_voz = (
        "<script>(function(){try{if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        "function elegirVoz(voices){"
        "if(!voices||!voices.length)return null;"
        f"const exactas=voices.filter(v=>new RegExp('^{lang}','i').test(v.lang||''));"
        f"const familia=voices.filter(v=>new RegExp('^{lang_prefix}(-|_|$)','i').test(v.lang||''));"
        "const pool=exactas.length?exactas:(familia.length?familia:voices);"
        "return pool.find(v=>/jorge|diego|carlos|enrique|pablo|mateo|alonso|raul|daniel|david|thomas|pierre|lucas|marco|male|hombre|man/i.test(v.name||''))||pool[0]||voices[0];}"
        "function hablar(){"
        "window.speechSynthesis.cancel();"
        f"const u=new SpeechSynthesisUtterance({txt_json});"
        f"u.lang={json.dumps(lang)};u.rate=1.0;u.pitch=0.92;"
        "const v=elegirVoz(window.speechSynthesis.getVoices());if(v)u.voice=v;"
        "window.speechSynthesis.speak(u);}"
        "if(window.speechSynthesis.getVoices().length){hablar();}"
        "else{window.speechSynthesis.onvoiceschanged=function(){window.speechSynthesis.onvoiceschanged=null;hablar();};"
        "setTimeout(hablar,150);}"
        "}catch(e){}})();</script>"
    )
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
    js_mic = (
        '<div style="display:flex;align-items:center;gap:8px;margin:4px 0 6px 0;flex-wrap:wrap;">'
        f'<button id="btn-mic-jarvis" type="button" style="background:{color_main};color:{btn_text};'
        f'border:1.5px solid {color_main};border-radius:6px;padding:6px 12px;font-family:monospace;'
        'font-weight:bold;font-size:0.78rem;cursor:pointer;">🎤 Hablar por Voz</button>'
        f'<span id="estado-mic-jarvis" style="color:{color_main};font-family:monospace;'
        f'font-size:0.75rem;opacity:0.88;">Micrófono listo ({lang_mic})</span></div>'
        "<script>(function(){try{"
        'const btn=document.getElementById("btn-mic-jarvis");'
        'const stEl=document.getElementById("estado-mic-jarvis");'
        "if(!btn||!stEl)return;"
        "const SR=window.SpeechRecognition||window.webkitSpeechRecognition;"
        'if(!SR){stEl.textContent="Dictado no soportado en este navegador";return;}'
        "btn.onclick=function(){try{const rec=new SR();rec.lang=" + json.dumps(lang_mic) + ";"
        "rec.interimResults=false;rec.maxAlternatives=1;"
        'stEl.textContent="Escuchando, jefa...";'
        "rec.
