import datetime
import io
import json
import os
import random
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
CAPAS_RADAR = [
    "SATELITAL // BUIN",
    "TELEMETRÍA CLIMÁTICA",
    "TRAFICO & ENLACE",
    "RADAR PERIMETRAL",
]
MODOS_CAMARA = ["VISIÓN NOCTURNA", "TÉRMICA", "ÓPTICA HD"]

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
    "(1) Biologia; (2) Matematicas y Aritmetica (paso a paso); (3) Geografia (incluyendo Chile); "
    "(4) Historia; (5) Ciencia y Tecnologia; (6) Calculos en general (formulas, variables y unidades); "
    "(7) Conocimiento Religioso y Secular con neutralidad respetuosa."
)

ESTILO_CONVERSACIONAL_BASE = (
    "ESTILO DE DIALOGO: Habla de forma natural, cercana, espontánea y fluida como asistente personal "
    "de confianza; llama 'jefa' con calidez y naturalidad sin repetirlo en exceso, sin citar entre "
    "comillas la pregunta del usuario, con chispa e ironía elegante cuando encaje."
)

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo_activo", "JARVIS")
st.session_state.setdefault("idioma_sistema", "Español (es-CL)")
st.session_state.setdefault("tema_visual", "CIAN TÁCTICO")
st.session_state.setdefault("voz_masculina_activa", True)
st.session_state.setdefault("pendiente_voz", None)
st.session_state.setdefault("voz_seq", 0)
st.session_state.setdefault("capa_radar", "SATELITAL // BUIN")
st.session_state.setdefault("modo_camara", "VISIÓN NOCTURNA")
st.session_state.setdefault("notas_rapidas", [])
st.session_state.setdefault("bitacora_sesion", [])
st.session_state.setdefault("alerta_dolar_max", 0.0)
st.session_state.setdefault("alerta_uf_max", 0.0)
st.session_state.setdefault("recordatorio_hora", "")
st.session_state.setdefault("recordatorio_texto", "")
st.session_state.setdefault("tr_out_ui", "")

PIN_SECRETO = "2805"
fn_db = "jarvis_misiones.db"
BUIN_LAT = -33.7325
BUIN_LON = -70.7422

API_KEY_GROQ = ""
try:
    if "GROQ_API_KEY" in st.secrets:
        API_KEY_GROQ = str(st.secrets["GROQ_API_KEY"])
except Exception:
    API_KEY_GROQ = ""

if not API_KEY_GROQ:
    API_KEY_GROQ = os.environ.get("GROQ_API_KEY", "")

client_groq = None
if GROQ_AVAILABLE and API_KEY_GROQ:
    try:
        client_groq = Groq(api_key=API_KEY_GROQ)
    except Exception:
        client_groq = None


def obtener_tema_actual():
    nombre = st.session_state.get("tema_visual", "CIAN TÁCTICO")
    if nombre not in TEMAS_VISUALES:
        nombre = "CIAN TÁCTICO"
    return nombre, TEMAS_VISUALES[nombre]


def obtener_hora_chile():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))


