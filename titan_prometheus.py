from datetime import datetime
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
        "nombre_prompt": "español",
        "saludo": "Aquí estoy, jefa. U.L.T.R.O.N activo desde Nodo Buin.",
        "sin_motor": "Recibí tu consulta «{orden}» (modo {modo}), pero no respondió ningún motor externo. Revisa GROQ_API_KEY, GEMINI_API_KEY u OPENAI_API_KEY en Secrets.",
    },
    "Inglés": {
        "codigo": "en",
        "nombre_prompt": "inglés (English)",
        "saludo": "Here, boss. U.L.T.R.O.N active from Buin Node.",
        "sin_motor": 'I received "{orden}" ({modo} mode), but no external engine replied right now. Check GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in Secrets.',
    },
    "Portugués": {
        "codigo": "pt",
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

def sintetizar_voz_ultron(texto: str) -> tuple[bytes | None, str]:
    api_key = obtener_secreto("ELEVENLABS_API_KEY")
    voice_id = obtener_secreto("ULTRON_VOICE_ID")
    if not api_key or not voice_id:
        return None, "Falta ELEVENLABS_API_KEY o ULTRON_VOICE_ID en Secrets."
    limpio = re.sub(r"\s+", " ", (texto or "")).strip()[:600]
    if not limpio:
        return None, "Texto vacío para síntesis."

    modelos = [
        obtener_secreto("ELEVENLABS_MODEL_ID", "eleven_multilingual_v2"),
        "eleven_turbo_v2_5",
    ]
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}"
    ultimo_error = "Sin respuesta de ElevenLabs."

    for modelo in modelos:
        if not modelo:
            continue
        try:
            resp = requests.post(
                url,
                headers={
                    "xi-api-key": api_key,
                    "Content-Type": "application/json",
                    "Accept": "audio/mpeg",
                },
                json={
                    "text": limpio,
                    "model_id": modelo,
                    "voice_settings": {
                        "stability": 0.62,
                        "similarity_boost": 0.80,
                        "style": 0.15,
                        "use_speaker_boost": True,
                    },
                },
                timeout=25,
            )
            if resp.status_code == 200 and resp.content:
                return resp.content, "OK"
            detalle = (resp.text or "").strip().replace("\n", " ")[:180]
            ultimo_error = f"ElevenLabs HTTP {resp.status_code} ({modelo}): {detalle}"
        except Exception as exc:
            ultimo_error = f"Error de voz ({modelo}): {exc}"

    return None, ultimo_error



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


@st.cache_data(ttl=180, show_spinner=False)
def consultar_eventos_sismicos(limite: int = 5) -> list[dict]:
    url = (
        "https://earthquake.usgs.gov/fdsnws/event/1/query"
        f"?format=geojson&limit={limite}&orderby=time"
    )
    try:
        resp = requests.get(url, timeout=6)
        if resp.status_code != 200:
            return []
        features = resp.json().get("features", [])
        eventos = []
        for f in features:
            props = f.get("properties", {})
            eventos.append(
                {
                    "mag": props.get("mag"),
                    "lugar": props.get("place") or "Ubicación no informada",
                    "url": props.get("url") or "https://earthquake.usgs.gov",
                }
            )
        return eventos
    except Exception:
        return []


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


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Rojo Oscuro",
        "modo_ultron": MODOS_ULTRON[0],
        "idioma_ultron": "Español",
        "traductor_activo": False,
        "idioma_traduccion": "Inglés",
        "enciclopedia_activa": True,
        "voz_ultron_activa": False,
        "ultimo_audio_bytes": None,
        "ultimo_audio_estado": "",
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
    if not isinstance(st.session_state.get("notas"), list):
        st.session_state["notas"] = []
    if not isinstance(st.session_state.get("misiones"), list):
        st.session_state["misiones"] = []
    if st.session_state.get("acabado") not in ACABADOS_ESTILO:
        st.session_state["acabado"] = "Rojo Oscuro"
    if st.session_state.get("modo_ultron") not in MODOS_ULTRON:
        st.session_state["modo_ultron"] = MODOS_ULTRON[0]
    if st.session_state.get("idioma_ultron") not in IDIOMAS_SOPORTADOS:
        st.session_state["idioma_ultron"] = "Español"
    if st.session_state.get("idioma_traduccion") not in IDIOMAS_SOPORTADOS:
        st.session_state["idioma_traduccion"] = "Inglés"


