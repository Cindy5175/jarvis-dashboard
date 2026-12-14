from datetime import datetime
import hashlib
import json
import os
import re
from urllib.parse import quote
from zoneinfo import ZoneInfo
import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_ACCESO_DEFECTO = "lajefa"

PROTOCOLO_GENERAL_ULTRON = (
    "Protocolo de presentación activado. Soy U.L.T.R.O.N, operando desde el Nodo Buin en Chile. "
    "Analizo con claridad, voy al grano y respondo con criterio. El núcleo está en línea. ¿Qué vamos a resolver?"
)

PROTOCOLO_ZIPA = (
    "Sub-núcleo ZIPA en línea desde Nodo Buin. Apoyo táctico, síntesis clara y ejecución directa bajo las órdenes de la jefa."
)

TEXTOS_PRESENTACION = {PROTOCOLO_GENERAL_ULTRON, PROTOCOLO_ZIPA}

FRASES_PRESENTACION = {
    "presentate", "preséntate", "dime quien eres", "dime quién eres", "quien eres", "quién eres",
}

NUCLEOS_DISPONIBLES = ["U.L.T.R.O.N", "ZIPA"]

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "nombre_prompt": "español",
        "locale_voz": "es-CL",
        "saludo": "Aquí estoy, jefa. Activo con {emisor} desde Nodo Buin. ¿En qué te ayudo?",
        "sin_motor": "Recibí tu consulta «{orden}» ({emisor} · modo {modo}), pero no respondió ningún motor externo. Revisa GROQ_API_KEY, GEMINI_API_KEY u OPENAI_API_KEY en Secrets.",
    },
    "Inglés": {
        "codigo": "en",
        "nombre_prompt": "inglés (English)",
        "locale_voz": "en-US",
        "saludo": "I am here, boss. Active with {emisor} from Buin Node. How can I help?",
        "sin_motor": "I received \"{orden}\" ({emisor} · {modo} mode), but no external engine replied right now. Check GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in Secrets.",
    },
    "Portugués": {
        "codigo": "pt",
        "nombre_prompt": "português (Português)",
        "locale_voz": "pt-BR",
        "saludo": "Estou aqui, chefe. Ativo com {emisor} a partir do Nó Buin. Como posso ajudar?",
        "sin_motor": "Recebi \"{orden}\" ({emisor} · modo {modo}), mas nenhum motor externo respondeu agora. Confira GROQ_API_KEY, GEMINI_API_KEY ou OPENAI_API_KEY nos Secrets.",
    },
}

MODOS_ULTRON = [
    "Biotecnología", "Cálculo", "Ingeniería",
    "Auditoría y Estrés", "Red / OSINT / Automatización", "Contraste Dramático",
]

PERFILES_VOZ = ["Auto masculina", "Cualquiera del idioma"]

SALUDOS_SIMPLES = {
    "hola", "buenas", "buenos días", "buenos dias", "buenas tardes", "buenas noches",
    "ey", "hey", "qué tal", "que tal", "hello", "hi", "oi", "olá", "ola",
}

TICKERS_CARTERA = ["VOO", "O", "MCD", "MS", "PG", "JNJ", "KO"]

PROMPTS_NUCLEO = {
    "U.L.T.R.O.N": "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile). Responde con precisión, coherencia y naturalidad a cualquier pregunta o tarea de la jefa.",
    "ZIPA": "Eres ZIPA, el sub-núcleo táctico y analítico en el Nodo Buin (Chile), trabajando bajo las órdenes de la jefa. Responde con claridad y orden.",
}

PROMPTS_MODOS = {
    "Biotecnología": "Aplica rigor científico y biológico cuando corresponda.",
    "Cálculo": "Verifica cifras, lógica y pasos con exactitud.",
    "Ingeniería": "Evalúa estructura, viabilidad y funcionamiento práctico.",
    "Auditoría y Estrés": "Revisa puntos débiles, supuestos y riesgos.",
    "Red / OSINT / Automatización": "Prioriza datos verificables y automatización práctica.",
    "Contraste Dramático": "Sé concisa y directa sin perder coherencia.",
}