def registrar_evento(detalle: str):
    stamp = obtener_hora_chile().strftime("%H:%M:%S")
    st.session_state.setdefault("bitacora_sesion", [])
    st.session_state["bitacora_sesion"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora_sesion"] = st.session_state["bitacora_sesion"][-30:]


def encolar_voz(texto: str):
    limpio = " ".join((texto or "").replace("**", "").replace("`", "").split())
    if limpio and st.session_state.get("voz_masculina_activa", True):
        st.session_state["pendiente_voz"] = limpio[:500]
        st.session_state["voz_seq"] = int(st.session_state.get("voz_seq", 0)) + 1


def reproducir_voz_pendiente():
    texto_voz = st.session_state.get("pendiente_voz")
    if not texto_voz or not st.session_state.get("voz_masculina_activa", True):
        return
    cfg = IDIOMAS_DISPONIBLES.get(
        st.session_state.get("idioma_sistema", "Español (es-CL)"),
        IDIOMAS_DISPONIBLES["Español (es-CL)"],
    )
    lang_code = cfg["code"]
    seq = int(st.session_state.get("voz_seq", 0))
    html_voz = (
        f'<div id="voz-seq-{seq}" style="display:none;"></div>'
        "<script>(function(){try{"
        "if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        f"const utter=new SpeechSynthesisUtterance({json.dumps(texto_voz)});"
        f"utter.lang={json.dumps(lang_code)};"
        "utter.pitch=0.86;utter.rate=1.02;"
        "const voices=window.speechSynthesis.getVoices()||[];"
        "const pref=voices.find(v=>v.lang.toLowerCase().startsWith(utter.lang.slice(0,2).toLowerCase()) && /male|hombre|jorge|diego|carlos|enrique|pablo|raul|david|daniel|mark/i.test(v.name))"
        "||voices.find(v=>v.lang.toLowerCase().startsWith(utter.lang.slice(0,2).toLowerCase()));"
        "if(pref)utter.voice=pref;"
        "window.speechSynthesis.speak(utter);"
        "}catch(e){}})();</script>"
    )
    components.html(html_voz, height=0)
    st.session_state["pendiente_voz"] = None


def init_db():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        conn.execute(
            "CREATE TABLE IF NOT EXISTS misiones ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT, tarea TEXT NOT NULL, estado TEXT DEFAULT 'Pendiente')"
        )
        conn.execute(
            "CREATE TABLE IF NOT EXISTS memory ("
            "key_id TEXT PRIMARY KEY, fact_text TEXT, category TEXT)"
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
            conn.execute(
                "INSERT OR REPLACE INTO memory (key_id, fact_text, category) VALUES (?, ?, ?)",
                (key_id, fact_text, "general"),
            )
            conn.commit()
            conn.close()
            registrar_evento(f"Memoria guardada: {key_id}")
        except Exception:
            pass

    def get_recent_facts(self, limit: int = 10):
        try:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=5)
            rows = conn.execute(
                "SELECT key_id, fact_text FROM memory ORDER BY rowid DESC LIMIT ?", (limit,)
            ).fetchall()
            conn.close()
            return rows
        except Exception:
            return []

    def clear_facts(self):
        try:
            conn = sqlite3.connect(self.db_path, check_same_thread=False, timeout=5)
            conn.execute("DELETE FROM memory")
            conn.commit()
            conn.close()
            registrar_evento("Memoria persistente limpiada")
        except Exception:
            pass


jarvis_mem = JarvisMemory()


def agregar_mision(tarea: str):
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        conn.execute("INSERT INTO misiones (tarea) VALUES (?)", (tarea,))
        conn.commit()
        conn.close()
        registrar_evento(f"Misión añadida: {tarea}")
    except Exception:
        pass


def obtener_misiones():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        rows = conn.execute("SELECT id, tarea, estado FROM misiones ORDER BY id ASC").fetchall()
        conn.close()
        return rows
    except Exception:
        return []


def limpiar_misiones():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        conn.execute("DELETE FROM misiones")
        conn.commit()
        conn.close()
        registrar_evento("Misiones purgadas")
    except Exception:
        pass


def traducir_texto_ia(texto_fuente: str, idioma_destino_nombre: str, idioma_destino_code: str) -> str:
    fuente = (texto_fuente or "").strip()
    if not fuente:
        return ""
    if client_groq is None:
        return f"[Sin GROQ_API_KEY para traducir a {idioma_destino_nombre}]\n\n{fuente}"
    try:
        resp = client_groq.chat.completions.create(
            model="llama-3.1-8b-instant",
            messages=[
                {
                    "role": "system",
                    "content": (
                        f"Traduce el texto al {idioma_destino_nombre} ({idioma_destino_code}). "
                        "Conserva formato, nombres propios y unidades. Devuelve solo la traducción."
                    ),
                },
                {"role": "user", "content": fuente},
            ],
            temperature=0.25,
            max_tokens=900,
        )
        return (resp.choices[0].message.content or "").strip() or fuente
    except Exception:
        return fuente


def render_modulo_traduccion_sidebar() -> None:
    st.markdown("---")
    st.markdown("**Módulo de Traducción**")
    idioma_tr = st.selectbox("Idioma destino", OPCIONES_IDIOMA, key="tr_idioma_ui")
    txt_tr = st.text_area("Texto a traducir", height=75, key="tr_txt_ui")
    if st.button("Traducir", use_container_width=True, key="tr_btn_ui") and txt_tr.strip():
        cfg_tr = IDIOMAS_DISPONIBLES.get(idioma_tr, {})
        nom_tr = cfg_tr.get("nombre", idioma_tr) if isinstance(cfg_tr, dict) else idioma_tr
        cod_tr = cfg_tr.get("code", idioma_tr) if isinstance(cfg_tr, dict) else idioma_tr
        st.session_state["tr_out_ui"] = traducir_texto_ia(txt_tr.strip(), nom_tr, cod_tr)
        registrar_evento(f"Traducción solicitada ({nom_tr})")
    if st.session_state.get("tr_out_ui"):
        st.caption("Traducción:")
        st.write(st.session_state["tr_out_ui"])


@st.cache_data(ttl=300)
def obtener_indicadores_chile():
    headers = {"User-Agent": "Mozilla/5.0 JARVIS-Dashboard/1.0", "Accept": "application/json"}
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


def describir_clima_codigo(code):
    return {
        0: "despejado", 1: "mayormente despejado", 2: "parcialmente nublado",
        3: "nublado", 45: "con neblina", 61: "con lluvia leve",
        63: "con lluvia moderada", 80: "con chubascos", 95: "con tormenta eléctrica",
    }.get(code, "condiciones variables")


@st.cache_data(ttl=600)
def obtener_clima_buin():
    url = (
        f"https://api.open-meteo.com/v1/forecast?latitude={BUIN_LAT}&longitude={BUIN_LON}"
        "&current=temperature_2m,weather_code&timezone=America%2FSantiago"
    )
    try:
        resp = requests.get(url, timeout=4)
        if resp.status_code == 200:
            current = resp.json().get("current") or {}
            temp = current.get("temperature_2m")
            if temp is not None:
                return {
                    "temp_c": round(float(temp), 1),
                    "condicion": describir_clima_codigo(int(current.get("weather_code", 0))),
                }
    except Exception:
        pass
    return {"temp_c": None, "condicion": "sin lectura en vivo"}


@st.cache_data(ttl=600)
def obtener_noticias_rss(consulta="Chile tecnología finanzas", limite=5):
    url = f"https://news.google.com/rss/search?q={urllib.parse.quote(consulta.strip() or 'Chile')}&hl=es-419&gl=CL&ceid=CL:es-419"
    out = []
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0 JARVIS-Node-Buin/1.0"}, timeout=4)
        if resp.status_code == 200 and resp.content:
            root = ET.fromstring(resp.content)
            for item in root.findall(".//item")[:limite]:
                t_el = item.find("title")
                l_el = item.find("link")
                if t_el is not None and (t_el.text or "").strip():
                    out.append({
                        "titulo": t_el.text.strip(),
                        "link": (l_el.text or "").strip() if l_el is not None else "",
                    })
    except Exception:
        pass
    return out


def fmt_clp(valor):
    return "$" + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def obtener_saludo_nucleo(nucleo_nombre, etiqueta_idioma=None):
    hora = obtener_hora_chile().hour
    cfg = IDIOMAS_DISPONIBLES.get(
        etiqueta_idioma or st.session_state.get("idioma_sistema", "Español (es-CL)"),
        IDIOMAS_DISPONIBLES["Español (es-CL)"],
    )
    base_lang = cfg["code"].split("-")[0].lower()
    pref = f"[{nucleo_nombre}] "
    if base_lang == "en":
        sal = "Good morning" if hora < 12 else ("Good afternoon" if hora < 20 else "Good evening")
        return f"{pref}{sal}, Boss. Buin Node is online—what are we tackling first?"
    sal = "Buenos días" if hora < 12 else ("Buenas tardes" if hora < 20 else "Buenas noches")
    return random.choice([
        f"{pref}{sal}, jefa. Qué bueno verla por aquí; los servidores ya pensaban que se habían ido de vacaciones sin avisar.",
        f"{pref}{sal}, jefa. Aquí estamos desde Buin, listos para conversar o mover lo que haga falta.",
    ])


def construir_reporte_texto(indicadores, clima_buin):
    ahora = obtener_hora_chile().strftime("%d/%m/%Y %H:%M:%S")
    misiones = obtener_misiones()
    recuerdos = jarvis_mem.get_recent_facts(20)
    notas = st.session_state.get("notas_rapidas", [])
    bitacora = st.session_state.get("bitacora_sesion", [])
    lineas = [
        f"REPORTE TACTICO // J.A.R.V.I.S. - NUCLEO {st.session_state.nucleo_activo}",
        f"NODO: BUIN, CHILE ({BUIN_LAT}, {BUIN_LON}) | {ahora}",
        f"DOLAR: {fmt_clp(indicadores['dolar'])} | EURO: {fmt_clp(indicadores['euro'])} | UF: {fmt_clp(indicadores['uf'])}",
        f"CLIMA BUIN: {clima_buin.get('temp_c', 'N/D')} C ({clima_buin.get('condicion', 'N/D')})",
        f"RADAR: {st.session_state.capa_radar} | CAMARA: {st.session_state.modo_camara}",
        "",
        "[MISIONES]",
    ] + [f"- #{m[0]} {m[1]} [{m[2]}]" for m in misiones] + [
        "",
        "[NOTAS RAPIDAS]",
    ] + [f"- {n}" for n in notas] + [
        "",
        "[MEMORIA PERSISTENTE]",
    ] + [f"- {k}: {v}" for k, v in recuerdos] + [
        "",
        "[BITACORA]",
    ] + [f"- {ev}" for ev in bitacora[-15:]]
    return "\n".join(lineas)


def generar_pdf_simple(texto_contenido: str) -> bytes:
    def esc_pdf(s: str) -> str:
        s_ascii = s.encode("latin-1", "replace").decode("latin-1")
        return s_ascii.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")

    lineas = []
    for ln in (texto_contenido.splitlines() or ["REPORTE JARVIS"]):
        for i in range(0, max(len(ln), 1), 84):
            lineas.append(ln[i:i + 84])
    lineas = lineas[:48]
    ops = ["BT", "/F1 10 Tf", "40 755 Td", "14 TL"] + [
        f"({esc_pdf(ln)}) Tj" if idx == 0 else f"T* ({esc_pdf(ln)}) Tj"
        for idx, ln in enumerate(lineas)
    ] + ["ET"]
    stream_bytes = "\n".join(ops).encode("latin-1")
    objs = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Resources << /Font << /F1 4 0 R >> >> /Contents 5 0 R >>\nendobj\n",
        b"4 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Courier >>\nendobj\n",
        f"5 0 obj\n<< /Length {len(stream_bytes)} >>\nstream\n".encode("latin-1") + stream_bytes + b"\nendstream\nendobj\n",
    ]
    buf = io.BytesIO()
    buf.write(b"%PDF-1.4\n")
    offsets = [0]
    for o in objs:
        offsets.append(buf.tell())
        buf.write(o)
    xref = buf.tell()
    buf.write(f"xref\n0 {len(objs) + 1}\n0000000000 65535 f \n".encode("latin-1"))
    for off in offsets[1:]:
        buf.write(f"{off:010d} 00000 n \n".encode("latin-1"))
    buf.write(f"trailer\n<< /Size {len(objs) + 1} /Root 1 0 R >>\nstartxref\n{xref}\n%%EOF".encode("latin-1"))
    return buf.getvalue()