def aplicar_colores_acabado(estilo: dict) -> None:
    borde = estilo["borde"]
    fondo = estilo["fondo_banner"]
    acento = estilo["texto_acento"]
    boton = estilo["boton"]
    css_linea = (
        "<style>"
        "[data-testid='stSidebar']{border-right:1px solid " + borde + "!important;background-color:#0b0709!important;}"
        "[data-testid='stSidebar'] h4,[data-testid='stSidebar'] label{color:" + acento + "!important;}"
        "[data-testid='stExpander']{border:1px solid " + borde + "!important;border-radius:10px!important;background-color:" + fondo + "!important;}"
        "[data-testid='stExpander'] summary{color:#f8fafc!important;font-weight:700!important;}"
        "[data-testid='stExpander'] summary:hover{color:" + acento + "!important;}"
        ".stButton>button,.stLinkButton>a{border:1px solid " + borde + "!important;background-color:" + fondo + "!important;color:#f8fafc!important;}"
        ".stButton>button:hover,.stLinkButton>a:hover{background-color:" + boton + "!important;border-color:" + acento + "!important;}"
        "[data-testid='stChatInput'] textarea{border-color:" + borde + "!important;}"
        "</style>"
    )
    st.markdown(css_linea, unsafe_allow_html=True)


def render_cabecera(estilo: dict, estado_enlace: str) -> None:
    ahora = obtener_hora_buin().strftime("%d-%m-%Y · %H:%M:%S")
    trad_tag = "TRAD: " + st.session_state.idioma_traduccion.upper() if st.session_state.traductor_activo else "TRAD: OFF"
    enc_tag = "ENC: ON" if st.session_state.enciclopedia_activa else "ENC: OFF"
    voz_tag = "VOZ: ON" if st.session_state.voz_ultron_activa else "VOZ: OFF"
    idioma_tag = st.session_state.idioma_ultron.upper()
    motor_tag = st.session_state.ultimo_motor.upper()

    borde = estilo["borde"]
    fondo = estilo["fondo_banner"]
    acento = estilo["texto_acento"]

    meta_fija = estado_enlace + " · MOTOR: " + motor_tag + " · " + idioma_tag + " · " + enc_tag + " · " + trad_tag + " · " + voz_tag
    hdr_html = (
        "<!DOCTYPE html><html><body style='margin:0;padding:0;background:transparent;font-family:sans-serif;'>"
        "<div style='border:1px solid " + borde + ";background-color:" + fondo + ";border-radius:10px;padding:10px 14px;box-sizing:border-box;'>"
        "<div style='font-size:1.25rem;font-weight:800;text-align:center;color:#f8fafc;'>⚡ U.L.T.R.O.N IA · SALA DE GUERRA</div>"
        "<div id='ultron-clock-line' style='font-size:0.76rem;font-weight:700;text-align:center;color:" + acento + ";margin-top:4px;'>"
        "BUIN · " + ahora + " · " + meta_fija + "</div></div>"
        "<script>(function(){try{var el=document.getElementById('ultron-clock-line');if(!el)return;"
        "var fmt=new Intl.DateTimeFormat('es-CL',{timeZone:'America/Santiago',day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false});"
        "function upd(){try{var p=fmt.formatToParts(new Date());var m={};for(var i=0;i<p.length;i++){m[p[i].type]=p[i].value;}"
        "el.textContent='BUIN · '+m.day+'-'+m.month+'-'+m.year+' · '+m.hour+':'+m.minute+':'+m.second+' · " + meta_fija + "';}catch(e){}}"
        "upd();if(window.__ultronTimer)clearInterval(window.__ultronTimer);window.__ultronTimer=setInterval(upd,1000);}catch(e){}})();</script>"
        "</body></html>"
    )
    components.html(hdr_html, height=78, scrolling=False)