ACABADOS_ESTILO = {
    "Verde Metálico": {"borde": "#10b981", "fondo_banner": "#064e3b", "texto_acento": "#34d399", "boton": "#059669"},
    "Rojo Metálico": {"borde": "#ef4444", "fondo_banner": "#7f1d1d", "texto_acento": "#f87171", "boton": "#dc2626"},
    "Titanio Oscuro": {"borde": "#94a3b8", "fondo_banner": "#1e293b", "texto_acento": "#e2e8f0", "boton": "#475569"},
}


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
        url = f"https://{lang}.wikipedia.org/api/rest_v1/page/summary/{termino}"
        try:
            resp = requests.get(url, headers={"User-Agent": "ULTRON-NodoBuin/1.0"}, timeout=4)
            if resp.status_code == 200:
                data = resp.json()
                extracto = (data.get("extract") or "").strip()
                titulo = (data.get("title") or consulta).strip()
                if extracto and data.get("type") != "disambiguation":
                    return f"[Wikipedia ({lang}) · {titulo}]: {extracto[:900]}"
        except Exception:
            continue
    return ""


@st.cache_data(ttl=120, show_spinner=False)
def buscar_web_duckduckgo(consulta: str, max_resultados: int = 4) -> str:
    limpia = re.sub(r"\s+", " ", consulta).strip()
    if not limpia:
        return ""
    try:
        from duckduckgo_search import DDGS
        lineas = []
        with DDGS() as ddgs:
            for item in ddgs.text(limpia, max_results=max_resultados):
                titulo = (item.get("title") or "").strip()
                cuerpo = (item.get("body") or "").strip()
                enlace = (item.get("href") or "").strip()
                if titulo or cuerpo:
                    lineas.append(f"- {titulo}: {cuerpo} ({enlace})")
        return "\n".join(lineas)
    except Exception:
        return ""


@st.cache_data(ttl=90, show_spinner=False)
def consultar_precio_ticker(ticker: str) -> str:
    simbolo = quote(ticker.strip().upper())
    if not simbolo:
        return ""
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{simbolo}?interval=1d&range=5d"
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
                    var_txt = f" ({diff:+.2f}%)"
                return f"{simbolo}: {float(precio):.2f} {moneda}{var_txt}"
    except Exception:
        pass
    return ""


def recolectar_contexto_enciclopedico(orden: str, idioma_cod: str = "es") -> str:
    limpia = orden.strip()
    clave_norm = limpia.lower().rstrip("!¡.¿?")
    if not limpia or clave_norm in SALUDOS_SIMPLES or clave_norm in FRASES_PRESENTACION:
        return ""
    partes = []
    tokens = {t.upper().strip(".,:;!?()[]{}") for t in limpia.split()}
    tickers_detectados = [t for t in TICKERS_CARTERA if t in tokens]
    if tickers_detectados:
        cotizaciones = [c for c in (consultar_precio_ticker(t) for t in tickers_detectados) if c]
        if cotizaciones:
            partes.append("[Yahoo Finance]:\n" + "\n".join(f"- {c}" for c in cotizaciones))
    wiki = buscar_wikipedia(limpia, idioma_cod=idioma_cod)
    if wiki:
        partes.append(wiki)
    web = buscar_web_duckduckgo(limpia, max_resultados=4)
    if web:
        partes.append(f"[DuckDuckGo]:\n{web}")
    return "\n\n".join(partes)


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Verde Metálico",
        "nucleo_activo": "U.L.T.R.O.N",
        "modo_ultron": MODOS_ULTRON[0],
        "idioma_ultron": "Español",
        "traductor_activo": False,
        "idioma_traduccion": "Inglés",
        "enciclopedia_activa": True,
        "voz_grave": True,
        "perfil_voz": "Auto masculina",
        "voz_navegador_pendiente": None,
        "voz_locale_pendiente": "es-CL",
        "ultimo_voz_hash": "",
        "ultimo_turno_key": "",
        "ultimo_motor": "IA",
        "mensajes": [
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "motor": "Sistema",
                "texto": PROTOCOLO_GENERAL_ULTRON,
                "traduccion": "",
                "consulta_origen": "",
            }
        ],
        "notas": [],
        "misiones": [],
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    nucleo_actual = st.session_state.get("nucleo_activo", "U.L.T.R.O.N")
    if nucleo_actual not in NUCLEOS_DISPONIBLES:
        nucleo_actual = "U.L.T.R.O.N"
    st.session_state["nucleo_activo"] = nucleo_actual

    modo_actual = st.session_state.get("modo_ultron", MODOS_ULTRON[0])
    if modo_actual not in MODOS_ULTRON:
        modo_actual = MODOS_ULTRON[0]
    st.session_state["modo_ultron"] = modo_actual

    idioma_actual = st.session_state.get("idioma_ultron", "Español")
    if idioma_actual not in IDIOMAS_SOPORTADOS:
        idioma_actual = "Español"
    st.session_state["idioma_ultron"] = idioma_actual

    trad_actual = st.session_state.get("idioma_traduccion", "Inglés")
    if trad_actual not in IDIOMAS_SOPORTADOS:
        trad_actual = "Inglés"
    st.session_state["idioma_traduccion"] = trad_actual

    perfil_actual = st.session_state.get("perfil_voz", "Auto masculina")
    if perfil_actual not in PERFILES_VOZ:
        perfil_actual = "Auto masculina"
    st.session_state["perfil_voz"] = perfil_actual


