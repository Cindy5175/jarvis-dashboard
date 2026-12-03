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
    "CIAN TÁCTICO": {"primary": "#00f3ff", "hover": "#0088cc", "bg": "#060913", "grad_start": "#0a1128", "btn_text": "#060913"},
    "ALERTA ROJA": {"primary": "#ff3b3b", "hover": "#b30000", "bg": "#120507", "grad_start": "#26080c", "btn_text": "#120507"},
    "SIGILO VERDE": {"primary": "#39ff14", "hover": "#1f9e08", "bg": "#040d06", "grad_start": "#081c0c", "btn_text": "#040d06"},
    "ÁMBAR NOCTURNO": {"primary": "#ffb000", "hover": "#b87d00", "bg": "#120b03", "grad_start": "#241605", "btn_text": "#120b03"},
}
OPCIONES_TEMA = list(TEMAS_VISUALES.keys())

PROTOCOLO_CONOCIMIENTO_BASE = (
    "Responde con rigor técnico, precisión y claridad en biología, matemáticas y aritmética "
    "(paso a paso), geografía (incluyendo Chile), historia, ciencia y tecnología, cálculos "
    "(fórmulas, variables y unidades) y conocimiento religioso y secular con neutralidad respetuosa."
)

ESTILO_CONVERSACIONAL_BASE = (
    "Habla de forma natural, cercana y fluida como asistente personal de confianza; llama 'jefa' "
    "con naturalidad sin repetirlo en exceso, sin citar entre comillas la pregunta del usuario, "
    "con un toque sutil de chispa e ironía elegante cuando encaje."
)

st.session_state.setdefault("autorizado", False)
st.session_state.setdefault("nucleo_activo", "JARVIS")
st.session_state.setdefault("idioma_sistema", "Español (es-CL)")
st.session_state.setdefault("tema_visual", "CIAN TÁCTICO")
st.session_state.setdefault("capa_radar", "SATELITAL // BUIN")
st.session_state.setdefault("notas_rapidas", [])
st.session_state.setdefault("bitacora_sesion", [])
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
    with st.sidebar:
        st.markdown("---")
        st.subheader("Módulo de Traducción")
        idioma_tr = st.selectbox("Idioma destino", OPCIONES_IDIOMA, key="tr_idioma_ui")
        txt_tr = st.text_area("Texto a traducir", height=95, key="tr_txt_ui")
        if st.button("Traducir", use_container_width=True, key="tr_btn_ui") and txt_tr.strip():
            cfg_tr = IDIOMAS_DISPONIBLES.get(idioma_tr, {})
            nom_tr = cfg_tr.get("nombre", idioma_tr) if isinstance(cfg_tr, dict) else idioma_tr
            cod_tr = cfg_tr.get("code", idioma_tr) if isinstance(cfg_tr, dict) else idioma_tr
            st.session_state["tr_out_ui"] = traducir_texto_ia(txt_tr.strip(), nom_tr, cod_tr)
        if st.session_state.get("tr_out_ui"):
            st.caption("Traducción:")
            st.write(st.session_state["tr_out_ui"])


def obtener_hora_chile():
    return datetime.datetime.now(datetime.timezone(datetime.timedelta(hours=-3)))


def registrar_evento(detalle: str):
    stamp = obtener_hora_chile().strftime("%H:%M:%S")
    st.session_state["bitacora_sesion"].append(f"[{stamp}] {detalle}")
    st.session_state["bitacora_sesion"] = st.session_state["bitacora_sesion"][-25:]


def init_db():
    try:
        conn = sqlite3.connect(fn_db, check_same_thread=False, timeout=5)
        conn.execute("CREATE TABLE IF NOT EXISTS misiones (id INTEGER PRIMARY KEY AUTOINCREMENT, tarea TEXT NOT NULL, estado TEXT DEFAULT 'Pendiente')")
        conn.commit()
        conn.close()
    except Exception:
        pass


init_db()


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
                return {"temp_c": round(float(temp), 1), "condicion": describir_clima_codigo(int(current.get("weather_code", 0)))}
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
                    out.append({"titulo": t_el.text.strip(), "link": (l_el.text or "").strip() if l_el is not None else ""})
    except Exception:
        pass
    return out


def fmt_clp(valor):
    return "$" + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def obtener_saludo_nucleo(nucleo_nombre, etiqueta_idioma=None):
    hora = obtener_hora_chile().hour
    cfg = IDIOMAS_DISPONIBLES.get(etiqueta_idioma or st.session_state.get("idioma_sistema", "Español (es-CL)"), IDIOMAS_DISPONIBLES["Español (es-CL)"])
    base_lang = cfg["code"].split("-")[0].lower()
    pref = f"[{nucleo_nombre}] "
    if base_lang == "en":
        sal = "Good morning" if hora < 12 else ("Good afternoon" if hora < 20 else "Good evening")
        return f"{pref}{sal}, Boss. Buin Node is ready—what are we tackling first?"
    sal = "Buenos días" if hora < 12 else ("Buenas tardes" if hora < 20 else "Buenas noches")
    return random.choice([
        f"{pref}{sal}, jefa. Qué bueno verla por aquí; los servidores ya pensaban que se habían ido de vacaciones sin avisar.",
        f"{pref}{sal}, jefa. Aquí estamos desde Buin, listos para conversar o mover lo que haga falta.",
    ])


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