def respuesta_coherente_contingencia(orden: str, modo: str, idioma: str) -> str:
    cfg = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])
    limpio = normalizar_texto_orden(orden)
    if limpio in SALUDOS_SIMPLES:
        return cfg["saludo"]
    return cfg["sin_motor"].format(orden=orden, modo=modo)


def construir_prompt_cerebro(modo: str, idioma: str, contexto_extra: str = "") -> str:
    base_modo = PROMPTS_MODOS.get(modo, "")
    nombre_idioma = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["nombre_prompt"]
    regla_contexto = " Usa los datos verificados entregados sin inventar cifras ni fechas." if contexto_extra else ""
    return PROMPT_ULTRON + " " + base_modo + regla_contexto + " Responde de forma directa y en " + nombre_idioma + "."


def consultar_groq(system_prompt: str, historial: list[dict], orden: str, temperatura: float) -> str | None:
    api_key = obtener_secreto("GROQ_API_KEY")
    if not api_key:
        return None
    modelos = [obtener_secreto("GROQ_MODEL", "llama-3.3-70b-versatile"), "llama-3.1-8b-instant"]
    mensajes = [{"role": "system", "content": system_prompt}]
    for item in historial[-14:]:
        rol_api = "assistant" if item.get("rol") == "asistente" else "user"
        texto = (item.get("texto") or "").strip()
        if texto:
            mensajes.append({"role": rol_api, "content": texto})
    mensajes.append({"role": "user", "content": orden})
    for modelo in modelos:
        if not modelo:
            continue
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
                json={"model": modelo, "messages": mensajes, "temperature": temperatura},
                timeout=20,
            )
            if resp.status_code == 200:
                contenido = resp.json()["choices"][0]["message"]["content"].strip()
                if contenido:
                    return contenido
        except Exception:
            continue
    return None


def consultar_gemini(system_prompt: str, historial: list[dict], orden: str, temperatura: float) -> str | None:
    api_key = obtener_secreto("GEMINI_API_KEY")
    if not api_key:
        return None
    modelos = [obtener_secreto("GEMINI_MODEL", "gemini-2.5-flash"), "gemini-2.0-flash"]
    contents = []
    for item in historial[-14:]:
        rol_gemini = "model" if item.get("rol") == "asistente" else "user"
        texto = (item.get("texto") or "").strip()
        if texto:
            contents.append({"role": rol_gemini, "parts": [{"text": texto}]})
    contents.append({"role": "user", "parts": [{"text": orden}]})
    for modelo in modelos:
        if not modelo:
            continue
        try:
            resp = requests.post(
                "https://generativelanguage.googleapis.com/v1beta/models/" + modelo + ":generateContent?key=" + api_key,
                headers={"Content-Type": "application/json"},
                json={
                    "system_instruction": {"parts": [{"text": system_prompt}]},
                    "contents": contents,
                    "generationConfig": {"temperature": temperatura},
                },
                timeout=20,
            )
            if resp.status_code == 200:
                candidatos = resp.json().get("candidates", [])
                if candidatos:
                    partes = candidatos[0].get("content", {}).get("parts", [])
                    texto_salida = "".join(p.get("text", "") for p in partes).strip()
                    if texto_salida:
                        return texto_salida
        except Exception:
            continue
    return None