def aplicar_colores_acabado(estilo: dict) -> None:
    borde = estilo["borde"]
    fondo = estilo["fondo_banner"]
    acento = estilo["texto_acento"]
    boton = estilo["boton"]
    css_linea = (
        f"<style>"
        f".stButton>button{{border:1px solid {borde}!important;background-color:{fondo}!important;color:#f8fafc!important;}}"
        f".stButton>button:hover{{background-color:{boton}!important;border-color:{acento}!important;}}"
        f"[data-testid='stSidebar'] h4,[data-testid='stSidebar'] label{{color:{acento}!important;}}"
        f"[data-testid='stChatInput'] textarea{{border-color:{borde}!important;}}"
        f"</style>"
    )
    st.markdown(css_linea, unsafe_allow_html=True)


def render_cabecera(estilo: dict, estado_enlace: str) -> None:
    ahora = obtener_hora_buin().strftime("%d-%m-%Y · %H:%M:%S")
    trad_tag = f"TRAD: {st.session_state.idioma_traduccion.upper()}" if st.session_state.traductor_activo else "TRAD: OFF"
    enc_tag = "ENC: ON" if st.session_state.enciclopedia_activa else "ENC: OFF"
    voz_tag = "ACTIVA" if st.session_state.voz_grave else "SILENCIO"
    idioma_tag = st.session_state.idioma_ultron.upper()
    nucleo_tag = st.session_state.nucleo_activo
    motor_tag = st.session_state.ultimo_motor.upper()

    borde = estilo["borde"]
    fondo = estilo["fondo_banner"]
    acento = estilo["texto_acento"]

    meta_fija = f"{estado_enlace} · MOTOR: {motor_tag} · {idioma_tag} · {enc_tag} · {trad_tag} · VOZ: {voz_tag}"
    hdr_html = (
        f"<!DOCTYPE html><html><body style='margin:0;padding:0;background:transparent;font-family:sans-serif;'>"
        f"<div style='border:1px solid {borde};background-color:{fondo};border-radius:10px;padding:10px 14px;box-sizing:border-box;'>"
        f"<div style='font-size:1.25rem;font-weight:800;text-align:center;color:#f8fafc;'>⚡ U.L.T.R.O.N IA · {nucleo_tag}</div>"
        f"<div id='ultron-clock-line' style='font-size:0.76rem;font-weight:700;text-align:center;color:{acento};margin-top:4px;'>"
        f"BUIN · {ahora} · {meta_fija}</div></div>"
        f"<script>(function(){{try{{var el=document.getElementById('ultron-clock-line');if(!el)return;"
        f"var fmt=new Intl.DateTimeFormat('es-CL',{{timeZone:'America/Santiago',day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}});"
        f"function upd(){{try{{var p=fmt.formatToParts(new Date());var m={{}};for(var i=0;i<p.length;i++){{m[p[i].type]=p[i].value;}}"
        f"el.textContent='BUIN · '+m.day+'-'+m.month+'-'+m.year+' · '+m.hour+':'+m.minute+':'+m.second+' · {meta_fija}';}}catch(e){{}}}}"
        f"upd();if(window.__ultronTimer)clearInterval(window.__ultronTimer);window.__ultronTimer=setInterval(upd,1000);}}catch(e){{}}}})();</script>"
        f"</body></html>"
    )
    components.html(hdr_html, height=78, scrolling=False)