def renderizar_banner(nucleo, capa, color_main, grad_start, bg_dark):
    ahora = obtener_hora_chile().strftime("%d/%m/%Y %H:%M:%S")
    svg = construir_emblema_svg(color_main, 56)
    html = (
        f'<div style="border:1.5px solid {color_main};background:linear-gradient(135deg,{grad_start} 0%,{bg_dark} 100%);'
        f'padding:14px 18px;border-radius:10px;margin:0 auto 14px auto;max-width:860px;font-family:monospace;color:{color_main};">'
        f'<div style="display:flex;justify-content:space-between;font-size:0.68rem;opacity:0.85;margin-bottom:8px;border-bottom:1px solid {color_main}33;padding-bottom:5px;">'
        f'<span>STARK-HUD // NODO BUIN (-33.73°S, -70.74°W)</span><span>POWER 100% • ARC-CORE LOCKED</span></div>'
        f'<div style="display:flex;align-items:center;justify-content:center;gap:14px;flex-wrap:wrap;">{svg}'
        f'<div style="text-align:left;"><h2 style="margin:0;color:{color_main};font-size:1.5rem;">J.A.R.V.I.S. // {nucleo}</h2>'
        f'<div style="font-size:0.84rem;opacity:0.94;">NODO BUIN, CHILE • {ahora} • {capa}</div></div></div></div>'
    )
    components.html(html, height=118)


def renderizar_globo(capa, color_main):
    html = (
        f'<div style="border:1px solid {color_main};background:#040a17;border-radius:6px;padding:6px;font-family:monospace;color:{color_main};text-align:center;">'
        '<canvas id="holo-globe" width="250" height="100" style="width:100%;height:100px;display:block;"></canvas>'
        f'<div style="font-size:0.65rem;margin-top:4px;">ORBITAL LINK • {capa}</div></div>'
        "<script>(function(){try{"
        'const c=document.getElementById("holo-globe");if(!c)return;const ctx=c.getContext("2d");'
        f'const col={json.dumps(color_main)};let ang=0;'
        "function step(){ang+=0.04;ctx.clearRect(0,0,c.width,c.height);const cx=c.width/2,cy=c.height/2,r=32;"
        "ctx.strokeStyle=col+'66';ctx.lineWidth=1;ctx.beginPath();ctx.arc(cx,cy,r,0,Math.PI*2);ctx.stroke();"
        "ctx.beginPath();ctx.ellipse(cx,cy,Math.abs(Math.cos(ang*0.4))*r+4,r,0,0,Math.PI*2);ctx.stroke();"
        "const ox=cx+Math.cos(ang)*(r+10),oy=cy+Math.sin(ang)*10;"
        "ctx.fillStyle='#39ff14';ctx.beginPath();ctx.arc(ox,oy,3,0,Math.PI*2);ctx.fill();}"
        "if(window.__jGlobe)clearInterval(window.__jGlobe);step();window.__jGlobe=setInterval(step,60);"
        "}catch(e){}})();</script>"
    )
    components.html(html, height=122)


tema = TEMAS_VISUALES.get(st.session_state["tema_visual"], TEMAS_VISUALES["CIAN TÁCTICO"])
COLOR_MAIN, COLOR_HOVER, BG_DARK, GRAD_START, BTN_TEXT = (
    tema["primary"], tema["hover"], tema["bg"], tema["grad_start"], tema["btn_text"]
)

st.markdown(
    f"<style>.stApp{{background:{BG_DARK};color:{COLOR_MAIN};}}"
    f"[data-testid='stSidebar']{{background:{BG_DARK};border-right:1px solid {COLOR_MAIN}44;}}"
    f".stButton>button{{background:{COLOR_MAIN}!important;color:{BTN_TEXT}!important;border:none!important;font-weight:700!important;}}"
    f".stButton>button:hover{{background:{COLOR_HOVER}!important;}}</style>",
    unsafe_allow_html=True,
)

indicadores = obtener_indicadores_chile()
clima_buin = obtener_clima_buin()

if not st.session_state.get("autorizado", False):
    renderizar_banner(st.session_state["nucleo_activo"], st.session_state["capa_radar"], COLOR_MAIN, GRAD_START, BG_DARK)
    _, c_mid, _ = st.columns([1, 2, 1])
    with c_mid:
        pin = st.text_input("PIN de acceso", type="password", key="pin_box")
        if st.button("Desbloquear", use_container_width=True, key="btn_pin"):
            if pin == PIN_SECRETO:
                st.session_state["autorizado"] = True
                st.rerun()
            st.error("PIN incorrecto.")
    st.stop()