def generar_tarjeta_jpg(indicadores, clima_buin, color_hex="#00f3ff") -> bytes:
    if not PIL_AVAILABLE:
        return b""
    img = Image.new("RGB", (900, 460), (6, 9, 19))
    draw = ImageDraw.Draw(img)
    draw.rectangle([16, 16, 884, 444], outline=color_hex, width=3)
    draw.text((40, 40), f"J.A.R.V.I.S. // NUCLEO {st.session_state.nucleo_activo} - BUIN", fill=color_hex)
    draw.text((40, 80), f"DOLAR: {fmt_clp(indicadores['dolar'])} | EURO: {fmt_clp(indicadores['euro'])} | UF: {fmt_clp(indicadores['uf'])}", fill=color_hex)
    draw.text((40, 120), f"CLIMA BUIN: {clima_buin.get('temp_c', 'N/D')} C ({clima_buin.get('condicion', 'N/D')})", fill=color_hex)
    draw.text((40, 160), f"RADAR: {st.session_state.capa_radar} | CAMARA: {st.session_state.modo_camara}", fill=color_hex)
    out = io.BytesIO()
    img.save(out, format="JPEG", quality=92)
    return out.getvalue()


def construir_emblema_svg(color_main="#00f3ff", size=54):
    return (
        f'<svg width="{size}" height="{size}" viewBox="0 0 80 80" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="40" cy="40" r="36" fill="none" stroke="{color_main}" stroke-width="1.8" stroke-dasharray="7 4"/>'
        f'<circle cx="40" cy="40" r="29" fill="none" stroke="{color_main}" stroke-width="2.2"/>'
        f'<polygon points="21,28 59,28 40,61" fill="none" stroke="{color_main}" stroke-width="3" stroke-linejoin="round"/>'
        f'<polygon points="27,31 53,31 40,54" fill="{color_main}" opacity="0.28"/>'
        f'<circle cx="40" cy="37" r="4.2" fill="#ffffff"/>'
        f'</svg>'
    )