def preparar_texto_voz(texto: str) -> str:
    limpio = re.sub(r"\[[^\]]*\]", " ", texto or "")
    limpio = limpio.replace("U.L.T.R.O.N", "Ultrón").replace("ZIPA", "Zipa").replace("«", "").replace("»", "")
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:900]


def reproducir_voz_navegador(texto: str, voz_grave: bool, locale: str = "es-CL", perfil_voz: str = "Auto masculina", forzar: bool = False) -> None:
    limpio = preparar_texto_voz(texto)
    if not limpio:
        return
    huella = hashlib.md5(f"{limpio}|{locale}|{voz_grave}|{perfil_voz}".encode("utf-8")).hexdigest()
    if not forzar and st.session_state.get("ultimo_voz_hash") == huella:
        return
    st.session_state["ultimo_voz_hash"] = huella

    prefijo_lang = (locale or "es-CL").split("-")[0].lower()
    pitch = 0.68 if voz_grave else 1.05
    rate = 0.94 if voz_grave else 1.04
    buscar_masculina = perfil_voz == "Auto masculina"
    payload = json.dumps({
        "texto": limpio,
        "locale": locale,
        "prefijo": prefijo_lang,
        "pitch": pitch,
        "rate": rate,
        "masculina": buscar_masculina,
        "nonce": huella[:8],
    })
    html = (
        "<!DOCTYPE html><html><body><script>(function(){try{if(!('speechSynthesis' in window))return;"
        f"var cfg={payload};if(window.__ultronLastNonce===cfg.nonce)return;window.__ultronLastNonce=cfg.nonce;"
        "window.speechSynthesis.cancel();"
        "var u=new SpeechSynthesisUtterance(cfg.texto);u.lang=cfg.locale;u.pitch=cfg.pitch;u.rate=cfg.rate;"
        "function pickVoice(){var v=window.speechSynthesis.getVoices()||[];"
        "var porLang=v.filter(function(x){return x.lang&&x.lang.toLowerCase().indexOf(cfg.prefijo)===0;});"
        "var pool=porLang.length?porLang:v;"
        "if(cfg.masculina){for(var i=0;i<pool.length;i++){if(/(male|jorge|diego|carlos|enrique|pablo|mateo|alex|daniel|raul|jordi)/i.test(pool[i].name||''))return pool[i];}}"
        "return pool[0]||null;}"
        "function speakNow(){var chosen=pickVoice();if(chosen)u.voice=chosen;window.speechSynthesis.speak(u);}"
        "if((window.speechSynthesis.getVoices()||[]).length>0){speakNow();}else{window.speechSynthesis.onvoiceschanged=speakNow;setTimeout(speakNow,250);}"
        "}catch(e){}})();</script></body></html>"
    )
    components.html(html, height=1)


def respuesta_coherente_contingencia(orden: str, modo: str, idioma: str, emisor: str) -> str:
    cfg = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])
    limpio = orden.strip().lower().rstrip("!¡.¿?")
    if limpio in SALUDOS_SIMPLES:
        return cfg["saludo"].format(emisor=emisor)
    return cfg["sin_motor"].format(orden=orden, emisor=emisor, modo=modo)