def consultar_openai(system_prompt: str, historial: list[dict], orden: str, temperatura: float) -> str | None:
    api_key = obtener_secreto("OPENAI_API_KEY")
    if not api_key:
        return None
    modelo = obtener_secreto("OPENAI_MODEL", "gpt-4o-mini")
    mensajes = [{"role": "system", "content": system_prompt}]
    for item in historial[-14:]:
        rol_api = "assistant" if item.get("rol") == "asistente" else "user"
        texto = (item.get("texto") or "").strip()
        if texto:
            mensajes.append({"role": rol_api, "content": texto})
    mensajes.append({"role": "user", "content": orden})
    try:
        resp = requests.post(
            "https://api.openai.com/v1/chat/completions",
            headers={"Authorization": "Bearer " + api_key, "Content-Type": "application/json"},
            json={"model": modelo, "messages": mensajes, "temperature": temperatura},
            timeout=20,
        )
        if resp.status_code == 200:
            contenido = resp.json()["choices"][0]["message"]["content"].strip()
            if contenido:
                return contenido
    except Exception:
        return None
    return None


def consultar_sin_llave(system_prompt: str, orden: str) -> str | None:
    prompt_completo = (system_prompt + "\n\nConsulta: " + orden).strip()
    try:
        resp = requests.post(
            "https://text.pollinations.ai/",
            headers={"Content-Type": "application/json"},
            json={"messages": [{"role": "system", "content": system_prompt}, {"role": "user", "content": orden}], "model": "openai"},
            timeout=16,
        )
        if resp.status_code == 200:
            texto = (resp.text or "").strip()
            if texto and len(texto) < 4000 and not texto.lstrip().startswith("<"):
                return texto
    except Exception:
        pass
    try:
        url = "https://text.pollinations.ai/" + quote(prompt_completo[:900]) + "?model=openai"
        resp = requests.get(url, timeout=16)
        if resp.status_code == 200:
            texto = (resp.text or "").strip()
            if texto and len(texto) < 4000 and not texto.lstrip().startswith("<"):
                return texto
    except Exception:
        pass
    return None


def responder_ia(orden: str, modo: str, idioma: str, historial: list[dict]) -> tuple[str, str]:
    idioma_cod = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["codigo"]
    contexto_extra = recolectar_contexto_enciclopedico(orden, idioma_cod) if st.session_state.get("enciclopedia_activa", True) else ""
    system_prompt = construir_prompt_cerebro(modo, idioma, contexto_extra)
    orden_enriquecida = orden + "\n\n--- CONTEXTO ---\n" + contexto_extra if contexto_extra else orden
    temperatura = 0.35 if contexto_extra else (0.4 if modo != "Contraste Dramático" else 0.25)

    for fn, tag in (
        (consultar_groq, "Groq"),
        (consultar_gemini, "Gemini"),
        (consultar_openai, "OpenAI"),
        (lambda s, h, o, t: consultar_sin_llave(s, o), "Libre"),
    ):
        salida = fn(system_prompt, historial, orden_enriquecida, temperatura)
        if salida:
            etiqueta = tag + "+Enc" if contexto_extra else tag
            return salida, etiqueta

    if contexto_extra:
        return "Datos recuperados:\n\n" + contexto_extra, "Enciclopedia"
    return respuesta_coherente_contingencia(orden, modo, idioma), "Sin enlace"


def traducir_texto(texto: str, idioma_destino: str, idioma_origen: str = "") -> str:
    limpio = (texto or "").strip()
    if not limpio or (idioma_origen and idioma_origen == idioma_destino):
        return ""
    nombre_destino = IDIOMAS_SOPORTADOS.get(idioma_destino, IDIOMAS_SOPORTADOS["Inglés"])["nombre_prompt"]
    prompt_trad = "Traduce al " + nombre_destino + " con precisión y naturalidad. Devuelve solo la traducción:\n\n" + limpio
    for fn in (consultar_groq, consultar_gemini, consultar_openai):
        trad = fn(prompt_trad, [], limpio, 0.2)
        if trad:
            return trad
    return consultar_sin_llave(prompt_trad, limpio) or ""