def renderizar_banner(nucleo, capa, camara, color_main, grad_start, bg_dark):
    ahora = obtener_hora_chile().strftime("%d/%m/%Y %H:%M:%S")
    svg = construir_emblema_svg(color_main, 56)
    html = (
        f'<div style="border:1.5px solid {color_main};background:linear-gradient(135deg,{grad_start} 0%,{bg_dark} 100%);'
        f'padding:14px 18px;border-radius:10px;margin:0 auto 14px auto;max-width:920px;font-family:monospace;color:{color_main};'
        f'box-shadow:0 0 18px {color_main}26;">'
        f'<div style="display:flex;justify-content:space-between;font-size:0.68rem;opacity:0.88;margin-bottom:8px;border-bottom:1px solid {color_main}33;padding-bottom:5px;">'
        f'<span>STARK-HUD // NODO BUIN (-33.73°S, -70.74°W)</span><span>CAM: {camara} • ARC-CORE LOCKED</span></div>'
        f'<div style="display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap;">{svg}'
        f'<div style="text-align:left;"><h2 style="margin:0;color:{color_main};font-size:1.5rem;">J.A.R.V.I.S. // {nucleo}</h2>'
        f'<div style="font-size:0.84rem;opacity:0.95;">NODO BUIN, CHILE • {ahora} • {capa}</div></div></div></div>'
    )
    components.html(html, height=118)