def construir_prompt_cerebro(modo: str, idioma: str, emisor: str, contexto_extra: str = "") -> str:
    base_nucleo = PROMPTS_NUCLEO.get(emisor, PROMPTS_NUCLEO["U.L.T.R.O.N"])
    base_modo = PROMPTS_MODOS.get(modo, "")
    nombre_idioma = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["nombre_prompt"]
    regla_contexto = " Usa los datos verificados entregados sin inventar cifras ni fechas." if contexto_extra else ""
    return f"{base_nucleo} {base_modo}{regla_contexto} Responde una sola vez de forma directa y en {nombre_idioma}."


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
                headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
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
                f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={api_key}",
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
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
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
    prompt_completo = f"{system_prompt}\n\nConsulta: {orden}".strip()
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
        url = f"https://text.pollinations.ai/{quote(prompt_completo[:900])}?model=openai"
        resp = requests.get(url, timeout=16)
        if resp.status_code == 200:
            texto = (resp.text or "").strip()
            if texto and len(texto) < 4000 and not texto.lstrip().startswith("<"):
                return texto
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
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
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
    prompt_completo = f"{system_prompt}\n\nConsulta: {orden}".strip()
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
        url = f"https://text.pollinations.ai/{quote(prompt_completo[:900])}?model=openai"
        resp = requests.get(url, timeout=16)
        if resp.status_code == 200:
            texto = (resp.text or "").strip()
            if texto and len(texto) < 4000 and not texto.lstrip().startswith("<"):
                return texto
    except Exception:
        pass
    return None


def responder_ia(orden: str, modo: str, idioma: str, emisor: str, historial: list[dict]) -> tuple[str, str]:
    idioma_cod = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["codigo"]
    contexto_extra = recolectar_contexto_enciclopedico(orden, idioma_cod) if st.session_state.get("enciclopedia_activa", True) else ""
    system_prompt = construir_prompt_cerebro(modo, idioma, emisor, contexto_extra)
    orden_enriquecida = f"{orden}\n\n--- CONTEXTO ---\n{contexto_extra}" if contexto_extra else orden
    temperatura = 0.35 if contexto_extra else (0.4 if modo != "Contraste Dramático" else 0.25)

    for fn, tag in ((consultar_groq, "Groq"), (consultar_gemini, "Gemini"), (consultar_openai, "OpenAI"), (lambda s, h, o, t: consultar_sin_llave(s, o), "Libre")):
        salida = fn(system_prompt, historial, orden_enriquecida, temperatura)
        if salida:
            etiqueta = f"{tag}+Enc" if contexto_extra else tag
            return salida, etiqueta

    if contexto_extra:
        return f"Datos recuperados:\n\n{contexto_extra}", "Enciclopedia"
    return respuesta_coherente_contingencia(orden, modo, idioma, emisor), "Sin enlace"


def traducir_texto(texto: str, idioma_destino: str, idioma_origen: str = "") -> str:
    limpio = (texto or "").strip()
    if not limpio or (idioma_origen and idioma_origen == idioma_destino):
        return ""
    nombre_destino = IDIOMAS_SOPORTADOS.get(idioma_destino, IDIOMAS_SOPORTADOS["Inglés"])["nombre_prompt"]
    prompt_trad = f"Traduce al {nombre_destino} con precisión y naturalidad. Devuelve solo la traducción:\n\n{limpio}"
    for fn in (consultar_groq, consultar_gemini, consultar_openai):
        trad = fn(prompt_trad, [], limpio, 0.2)
        if trad:
            return trad
    return consultar_sin_llave(prompt_trad, limpio) or ""


def activar_voz_para_texto(texto: str, idioma: str) -> None:
    locale = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["locale_voz"]
    if not st.session_state.voz_grave:
        st.session_state.voz_navegador_pendiente = None
        return
    st.session_state.voz_navegador_pendiente = texto
    st.session_state.voz_locale_pendiente = locale