def registrar_mensaje_asistente(
    motor: str,
    texto: str,
    traduccion: str = "",
    consulta_origen: str = "",
) -> None:
    st.session_state.mensajes.append({
        "rol": "asistente",
        "emisor": "U.L.T.R.O.N",
        "motor": motor,
        "texto": texto,
        "traduccion": traduccion,
        "consulta_origen": consulta_origen,
    })


def ejecutar_orden_usuario(orden: str, solicitar_presentacion: bool = False) -> None:
    texto_orden = (orden or "").strip()
    if not texto_orden:
        return
    modo = st.session_state.modo_ultron
    idioma = st.session_state.idioma_ultron
    st.session_state.mensajes.append({
        "rol": "usuario",
        "emisor": "Jefa",
        "motor": "",
        "texto": texto_orden,
        "traduccion": "",
        "consulta_origen": "",
    })
    limpia = normalizar_texto_orden(texto_orden)
    if solicitar_presentacion or limpia in FRASES_PRESENTACION:
        respuesta = PROTOCOLO_ULTRON
        motor = "Sistema"
    elif limpia in SALUDOS_SIMPLES:
        respuesta = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["saludo"]
        motor = "Sistema"
    else:
        respuesta, motor = responder_ia(texto_orden, modo, idioma, st.session_state.mensajes[:-1])
    st.session_state.ultimo_motor = motor
    traduccion = (
        traducir_texto(respuesta, st.session_state.idioma_traduccion, idioma)
        if st.session_state.traductor_activo
        else ""
    )
    registrar_mensaje_asistente(motor, respuesta, traduccion, texto_orden)

    if st.session_state.get("voz_ultron_activa", False):
        audio_bytes, estado_voz = sintetizar_voz_ultron(respuesta)
        st.session_state.ultimo_audio_bytes = audio_bytes
        st.session_state.ultimo_audio_estado = estado_voz


def render_bloqueo_acceso() -> None:
    clave_esperada = obtener_secreto("ACCESO_CLAVE") or obtener_secreto("ULTRON_PASS") or CLAVE_ACCESO_DEFECTO
    st.markdown("### 🔐 Control de Acceso · Nodo Buin")
    with st.form("form_acceso_ultron", clear_on_submit=True):
        clave_ingresada = st.text_input("Clave de acceso", type="password")
        if st.form_submit_button("Activar enlace"):
            if clave_ingresada == clave_esperada:
                st.session_state.acceso_ok = True
                st.rerun()
            else:
                st.error("Clave incorrecta.")