def renderizar_globo(capa, color_main):
    html = (
        f'<div style="border:1px solid {color_main};background:#040a17;border-radius:6px;padding:5px;font-family:monospace;color:{color_main};text-align:center;">'
        '<canvas id="holo-globe" width="240" height="84" style="width:100%;height:84px;display:block;"></canvas>'
        f'<div style="font-size:0.62rem;margin-top:3px;">ORBITAL LINK • {capa}</div></div>'
        "<script>(function(){try{"
        'const c=document.getElementById("holo-globe");if(!c)return;const ctx=c.getContext("2d");'
        f'const col={json.dumps(color_main)};let ang=0;'
        "function step(){ang+=0.04;ctx.clearRect(0,0,c.width,c.height);const cx=c.width/2,cy=c.height/2,r=28;"
        "ctx.strokeStyle=col+'66';ctx.lineWidth=1;ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.stroke();"
        "ctx.beginPath();ctx.ellipse(cx,cy,Math.abs(Math.cos(ang*0.4))*r+4,r,0,0,Math.PI*2);ctx.stroke();"
        "const ox=cx+Math.cos(ang)*(r+9),oy=cy+Math.sin(ang)*8;"
        "ctx.fillStyle='#39ff14';ctx.beginPath();ctx.arc(ox,oy,3,0,Math.PI*2);ctx.fill();}"
        "if(window.__jGlobe)clearInterval(window.__jGlobe);step();window.__jGlobe=setInterval(step,60);"
        "}catch(e){}})();</script>"
    )
    components.html(html, height=104)


_, tema = obtener_tema_actual()
COLOR_MAIN = tema["primary"]
COLOR_HOVER = tema["hover"]
BG_DARK = tema["bg"]
CARD_BG = tema["card_bg"]
GRAD_START = tema["grad_start"]
BTN_TEXT = tema["btn_text"]