def registrar_mensaje_asistente(emisor: str, motor: str, texto: str, traduccion: str = "", consulta_origen: str = "", evitar_duplicado_presentacion: bool = False) -> bool:
    saludos_posibles = {cfg["saludo"].format(emisor=emisor) for cfg in IDIOMAS_SOPORTADOS.values()}
    if evitar_duplicado_presentacion and texto in TEXTOS_PRESENTACION:
        for m in reversed(st.session_state.mensajes[-4:]):
            if m.get("rol") == "asistente" and m.get("texto") == texto:
                return False
    if texto in saludos_posibles:
        for m in reversed(st.session_state.mensajes[-3:]):
            if m.get("rol") == "asistente" and m.get("texto") == texto:
                return False
    st.session_state.mensajes.append({"rol": "asistente", "emisor": emisor, "motor": motor, "texto": texto, "traduccion": traduccion, "consulta_origen": consulta_origen})
    return True


def ejecutar_orden_usuario(orden: str) -> None:
    texto_orden = (orden or "").strip()
    if not texto_orden:
        return

    emisor = st.session_state.nucleo_activo
    modo = st.session_state.modo_ultron
    idioma = st.session_state.idioma_ultron
    limpia = texto_orden.lower().rstrip("!¡.¿?")

    ahora_seg = int(obtener_hora_buin().timestamp())
    turno_key = f"{emisor}|{idioma}|{limpia}|{ahora_seg // 3}"
    if limpia in SALUDOS_SIMPLES or limpia in FRASES_PRESENTACION:
        if st.session_state.get("ultimo_turno_key") == turno_key:
            return
        st.session_state["ultimo_turno_key"] = turno_key

    st.session_state.mensajes.append({"rol": "usuario", "emisor": "Jefa", "motor": "", "texto": texto_orden, "traduccion": "", "consulta_origen": ""})

    if limpia in FRASES_PRESENTACION:
        respuesta = PROTOCOLO_ZIPA if emisor == "ZIPA" else PROTOCOLO_GENERAL_ULTRON
        motor = "Sistema"
    elif limpia in SALUDOS_SIMPLES:
        respuesta = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["saludo"].format(emisor=emisor)
        motor = "Sistema"
    else:
        respuesta, motor = responder_ia(texto_orden, modo, idioma, emisor, st.session_state.mensajes[:-1])

    st.session_state.ultimo_motor = motor
    traduccion = traducir_texto(respuesta, st.session_state.idioma_traduccion, idioma) if st.session_state.traductor_activo else ""
    agregado = registrar_mensaje_asistente(emisor, motor, respuesta, traduccion, texto_orden, limpia in FRASES_PRESENTACION)
    if agregado:
        activar_voz_para_texto(respuesta, idioma)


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
        lat_txt = f" ({latencia_ms} ms)" if latencia_ms is not None else ""
        st.caption(f"{nombre_nodo} · {estado_enlace}{lat_txt}")

        st.session_state.nucleo_activo = st.selectbox("Núcleo activo", NUCLEOS_DISPONIBLES, index=NUCLEOS_DISPONIBLES.index(st.session_state.nucleo_activo))
        st.session_state.modo_ultron = st.selectbox("Modo de análisis", MODOS_ULTRON, index=MODOS_ULTRON.index(st.session_state.modo_ultron))
        idiomas_lista = list(IDIOMAS_SOPORTADOS.keys())
        st.session_state.idioma_ultron = st.selectbox("Idioma", idiomas_lista, index=idiomas_lista.index(st.session_state.idioma_ultron))
        st.session_state.acabado = st.selectbox("Acabado visual", list(ACABADOS_ESTILO.keys()), index=list(ACABADOS_ESTILO.keys()).index(st.session_state.acabado))

        st.markdown("#### 📚 Enciclopedia & Voz")
        st.session_state.enciclopedia_activa = st.toggle("Enciclopedia con circuitos (Wiki + Web)", value=st.session_state.enciclopedia_activa)
        st.session_state.traductor_activo = st.toggle("Traducción automática", value=st.session_state.traductor_activo)
        if st.session_state.traductor_activo:
            st.session_state.idioma_traduccion = st.selectbox("Idioma destino", idiomas_lista, index=idiomas_lista.index(st.session_state.idioma_traduccion))

        st.session_state.voz_grave = st.toggle("Voz activa", value=st.session_state.voz_grave)
        st.session_state.perfil_voz = st.selectbox("Perfil de voz", PERFILES_VOZ, index=PERFILES_VOZ.index(st.session_state.perfil_voz))

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Preséntate", use_container_width=True):
                ejecutar_orden_usuario("preséntate")
                st.rerun()
        with col2:
            if st.button("Limpiar chat", use_container_width=True):
                texto_base = PROTOCOLO_ZIPA if st.session_state.nucleo_activo == "ZIPA" else PROTOCOLO_GENERAL_ULTRON
                st.session_state.mensajes = [{"rol": "asistente", "emisor": st.session_state.nucleo_activo, "motor": "Sistema", "texto": texto_base, "traduccion": "", "consulta_origen": ""}]
                st.session_state["ultimo_turno_key"] = ""
                st.rerun()