st.session_state.setdefault(
    "mensajes",
    [{"role": "assistant", "content": obtener_saludo_nucleo(st.session_state["nucleo_activo"], st.session_state["idioma_sistema"])}],
)

with st.sidebar:
    st.markdown(construir_emblema_svg(COLOR_MAIN, 60), unsafe_allow_html=True)
    st.markdown("### NODO BUIN // IA")
    n_sel = st.selectbox("Núcleo", NUCLEOS_DISPONIBLES, index=NUCLEOS_DISPONIBLES.index(st.session_state["nucleo_activo"]), key="sb_nuc")
    if n_sel != st.session_state["nucleo_activo"]:
        st.session_state["nucleo_activo"] = n_sel
        st.rerun()
    t_sel = st.selectbox("Tema", OPCIONES_TEMA, index=OPCIONES_TEMA.index(st.session_state["tema_visual"]), key="sb_tema")
    if t_sel != st.session_state["tema_visual"]:
        st.session_state["tema_visual"] = t_sel
        st.rerun()
    i_sel = st.selectbox("Idioma", OPCIONES_IDIOMA, index=OPCIONES_IDIOMA.index(st.session_state["idioma_sistema"]), key="sb_lang")
    if i_sel != st.session_state["idioma_sistema"]:
        st.session_state["idioma_sistema"] = i_sel
        st.rerun()
    renderizar_globo(st.session_state["capa_radar"], COLOR_MAIN)
    if st.button("Purgar Chat", use_container_width=True, key="sb_purge"):
        st.session_state["mensajes"] = [{"role": "assistant", "content": obtener_saludo_nucleo(st.session_state["nucleo_activo"], st.session_state["idioma_sistema"])}]
        st.rerun()
    if st.button("Bloquear", use_container_width=True, key="sb_lock"):
        st.session_state["autorizado"] = False
        st.rerun()
    if st.button("Reinicio Total", use_container_width=True, key="sb_reset"):
        st.session_state.clear()
        st.rerun()

render_modulo_traduccion_sidebar()
renderizar_banner(st.session_state["nucleo_activo"], st.session_state["capa_radar"], COLOR_MAIN, GRAD_START, BG_DARK)

c1, c2, c3, c4 = st.columns(4)
c1.metric("DÓLAR OBS", fmt_clp(indicadores["dolar"]))
c2.metric("EURO", fmt_clp(indicadores["euro"]))
c3.metric("UF CHILE", fmt_clp(indicadores["uf"]))
t_buin = f"{clima_buin['temp_c']} °C" if clima_buin.get("temp_c") is not None else "N/D"
c4.metric("CLIMA BUIN", t_buin, clima_buin.get("condicion", ""))

t_chat, t_ops, t_news = st.tabs(["Chat", "Misiones y Notas", "Noticias"])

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
            sys_p = f"Núcleo {st.session_state['nucleo_activo']} en Buin, Chile. Idioma: {cfg_i['nombre']}.\n{ESTILO_CONVERSACIONAL_BASE}\n{PROTOCOLO_CONOCIMIENTO_BASE}"
            hist = [{"role": "system", "content": sys_p}] + [{"role": x["role"], "content": x["content"]} for x in st.session_state["mensajes"][-8:]]
            try:
                r = client_groq.chat.completions.create(model="llama-3.1-8b-instant", messages=hist, temperature=0.5, max_tokens=1000)
                ans = (r.choices[0].message.content or "").strip() or "Sin respuesta."
            except Exception as e:
                ans = f"Error Groq: {e}"
        st.session_state["mensajes"].append({"role": "assistant", "content": ans})
        st.rerun()

with t_ops:
    cm, cn = st.columns(2)
    with cm:
        nm = st.text_input("Nueva misión", key="in_mis")
        if st.button("Añadir", key="btn_mis") and nm.strip():
            agregar_mision(nm.strip())
            st.rerun()
        if st.button("Limpiar", key="btn_mis_clr"):
            limpiar_misiones()
            st.rerun()
        for mid, tar, est in obtener_misiones():
            st.write(f"- **#{mid}** {tar} ({est})")
    with cn:
        nn = st.text_input("Nueva nota", key="in_not")
        if st.button("Guardar nota", key="btn_not") and nn.strip():
            st.session_state["notas_rapidas"].append(nn.strip())
            st.rerun()
        for idx, nt in enumerate(st.session_state["notas_rapidas"], 1):
            st.write(f"{idx}. {nt}")

with t_news:
    busq = st.text_input("Buscar noticias", value="Chile tecnología finanzas", key="in_news")
    for item in obtener_noticias_rss(busq, 5):
        st.markdown(f"- [{item['titulo']}]({item['link']})" if item.get("link") else f"- {item['titulo']}")