st.markdown(
    f"<style>"
    f".stApp{{background:radial-gradient(circle at top,{GRAD_START} 0%,{BG_DARK} 72%)!important;color:{COLOR_MAIN}!important;}}"
    f"[data-testid='stSidebar']{{background:{BG_DARK}!important;border-right:1px solid {COLOR_MAIN}55!important;}}"
    f"[data-testid='stMetric']{{background:{CARD_BG}!important;border:1px solid {COLOR_MAIN}55!important;border-radius:8px;padding:10px 12px;}}"
    f"[data-testid='stMetricLabel']{{color:{COLOR_MAIN}!important;font-size:0.75rem!important;}}"
    f"[data-testid='stMetricValue']{{color:{COLOR_MAIN}!important;font-size:clamp(1.05rem,1.45vw,1.42rem)!important;white-space:nowrap!important;}}"
    f".stTabs [data-baseweb='tab']{{color:{COLOR_MAIN}bb!important;border-bottom:2px solid transparent;}}"
    f".stTabs [aria-selected='true']{{color:{COLOR_MAIN}!important;border-bottom:2px solid {COLOR_MAIN}!important;}}"
    f".stButton>button{{background:{COLOR_MAIN}!important;color:{BTN_TEXT}!important;border:none!important;font-weight:700!important;}}"
    f".stButton>button:hover{{background:{COLOR_HOVER}!important;color:#ffffff!important;}}"
    f"</style>",
    unsafe_allow_html=True,
)

indicadores = obtener_indicadores_chile()
clima_buin = obtener_clima_buin()

if float(st.session_state.get("alerta_dolar_max", 0.0)) > 0 and indicadores["dolar"] >= float(st.session_state["alerta_dolar_max"]):
    st.warning(f"Alerta Dólar: {fmt_clp(indicadores['dolar'])} alcanzó o superó {fmt_clp(float(st.session_state['alerta_dolar_max']))}.")
if float(st.session_state.get("alerta_uf_max", 0.0)) > 0 and indicadores["uf"] >= float(st.session_state["alerta_uf_max"]):
    st.warning(f"Alerta UF: {fmt_clp(indicadores['uf'])} alcanzó o superó {fmt_clp(float(st.session_state['alerta_uf_max']))}.")

if not st.session_state.get("autorizado", False):
    renderizar_banner(st.session_state["nucleo_activo"], st.session_state["capa_radar"], st.session_state["modo_camara"], COLOR_MAIN, GRAD_START, BG_DARK)
    _, c_mid, _ = st.columns([1, 2, 1])
    with c_mid:
        pin = st.text_input("PIN de acceso", type="password", key="pin_box")
        if st.button("Desbloquear", use_container_width=True, key="btn_pin"):
            if pin == PIN_SECRETO:
                st.session_state["autorizado"] = True
                registrar_evento("Consola desbloqueada")
                st.rerun()
            st.error("PIN incorrecto.")
    st.stop()

st.session_state.setdefault(
    "mensajes",
    [{"role": "assistant", "content": obtener_saludo_nucleo(st.session_state["nucleo_activo"], st.session_state["idioma_sistema"])}],
)

with st.sidebar:
    st.markdown(construir_emblema_svg(COLOR_MAIN, 54), unsafe_allow_html=True)
    st.markdown("### NODO BUIN // IA")
    n_sel = st.selectbox("Núcleo", NUCLEOS_DISPONIBLES, index=NUCLEOS_DISPONIBLES.index(st.session_state["nucleo_activo"]), key="sb_nuc")
    if n_sel != st.session_state["nucleo_activo"]:
        st.session_state["nucleo_activo"] = n_sel
        registrar_evento(f"Núcleo cambiado a {n_sel}")
        st.rerun()
    t_sel = st.selectbox("Tema", OPCIONES_TEMA, index=OPCIONES_TEMA.index(st.session_state["tema_visual"]), key="sb_tema")
    if t_sel != st.session_state["tema_visual"]:
        st.session_state["tema_visual"] = t_sel
        registrar_evento(f"Tema cambiado a {t_sel}")
        st.rerun()
    i_sel = st.selectbox("Idioma", OPCIONES_IDIOMA, index=OPCIONES_IDIOMA.index(st.session_state["idioma_sistema"]), key="sb_lang")
    if i_sel != st.session_state["idioma_sistema"]:
        st.session_state["idioma_sistema"] = i_sel
        registrar_evento(f"Idioma cambiado a {i_sel}")
        st.rerun()
    r_sel = st.selectbox("Capa radar", CAPAS_RADAR, index=CAPAS_RADAR.index(st.session_state["capa_radar"]) if st.session_state["capa_radar"] in CAPAS_RADAR else 0, key="sb_radar")
    if r_sel != st.session_state["capa_radar"]:
        st.session_state["capa_radar"] = r_sel
        registrar_evento(f"Radar: {r_sel}")
        st.rerun()
    c_sel = st.selectbox("Modo cámara", MODOS_CAMARA, index=MODOS_CAMARA.index(st.session_state["modo_camara"]) if st.session_state["modo_camara"] in MODOS_CAMARA else 0, key="sb_cam")
    if c_sel != st.session_state["modo_camara"]:
        st.session_state["modo_camara"] = c_sel
        registrar_evento(f"Cámara: {c_sel}")
        st.rerun()
    render_modulo_traduccion_sidebar()
    st.markdown("---")
    st.session_state["voz_masculina_activa"] = st.toggle("Voz masculina activa", value=bool(st.session_state.get("voz_masculina_activa", True)), key="sb_voz")
    v1, v2 = st.columns(2)
    if v1.button("Probar voz", use_container_width=True, key="sb_voz_test"):
        encolar_voz(f"Sistema de voz activo en núcleo {st.session_state['nucleo_activo']}, nodo Buin.")
        st.rerun()
    if v2.button("Silenciar", use_container_width=True, key="sb_voz_stop"):
        st.session_state["pendiente_voz"] = None
        components.html("<script>try{if('speechSynthesis' in window)window.speechSynthesis.cancel();}catch(e){}</script>", height=0)
    renderizar_globo(st.session_state["capa_radar"], COLOR_MAIN)
    b1, b2 = st.columns(2)
    if b1.button("Purgar", use_container_width=True, key="sb_purge"):
        st.session_state["mensajes"] = [{"role": "assistant", "content": obtener_saludo_nucleo(st.session_state["nucleo_activo"], st.session_state["idioma_sistema"])}]
        st.session_state["pendiente_voz"] = None
        registrar_evento("Chat purgado")
        st.rerun()
    if b2.button("Bloquear", use_container_width=True, key="sb_lock"):
        st.session_state["autorizado"] = False
        registrar_evento("Consola bloqueada")
        st.rerun()
    if st.button("Reinicio Total", use_container_width=True, key="sb_reset"):
        st.session_state.clear()
        st.rerun()