def render_registro_operativo() -> None:
    tab_notas, tab_misiones = st.tabs(["📝 Registro y notas", "🎯 Misiones"])
    with tab_notas:
        with st.form("form_nota", clear_on_submit=True):
            nueva_nota = st.text_input("Guardar nota rápida")
            if st.form_submit_button("Guardar nota") and nueva_nota.strip():
                st.session_state.notas.append(nueva_nota.strip())
        for idx, nota in enumerate(st.session_state.notas):
            c1, c2 = st.columns([6, 1])
            c1.write(f"• {nota}")
            if c2.button("✕", key=f"del_nota_{idx}"):
                st.session_state.notas.pop(idx)
                st.rerun()

    with tab_misiones:
        with st.form("form_mision", clear_on_submit=True):
            nueva_mision = st.text_input("Nueva misión o rotación")
            if st.form_submit_button("Agregar misión") and nueva_mision.strip():
                st.session_state.misiones.append({"texto": nueva_mision.strip(), "hecha": False})
        for idx, m in enumerate(st.session_state.misiones):
            c1, c2 = st.columns([6, 1])
            marcada = c1.checkbox(m["texto"], value=m["hecha"], key=f"mision_chk_{idx}")
            st.session_state.misiones[idx]["hecha"] = marcada
            if c2.button("✕", key=f"del_mision_{idx}"):
                st.session_state.misiones.pop(idx)
                st.rerun()


def main() -> None:
    try:
        inicializar_estado()
        estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Verde Metálico"])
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
            for i, msg in enumerate(st.session_state.mensajes):
                rol_ui = "assistant" if msg.get("rol") == "asistente" else "user"
                with st.chat_message(rol_ui):
                    if rol_ui == "assistant":
                        st.caption(f"{msg.get('emisor', 'U.L.T.R.O.N')} · {msg.get('motor', 'IA')}")
                    st.write(msg.get("texto", ""))
                    if msg.get("traduccion"):
                        st.caption(f"Traducción ({st.session_state.idioma_traduccion}):")
                        st.write(msg["traduccion"])
                    if rol_ui == "assistant" and msg.get("texto"):
                        if st.button("🔊 Escuchar", key=f"voz_msg_{i}"):
                            reproducir_voz_navegador(
                                msg["texto"],
                                st.session_state.voz_grave,
                                IDIOMAS_SOPORTADOS[st.session_state.idioma_ultron]["locale_voz"],
                                st.session_state.perfil_voz,
                                forzar=True,
                            )

            orden = st.chat_input(f"Escribe una orden para {st.session_state.nucleo_activo}...")
            if orden:
                ejecutar_orden_usuario(orden)
                st.rerun()

        with col_reg:
            render_registro_operativo()

        texto_voz = st.session_state.get("voz_navegador_pendiente")
        if texto_voz:
            st.session_state.voz_navegador_pendiente = None
            reproducir_voz_navegador(
                texto_voz,
                st.session_state.voz_grave,
                st.session_state.get("voz_locale_pendiente", "es-CL"),
                st.session_state.perfil_voz,
                forzar=False,
            )
    except Exception as exc:
        st.error(f"Error en la ejecución del núcleo: {exc}")


if __name__ == "__main__":
    main()
