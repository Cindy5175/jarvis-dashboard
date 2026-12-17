import base64
from datetime import datetime
import json
import os
import re
from urllib.parse import quote
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from duckduckgo_search import DDGS
except Exception:
    DDGS = None

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_ACCESO_DEFECTO = "lajefa"
VOZ_HOMBRE_DEFECTO = "onwK4e9ZLuTAKqWW03F9"

PROTOCOLO_ULTRON = (
    "Soy U.L.T.R.O.N, operando desde el Nodo Buin en Chile. Respuesta directa y clara para la jefa."
)

FRASES_PRESENTACION = {
    "presentate",
    "presentate por favor",
    "dime quien eres",
    "quien eres",
    "quien sos",
}

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "locale_voz": "es-CL",
        "nombre_prompt": "español",
        "saludo": "Aquí estoy, jefa. U.L.T.R.O.N activo desde Nodo Buin.",
        "sin_motor": "Recibí tu consulta «{orden}» (modo {modo}), pero no respondió ningún motor externo. Revisa GROQ_API_KEY, GEMINI_API_KEY u OPENAI_API_KEY en Secrets.",
    },
    "Inglés": {
        "codigo": "en",
        "locale_voz": "en-US",
        "nombre_prompt": "inglés (English)",
        "saludo": "Here, boss. U.L.T.R.O.N active from Buin Node.",
        "sin_motor": 'I received "{orden}" ({modo} mode), but no external engine replied right now. Check GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in Secrets.',
    },
    "Portugués": {
        "codigo": "pt",
        "locale_voz": "pt-BR",
        "nombre_prompt": "português (Português)",
        "saludo": "Aqui, chefe. U.L.T.R.O.N ativo a partir do Nó Buin.",
        "sin_motor": 'Recebi "{orden}" ({modo} mode), mas nenhum motor externo respondeu agora. Confira GROQ_API_KEY, GEMINI_API_KEY ou OPENAI_API_KEY nos Secrets.',
    },
}

MODOS_ULTRON = [
    "Biotecnología",
    "Cálculo",
    "Ingeniería",
    "Auditoría y Estrés",
    "Red / OSINT / Automatización",
    "Contraste Dramático",
]

SALUDOS_SIMPLES = {
    "hola",
    "buenas",
    "buenos dias",
    "buenas tardes",
    "buenas noches",
    "ey",
    "hey",
    "que tal",
    "hello",
    "hi",
    "oi",
    "ola",
}

TICKERS_CARTERA = ["VOO", "O", "MCD", "MS", "PG", "JNJ", "KO"]

PROMPT_ULTRON = (
    "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) para la jefa. "
    "Responde con precisión, coherencia y sin rodeos."
)

PROMPTS_MODOS = {
    "Biotecnología": "Aplica rigor científico y biológico cuando corresponda.",
    "Cálculo": "Verifica cifras, lógica y pasos con exactitud.",
    "Ingeniería": "Evalúa estructura, viabilidad y funcionamiento práctico.",
    "Auditoría y Estrés": "Revisa puntos débiles, supuestos y riesgos.",
    "Red / OSINT / Automatización": "Prioriza datos verificables y automatización práctica.",
    "Contraste Dramático": "Sé concisa y directa sin perder coherencia.",
}

ACABADOS_ESTILO = {
    "Rojo Oscuro": {
        "borde": "#991b1b",
        "fondo_banner": "#1f090d",
        "texto_acento": "#f87171",
        "boton": "#7f1d1d",
    },
    "Verde Esmeralda": {
        "borde": "#10b981",
        "fondo_banner": "#064e3b",
        "texto_acento": "#34d399",
        "boton": "#059669",
    },
    "Violeta / Ciber": {
        "borde": "#8b5cf6",
        "fondo_banner": "#1c1230",
        "texto_acento": "#c4b5fd",
        "boton": "#6d28d9",
    },
    "Titanio Oscuro": {
        "borde": "#94a3b8",
        "fondo_banner": "#1e293b",
        "texto_acento": "#e2e8f0",
        "boton": "#475569",
    },
}


def normalizar_texto_orden(texto: str) -> str:
    limpia = (texto or "").lower()
    reemplazos = {
        "á": "a",
        "é": "e",
        "í": "i",
        "ó": "o",
        "ú": "u",
        "ü": "u",
        "ñ": "n",
    }
    for orig, dest in reemplazos.items():
        limpia = limpia.replace(orig, dest)
    limpia = re.sub(r"[^\w\s]", " ", limpia)
    return re.sub(r"\s+", " ", limpia).strip()


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def obtener_hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()