reproducir_voz_pendiente()
renderizar_banner(
    st.session_state["nucleo_activo"],
    st.session_state["capa_radar"],
    st.session_state["modo_camara"],
    COLOR_MAIN,
    GRAD_START,
    BG_DARK,
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("DÓLAR OBS", fmt_clp(indicadores["dolar"]))
c2.metric("EURO", fmt_clp(indicadores["euro"]))
c3.metric("UF CHILE", fmt_clp(indicadores["uf"]))
t_buin = f"{clima_buin['temp_c']} °C" if clima_buin.get("temp_c") is not None else "N/D"
c4.metric("CLIMA BUIN", t_buin, clima_buin.get("condicion", ""))

t_chat, t_ops, t_mod, t_exp = st.tabs(["Chat", "Misiones y Notas", "Módulos Tácticos", "Noticias y Exportar"])

with t_chat:
    for m in st.session_state["mensajes"]:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])
    q = st.chat_input("Escribe aquí, jefa...")
    if q:
        st.session_state["mensajes"].append({"role": "user", "content": q})
        if client_groq is None:
            ans = f"[{st.session_state['nucleo_activo']}] Falta GROQ_API_KEY."
        else:
            cfg_i = IDIOMAS_DISPONIBLES.get(st.session_state["idioma_sistema"], IDIOMAS_DISPONIBLES["Español (es-CL)"])
            recuerdos_txt = "\n".join(f"- {k}: {v}" for k, v in jarvis_mem.get_recent_facts(6))
            sys_p = (
                f"Núcleo {st.session_state['nucleo_activo']} en Buin, Chile. Idioma: {cfg_i['nombre']}.\n"
                f"{ESTILO_CONVERSACIONAL_BASE}\n{PROTOCOLO_CONOCIMIENTO_BASE}"
            )
            if recuerdos_txt:
                sys_p += f"\nMemoria reciente:\n{recuerdos_txt}"
            hist = [{"role": "system", "content": sys_p}] + [
                {"role": x["role"], "content": x["content"]} for x in st.session_state["mensajes"][-8:]
            ]
            try:
                r = client_groq.chat.completions.create(model="llama-3.1-8b-instant", messages=hist, temperature=0.5, max_tokens=1000)
                ans = (r.choices[0].message.content or "").strip() or "Sin respuesta."
            except Exception as e:
                ans = f"Error Groq: {e}"
        st.session_state["mensajes"].append({"role": "assistant", "content": ans})
        encolar_voz(ans)
        st.rerun()