def render_sidebar(estado_enlace: str, latencia_ms: int | None) -> None:
    with st.sidebar:
        st.markdown("#### ⚙️ Control del Núcleo")
        _, _, nombre_nodo = obtener_coordenadas_nodo()
        lat_txt = " (" + str(latencia_ms) + " ms)" if latencia_ms is not None else ""
        st.caption(nombre_nodo + " · " + estado_enlace + lat_txt)

        st.session_state.modo_ultron = st.selectbox(
            "Modo de análisis",
            MODOS_ULTRON,
            index=MODOS_ULTRON.index(st.session_state.modo_ultron),
        )
        idiomas_lista = list(IDIOMAS_SOPORTADOS.keys())
        st.session_state.idioma_ultron = st.selectbox(
            "Idioma",
            idiomas_lista,
            index=idiomas_lista.index(st.session_state.idioma_ultron),
        )
        acabados_lista = list(ACABADOS_ESTILO.keys())
        st.session_state.acabado = st.selectbox(
            "Acabado visual",
            acabados_lista,
            index=acabados_lista.index(st.session_state.acabado),
        )

        st.markdown("#### 🔊 Voz U.L.T.R.O.N (ElevenLabs)")
        st.session_state.voz_ultron_activa = st.toggle(
            "Síntesis automática de voz",
            value=st.session_state.voz_ultron_activa,
        )
        tiene_voz = bool(obtener_secreto("ELEVENLABS_API_KEY") and obtener_secreto("ULTRON_VOICE_ID"))
        st.caption("Estado ID: Configurado" if tiene_voz else "Estado ID: Falta ULTRON_VOICE_ID")
        if st.button("🎙️ Probar voz grave", use_container_width=True):
            audio_bytes, estado_voz = sintetizar_voz_ultron(
                "Enlace confirmado, jefa. U.L.T.R.O.N en línea desde el Nodo Buin."
            )
            st.session_state.ultimo_audio_bytes = audio_bytes
            st.session_state.ultimo_audio_estado = estado_voz
            st.rerun()

        if st.session_state.ultimo_audio_bytes:
            st.audio(st.session_state.ultimo_audio_bytes, format="audio/mpeg")
        elif st.session_state.ultimo_audio_estado and st.session_state.ultimo_audio_estado != "OK":
            st.caption(st.session_state.ultimo_audio_estado)

        st.markdown("#### 📚 Enciclopedia & Idioma")
        st.session_state.enciclopedia_activa = st.toggle(
            "Enciclopedia con circuitos (Wiki + Web)",
            value=st.session_state.enciclopedia_activa,
        )
        st.session_state.traductor_activo = st.toggle(
            "Traducción automática",
            value=st.session_state.traductor_activo,
        )
        if st.session_state.traductor_activo:
            st.session_state.idioma_traduccion = st.selectbox(
                "Idioma destino",
                idiomas_lista,
                index=idiomas_lista.index(st.session_state.idioma_traduccion),
            )
              col_reg, col_chat = st.columns([1.05, 2.2])

        with col_reg:
            render_modulos_tacticos(estado_enlace, latencia_ms)
            st.divider()
            render_registro_operativo()

        with col_chat:
            for msg in st.session_state.mensajes:
                rol_ui = "assistant" if msg.get("rol") == "asistente" else "user"
                texto_msg = (msg.get("texto") or "").strip()
                if not texto_msg:
                    continue
                with st.chat_message(rol_ui):
                    if rol_ui == "assistant":
                        st.caption("U.L.T.R.O.N · " + str(msg.get("motor", "IA")))
                    st.write(texto_msg)
                    if msg.get("traduccion"):
                        st.caption("Traducción (" + str(st.session_state.idioma_traduccion) + "):")
                        st.write(msg["traduccion"])

            orden = st.chat_input("Escribe una orden para U.L.T.R.O.N...", key="chat_principal_ultron")
            if orden:
                ejecutar_orden_usuario(orden)
                st.rerun()


def render_modulos_tacticos(estado_enlace: str, latencia_ms: int | None) -> None:
    lat, lon, nombre_nodo = obtener_coordenadas_nodo()

    with st.expander("👁️ Ojo de Dios · osirisai.live", expanded=False):
        st.link_button("Abrir osirisai.live en pestaña nueva", "https://osirisai.live", use_container_width=True)
        st.caption("osirisai.live bloquea la vista embebida en iframe; usa el botón superior para abrirlo.")

    with st.expander("🛰️ Enlace Satelital & Telemetría", expanded=False):
        lat_txt = f"{latencia_ms} ms" if latencia_ms is not None else "N/D"
        st.metric("Estado del enlace", estado_enlace, delta=lat_txt)
        st.caption(f"{nombre_nodo} · LAT {lat} · LON {lon}")
        st.link_button("Rastreo orbital (N2YO)", "https://www.n2yo.com", use_container_width=True)

    with st.expander("🗺️ Mapas Globales (OSM)", expanded=False):
        osm_url = f"https://www.openstreetmap.org/?mlat={lat}&mlon={lon}#map=8/{lat}/{lon}"
        st.link_button("Abrir mapa completo", osm_url, use_container_width=True)
        embed_url = (
            f"https://www.openstreetmap.org/export/embed.html"
            f"?bbox={float(lon)-1.5}%2C{float(lat)-1.2}%2C{float(lon)+1.5}%2C{float(lat)+1.2}&layer=mapnik"
        )
        components.iframe(embed_url, height=280, scrolling=False)

    with st.expander("🌐 Monitoreo de Eventos Mundiales", expanded=False):
        eventos = consultar_eventos_sismicos(5)
        if eventos:
            for ev in eventos:
                mag = ev.get("mag")
                mag_txt = f"M{float(mag):.1f}" if mag is not None else "M?"
                st.markdown(f"- **{mag_txt}** · [{ev['lugar']}]({ev['url']})")
        else:
            st.caption("Sin lecturas sísmicas disponibles en este momento.")