def obtener_coordenadas_nodo() -> tuple[str, str, str]:
    lat = obtener_secreto("NODO_LAT", "-33.7330")
    lon = obtener_secreto("NODO_LON", "-70.7400")
    nombre = obtener_secreto("NODO_NOMBRE", "Nodo Buin · RM, Chile")
    return lat, lon, nombre



@st.cache_data(ttl=30, show_spinner=False)
def verificar_estado_red() -> tuple[bool, int | None]:
    for url in ("https://api.github.com", "https://httpbin.org/status/200"):
        try:
            inicio = datetime.now()
            resp = requests.get(url, timeout=2.5)
            latencia_ms = int((datetime.now() - inicio).total_seconds() * 1000)
            if resp.status_code < 500:
                return True, latencia_ms
        except Exception:
            continue
    return False, None


@st.cache_data(ttl=120, show_spinner=False)
def buscar_wikipedia(consulta: str, idioma_cod: str = "es") -> str:
    termino = quote(consulta.strip())
    if not termino:
        return ""
    for lang in (idioma_cod, "es", "en"):
        url = "https://" + lang + ".wikipedia.org/api/rest_v1/page/summary/" + termino
        try:
            resp = requests.get(url, headers={"User-Agent": "ULTRON-NodoBuin/1.0"}, timeout=4)
            if resp.status_code == 200:
                data = resp.json()
                extracto = (data.get("extract") or "").strip()
                titulo = (data.get("title") or consulta).strip()
                if extracto and data.get("type") != "disambiguation":
                    return "[Wikipedia (" + lang + ") · " + titulo + "]: " + extracto[:900]
        except Exception:
            continue
    return ""


@st.cache_data(ttl=120, show_spinner=False)
def buscar_web_duckduckgo(consulta: str, max_resultados: int = 4) -> str:
    if DDGS is None:
        return ""
    limpia = re.sub(r"\s+", " ", consulta).strip()
    if not limpia:
        return ""
    try:
        lineas = []
        with DDGS() as ddgs:
            for item in ddgs.text(limpia, max_results=max_resultados):
                titulo = (item.get("title") or "").strip()
                cuerpo = (item.get("body") or "").strip()
                enlace = (item.get("href") or "").strip()
                if titulo or cuerpo:
                    lineas.append("- " + titulo + ": " + cuerpo + " (" + enlace + ")")
        return "\n".join(lineas)
    except Exception:
        return ""


@st.cache_data(ttl=90, show_spinner=False)
def consultar_precio_ticker(ticker: str) -> str:
    simbolo = quote(ticker.strip().upper())
    if not simbolo:
        return ""
    url = "https://query1.finance.yahoo.com/v8/finance/chart/" + simbolo + "?interval=1d&range=5d"
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=5)
        if resp.status_code == 200:
            meta = (resp.json().get("chart", {}).get("result") or [{}])[0].get("meta", {})
            precio = meta.get("regularMarketPrice")
            prev_close = meta.get("chartPreviousClose") or meta.get("previousClose")
            moneda = meta.get("currency", "USD")
            if precio is not None:
                var_txt = ""
                if prev_close:
                    diff = ((float(precio) - float(prev_close)) / float(prev_close)) * 100
                    var_txt = " (" + ("+" if diff >= 0 else "") + f"{diff:.2f}%)"
                return simbolo + ": " + f"{float(precio):.2f}" + " " + str(moneda) + var_txt
    except Exception:
        pass
    return ""


def recolectar_contexto_enciclopedico(orden: str, idioma_cod: str = "es") -> str:
    limpia = orden.strip()
    clave_norm = normalizar_texto_orden(limpia)
    if not limpia or clave_norm in SALUDOS_SIMPLES or clave_norm in FRASES_PRESENTACION:
        return ""

    partes = []
    tokens = {t.upper().strip(".,:;!?()[]{}") for t in limpia.split()}
    tickers_detectados = [t for t in TICKERS_CARTERA if t in tokens]
    if tickers_detectados:
        cotizaciones = [c for c in (consultar_precio_ticker(t) for t in tickers_detectados) if c]
        if cotizaciones:
            partes.append("[Yahoo Finance]:\n" + "\n".join("- " + c for c in cotizaciones))

    wiki = buscar_wikipedia(limpia, idioma_cod=idioma_cod)
    if wiki:
        partes.append(wiki)

    web = buscar_web_duckduckgo(limpia, max_resultados=4)
    if web:
        partes.append("[DuckDuckGo]:\n" + web)

    return "\n\n".join(partes)