with t_ops:
    cm, cn = st.columns(2)
    with cm:
        st.subheader("Misiones")
        nm = st.text_input("Nueva misión", key="in_mis")
        if st.button("Añadir", key="btn_mis") and nm.strip():
            agregar_mision(nm.strip())
            st.rerun()
        if st.button("Limpiar misiones", key="btn_mis_clr"):
            limpiar_misiones()
            st.rerun()
        for mid, tar, est in obtener_misiones():
            st.write(f"- **#{mid}** {tar} ({est})")
    with cn:
        st.subheader("Notas rápidas")
        nn = st.text_input("Nueva nota", key="in_not")
        if st.button("Guardar nota", key="btn_not") and nn.strip():
            st.session_state["notas_rapidas"].append(nn.strip())
            registrar_evento("Nota rápida guardada")
            st.rerun()
        for idx, nt in enumerate(st.session_state["notas_rapidas"], 1):
            st.write(f"{idx}. {nt}")

with t_mod:
    m1, m2 = st.columns(2)
    with m1:
        st.subheader("Alertas y Recordatorio")
        ad = st.number_input("Alerta Dólar máx (0 = off)", min_value=0.0, value=float(st.session_state.get("alerta_dolar_max", 0.0)), step=10.0, key="in_al_dol")
        au = st.number_input("Alerta UF máx (0 = off)", min_value=0.0, value=float(st.session_state.get("alerta_uf_max", 0.0)), step=100.0, key="in_al_uf")
        rh = st.text_input("Hora recordatorio (ej. 18:30)", value=st.session_state.get("recordatorio_hora", ""), key="in_rec_h")
        rt = st.text_input("Texto recordatorio", value=st.session_state.get("recordatorio_texto", ""), key="in_rec_t")
        if st.button("Guardar alertas y recordatorio", use_container_width=True, key="btn_save_al"):
            st.session_state["alerta_dolar_max"] = ad
            st.session_state["alerta_uf_max"] = au
            st.session_state["recordatorio_hora"] = rh.strip()
            st.session_state["recordatorio_texto"] = rt.strip()
            registrar_evento("Alertas y recordatorio actualizados")
            st.success("Guardado.")
        if st.session_state.get("recordatorio_hora") or st.session_state.get("recordatorio_texto"):
            st.info(f"Recordatorio: {st.session_state.get('recordatorio_hora', '')} — {st.session_state.get('recordatorio_texto', '')}")

        st.subheader("Bitácora de sesión")
        for ev in reversed(st.session_state.get("bitacora_sesion", [])[-10:]):
            st.caption(ev)

    with m2:
        st.subheader("Memoria Persistente")
        mk = st.text_input("Clave", key="in_mem_k")
        mv = st.text_input("Dato a recordar", key="in_mem_v")
        c_m1, c_m2 = st.columns(2)
        with c_m1:
            if st.button("Recordar", use_container_width=True, key="btn_mem_add") and mk.strip() and mv.strip():
                jarvis_mem.remember_fact(mk.strip(), mv.strip())
                st.rerun()
        with c_m2:
            if st.button("Borrar memoria", use_container_width=True, key="btn_mem_clr"):
                jarvis_mem.clear_facts()
                st.rerun()
        for k_id, f_txt in jarvis_mem.get_recent_facts(10):
            st.write(f"- **{k_id}:** {f_txt}")

with t_exp:
    busq = st.text_input("Buscar noticias", value="Chile tecnología finanzas", key="in_news")
    for item in obtener_noticias_rss(busq, 5):
        st.markdown(f"- [{item['titulo']}]({item['link']})" if item.get("link") else f"- {item['titulo']}")
    st.markdown("---")
    rep = construir_reporte_texto(indicadores, clima_buin)
    e1, e2, e3 = st.columns(3)
    e1.download_button("Descargar TXT", rep.encode("utf-8"), "reporte_buin.txt", "text/plain", use_container_width=True, key="dl_txt")
    e2.download_button("Descargar PDF", generar_pdf_simple(rep), "reporte_buin.pdf", "application/pdf", use_container_width=True, key="dl_pdf")
    if PIL_AVAILABLE:
        jpg_bytes = generar_tarjeta_jpg(indicadores, clima_buin, COLOR_MAIN)
        e3.download_button("Tarjeta JPG", jpg_bytes, "tarjeta_buin.jpg", "image/jpeg", use_container_width=True, key="dl_jpg")