def render_registro_operativo() -> None:
    tab_notas, tab_misiones = st.tabs(["📝 Registro y notas", "🎯 Misiones"])
    with tab_notas:
        with st.form("form_nota", clear_on_submit=True):
            nueva_nota = st.text_input("Guardar nota rápida")
            if st.form_submit_button("Guardar nota") and nueva_nota.strip():
                st.session_state.notas.append(nueva_nota.strip())
        for idx, nota in enumerate(st.session_state.notas):
            c1, c2 = st.columns([6, 1])
            c1.write("• " + nota)
            if c2.button("✕", key="del_nota_" + str(idx)):
                st.session_state.notas.pop(idx)
                st.rerun()

    with tab_misiones:
        with st.form("form_mision", clear_on_submit=True):
            nueva_mision = st.text_input("Nueva misión o rotación")
            if st.form_submit_button("Agregar misión") and nueva_mision.strip():
                st.session_state.misiones.append({"texto": nueva_mision.strip(), "hecha": False})
        for idx, m in enumerate(st.session_state.misiones):
            c1, c2 = st.columns([6, 1])
            marcada = c1.checkbox(m["texto"], value=m["hecha"], key="mision_chk_" + str(idx))
            st.session_state.misiones[idx]["hecha"] = marcada
            if c2.button("✕", key="del_mision_" + str(idx)):
                st.session_state.misiones.pop(idx)
                st.rerun()


def main() -> None:
    try:
        inicializar_estado()
        estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Rojo Oscuro"])
        aplicar_colores_acabado(estilo)

        if not st.session_state.acceso_ok:
            render_bloqueo_acceso()
            return

        online, latencia_ms = verificar_estado_red()
        estado_enlace = "ENLACE ONLINE" if online else "MODO CONTINGENCIA"

        render_sidebar(estado_enlace, latencia_ms)
        render_cabecera(estilo, estado_enlace)

        col_chat, col_reg = st.columns([2.2, 1])

        with col_chat:
            for msg in st.session_state.mensajes:
                rol_ui = "assistant" if msg.get("rol") == "asistente" else "user"
                texto_msg = (msg.get("texto") or "").strip()
                if not texto_msg:
                    continue
                with st.chat_message(rol_ui):
                    if rol_ui == "assistant":
                        st.caption("U.L.T.R.O.N · " + str(msg.get("motor", "IA")))
                    st.write(texto_msg)
                    if msg.get("traduccion"):
                        st.caption("Traducción (" + str(st.session_state.idioma_traduccion) + "):")
                        st.write(msg["traduccion"])

            orden = st.chat_input("Escribe una orden para U.L.T.R.O.N...")
            if orden:
                ejecutar_orden_usuario(orden)
                st.rerun()

        with col_reg:
            render_modulos_tacticos(estado_enlace, latencia_ms)
            st.divider()
            render_registro_operativo()
    except Exception as exc:
        st.error("Error en la ejecución del núcleo: " + str(exc))


if __name__ == "__main__":
    main()