def preparar_texto_voz(texto: str, max_chars: int = 450) -> str:
    limpio = re.sub(r"[*`#_~>|]+", " ", texto or "")
    limpio = re.sub(r"https?://\S+", " ", limpio)
    limpio = re.sub(r"\s+", " ", limpio).strip()
    if len(limpio) > max_chars:
        limpio = limpio[:max_chars].rsplit(" ", 1)[0].strip() + "."
    return limpio


def sintetizar_voz_elevenlabs(texto: str) -> bytes | None:
    api_key = obtener_secreto("ELEVENLABS_API_KEY")
    if not api_key:
        return None
    voz_id = obtener_secreto("ELEVENLABS_VOICE_ID", VOZ_HOMBRE_DEFECTO) or VOZ_HOMBRE_DEFECTO
    modelo_id = obtener_secreto("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2")
    texto_voz = preparar_texto_voz(texto, max_chars=450)
    if not texto_voz:
        return None
    try:
        resp = requests.post(
            "https://api.elevenlabs.io/v1/text-to-speech/" + quote(voz_id),
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            json={
                "text": texto_voz,
                "model_id": modelo_id,
                "voice_settings": {
                    "stability": 0.62,
                    "similarity_boost": 0.80,
                    "style": 0.15,
                    "use_speaker_boost": True,
                },
            },
            timeout=18,
        )
        if resp.status_code == 200 and resp.content:
            return resp.content
    except Exception:
        return None
    return None


def reproducir_voz_navegador(texto: str, locale: str, nonce: int) -> None:
    texto_voz = preparar_texto_voz(texto, max_chars=500)
    if not texto_voz:
        return
    payload_txt = json.dumps(texto_voz, ensure_ascii=False)
    payload_loc = json.dumps(locale, ensure_ascii=False)
    html_voz = (
        "<!DOCTYPE html><html><body style='margin:0;padding:0;background:transparent;'>"
        "<script>(function(){try{if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        "var utter=new SpeechSynthesisUtterance(" + payload_txt + ");"
        "utter.lang=" + payload_loc + ";utter.pitch=0.78;utter.rate=0.96;utter.volume=1.0;"
        "var maleHints=['male','hombre','jorge','diego','carlos','antonio','mateo','pablo','raul','ricardo','daniel','david','alex'];"
        "function pickMale(){var voices=window.speechSynthesis.getVoices()||[];"
        "var langPrefix=(" + payload_loc + ").split('-')[0].toLowerCase();"
        "var sameLang=voices.filter(function(v){return (v.lang||'').toLowerCase().startsWith(langPrefix);});"
        "for(var i=0;i<sameLang.length;i++){var n=(sameLang[i].name||'').toLowerCase();"
        "for(var h=0;h<maleHints.length;h++){if(n.indexOf(maleHints[h])!==-1)return sameLang[i];}}"
        "return sameLang[0]||voices[0]||null;}"
        "var v=pickMale();if(v)utter.voice=v;"
        "window.speechSynthesis.speak(utter);}catch(e){}})();</script>"
        "</body></html>"
    )
    components.html(html_voz, height=0, scrolling=False)
    st.caption("🎙️ Voz masculina del navegador · #" + str(nonce))


def emitir_voz_hombre(texto: str, idioma: str, nonce: int) -> None:
    audio_mp3 = sintetizar_voz_elevenlabs(texto)
    if audio_mp3:
        b64 = base64.b64encode(audio_mp3).decode("ascii")
        st.markdown(
            f'<audio autoplay controls style="width:100%;height:32px;margin-top:4px;"><source src="data:audio/mpeg;base64,{b64}" type="audio/mpeg"></audio>',
            unsafe_allow_html=True,
        )
        return
    locale = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["locale_voz"]
    reproducir_voz_navegador(texto, locale, nonce)


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Rojo Oscuro",
        "modo_ultron": MODOS_ULTRON[0],
        "idioma_ultron": "Español",
        "traductor_activo": False,
        "idioma_traduccion": "Inglés",
        "enciclopedia_activa": True,
        "voz_hombre_activa": False,
        "voz_auto_respuesta": False,
        "msg_voz_idx": None,
        "voz_nonce": 0,
        "ultimo_motor": "IA",
        "mensajes": [],
        "notas": [],
        "misiones": [],
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    if not isinstance(st.session_state.get("mensajes"), list):
        st.session_state["mensajes"] = []
