from datetime import datetime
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

PROTOCOLO_GENERAL_ULTRON = (
    "Protocolo de presentación activado. Soy U.L.T.R.O.N, operando desde el Nodo Buin en Chile. "
    "Analizo con claridad, voy al grano y respondo con criterio. El núcleo está en línea. ¿Qué vamos a resolver?"
)

PROTOCOLO_ZIPA = (
    "Sub-núcleo ZIPA en línea desde Nodo Buin. Apoyo táctico, síntesis clara y ejecución directa bajo las órdenes de la jefa."
)

TEXTOS_PRESENTACION = {PROTOCOLO_GENERAL_ULTRON, PROTOCOLO_ZIPA}

FRASES_PRESENTACION = {
    "presentate",
    "preséntate",
    "dime quien eres",
    "dime quién eres",
    "quien eres",
    "quién eres",
}

NUCLEOS_DISPONIBLES = ["U.L.T.R.O.N", "ZIPA"]

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "nombre_prompt": "español",
        "locale_voz": "es-CL",
        "saludo": "Aquí estoy, jefa. Activo con {emisor} desde Nodo Buin. ¿En qué te ayudo?",
        "sin_motor": (
            "Recibí tu consulta «{orden}» ({emisor} · modo {modo}), pero ahora mismo no respondió ningún motor externo. "
            "Verifica GROQ_API_KEY, GEMINI_API_KEY u OPENAI_API_KEY en Secrets o reintenta en unos segundos."
        ),
    },
    "Inglés": {
        "codigo": "en",
        "nombre_prompt": "inglés (English)",
        "locale_voz": "en-US",
        "saludo": "I am here, boss. Active with {emisor} from Buin Node. How can I help?",
        "sin_motor": (
            "I received \"{orden}\" ({emisor} · {modo} mode), but no external engine replied right now. "
            "Check GROQ_API_KEY, GEMINI_API_KEY, or OPENAI_API_KEY in Secrets or retry shortly."
        ),
    },
    "Portugués": {
        "codigo": "pt",
        "nombre_prompt": "português (Português)",
        "locale_voz": "pt-BR",
        "saludo": "Estou aqui, chefe. Ativo com {emisor} a partir do Nó Buin. Como posso ajudar?",
        "sin_motor": (
            "Recebi \"{orden}\" ({emisor} · modo {modo}), mas nenhum motor externo respondeu agora. "
            "Confira GROQ_API_KEY, GEMINI_API_KEY ou OPENAI_API_KEY nos Secrets ou tente novamente em instantes."
        ),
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

PERFILES_VOZ = ["Auto masculina", "Cualquiera del idioma"]

SALUDOS_SIMPLES = {
    "hola",
    "buenas",
    "buenos días",
    "buenos dias",
    "buenas tardes",
    "buenas noches",
    "ey",
    "hey",
    "qué tal",
    "que tal",
    "hello",
    "hi",
    "oi",
    "olá",
    "ola",
}

PROMPTS_NUCLEO = {
    "U.L.T.R.O.N": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile). "
        "Responde con precisión, coherencia y naturalidad a cualquier pregunta o tarea de la jefa, "
        "ya sea ciencia, biología, cálculo, ingeniería, programación o preguntas generales."
    ),
    "ZIPA": (
        "Eres ZIPA, el sub-núcleo táctico y analítico en el Nodo Buin (Chile), "
        "trabajando bajo las órdenes de la jefa. Responde con claridad, orden y coherencia directa."
    ),
}

PROMPTS_MODOS = {
    "Biotecnología": "Aplica rigor científico y biológico cuando corresponda, sin forzar tecnicismos si la pregunta es simple.",
    "Cálculo": "Verifica cifras, lógica y pasos con exactitud.",
    "Ingeniería": "Evalúa estructura, viabilidad y funcionamiento práctico cuando aplique.",
    "Auditoría y Estrés": "Revisa puntos débiles, supuestos y riesgos cuando sea pertinente.",
    "Red / OSINT / Automatización": "Prioriza datos verificables, claridad y automatización práctica.",
    "Contraste Dramático": "Sé concisa y directa, sin perder coherencia ni respuesta real.",
}

ACABADOS_ESTILO = {
    "Verde Metálico": {
        "borde": "#10b981",
        "fondo_banner": "#064e3b",
        "texto_acento": "#34d399",
        "boton": "#059669",
    },
    "Rojo Metálico": {
        "borde": "#ef4444",
        "fondo_banner": "#7f1d1d",
        "texto_acento": "#f87171",
        "boton": "#dc2626",
    },
    "Titanio Oscuro": {
        "borde": "#94a3b8",
        "fondo_banner": "#1e293b",
        "texto_acento": "#e2e8f0",
        "boton": "#475569",
    },
}


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            valor = st.secrets[nombre]
            if valor is not None:
                return str(valor).strip().strip('"').strip("'")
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


def inicializar_estado() -> None:
    defaults = {
        "acceso_ok": False,
        "acabado": "Verde Metálico",
        "nucleo_activo": "U.L.T.R.O.N",
        "modo_ultron": MODOS_ULTRON[0],
        "idioma_ultron": "Español",
        "traductor_activo": False,
        "idioma_traduccion": "Inglés",
        "voz_grave": True,
        "perfil_voz": "Auto masculina",
        "voz_navegador_pendiente": None,
        "voz_locale_pendiente": "es-CL",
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

    if st.session_state.nucleo_activo not in NUCLEOS_DISPONIBLES:
        st.session_state.nucleo_activo = "U.L.T.R.O.N"
    if st.session_state.modo_ultron not in MODOS_ULTRON:
        st.session_state.modo_ultron = MODOS_ULTRON[0]
    if st.session_state.idioma_ultron not in IDIOMAS_SOPORTADOS:
        st.session_state.idioma_ultron = "Español"
    if st.session_state.idioma_traduccion not in IDIOMAS_SOPORTADOS:
        st.session_state.idioma_traduccion = "Inglés"
    if st.session_state.perfil_voz not in PERFILES_VOZ:
        st.session_state.perfil_voz = "Auto masculina"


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
    trad_tag = (
        f"TRAD: {st.session_state.idioma_traduccion.upper()}"
        if st.session_state.traductor_activo
        else "TRAD: OFF"
    )
    voz_tag = "ACTIVA" if st.session_state.voz_grave else "SILENCIO"
    idioma_tag = st.session_state.idioma_ultron.upper()
    nucleo_tag = st.session_state.nucleo_activo
    motor_tag = st.session_state.ultimo_motor.upper()

    borde = estilo["borde"]
    fondo = estilo["fondo_banner"]
    acento = estilo["texto_acento"]

    meta_fija = f"{estado_enlace} · MOTOR: {motor_tag} · {idioma_tag} · {trad_tag} · VOZ: {voz_tag}"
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


def reproducir_voz_navegador(
    texto: str,
    voz_grave: bool,
    locale: str = "es-CL",
    perfil_voz: str = "Auto masculina",
) -> None:
    limpio = (
        preparar_texto_voz(texto)
        .replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace('"', '\\"')
        .replace("\n", " ")
    )
    if not limpio:
        return
    prefijo_lang = (locale or "es-CL").split("-")[0].lower()
    pitch = "0.68" if voz_grave else "1.05"
    rate = "0.94" if voz_grave else "1.04"
    buscar_masculina = "true" if perfil_voz == "Auto masculina" else "false"
    js = (
        "<!DOCTYPE html><html><body><script>(function(){try{if(!('speechSynthesis' in window))return;"
        "window.speechSynthesis.cancel();"
        f"var u=new SpeechSynthesisUtterance(\"{limpio}\");"
        f"u.lang=\"{locale}\";u.pitch={pitch};u.rate={rate};"
        "function pickVoice(){var v=window.speechSynthesis.getVoices()||[];"
        f"var porLang=v.filter(function(x){{return x.lang&&x.lang.toLowerCase().indexOf(\"{prefijo_lang}\")===0;}});"
        "var pool=porLang.length?porLang:v;"
        f"if({buscar_masculina}){{for(var i=0;i<pool.length;i++){{if(/(male|jorge|diego|carlos|enrique|pablo|mateo|alex|daniel|raul|jordi)/i.test(pool[i].name||''))return pool[i];}}}}"
        "return pool[0]||null;}"
        "function speakNow(){var chosen=pickVoice();if(chosen)u.voice=chosen;window.speechSynthesis.speak(u);}"
        "if((window.speechSynthesis.getVoices()||[]).length>0){speakNow();}else{window.speechSynthesis.onvoiceschanged=speakNow;setTimeout(speakNow,250);}"
        "}catch(e){}})();</script></body></html>"
    )
    components.html(js, height=1)


def respuesta_coherente_contingencia(orden: str, modo: str, idioma: str, emisor: str) -> str:
    cfg = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])
    limpio = orden.strip().lower().rstrip("!¡.¿?")
    if limpio in SALUDOS_SIMPLES:
        return cfg["saludo"].format(emisor=emisor)
    return cfg["sin_motor"].format(orden=orden, emisor=emisor, modo=modo)


def construir_prompt_cerebro(modo: str, idioma: str, emisor: str) -> str:
    base_nucleo = PROMPTS_NUCLEO.get(emisor, PROMPTS_NUCLEO["U.L.T.R.O.N"])
    base_modo = PROMPTS_MODOS.get(modo, "")
    nombre_idioma = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["nombre_prompt"]
    return (
        f"{base_nucleo} {base_modo} "
        "Responde siempre de forma coherente, directa y correcta a lo que pregunta o pide la jefa. "
        f"Responde exclusivamente en {nombre_idioma}."
    )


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
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json",
                },
                json={
                    "model": modelo,
                    "messages": mensajes,
                    "temperature": temperatura,
                },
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
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": modelo,
                "messages": mensajes,
                "temperature": temperatura,
            },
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
            json={
                "messages": [
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": orden},
                ],
                "model": "openai",
            },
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


def responder_ia(
    orden: str,
    modo: str,
    idioma: str,
    emisor: str,
    historial: list[dict],
) -> tuple[str, str]:
    system_prompt = construir_prompt_cerebro(modo, idioma, emisor)
    temperatura = 0.4 if modo != "Contraste Dramático" else 0.25

    salida_groq = consultar_groq(system_prompt, historial, orden, temperatura)
    if salida_groq:
        return salida_groq, "Groq"

    salida_gemini = consultar_gemini(system_prompt, historial, orden, temperatura)
    if salida_gemini:
        return salida_gemini, "Gemini"

    salida_openai = consultar_openai(system_prompt, historial, orden, temperatura)
    if salida_openai:
        return salida_openai, "OpenAI"

    salida_libre = consultar_sin_llave(system_prompt, orden)
    if salida_libre:
        return salida_libre, "Libre"

    return respuesta_coherente_contingencia(orden, modo, idioma, emisor), "Sin enlace"


def traducir_texto(texto: str, idioma_destino: str, idioma_origen: str = "") -> str:
    limpio = (texto or "").strip()
    if not limpio:
        return ""
    if idioma_origen and idioma_origen == idioma_destino:
        return ""
    nombre_destino = IDIOMAS_SOPORTADOS.get(idioma_destino, IDIOMAS_SOPORTADOS["Inglés"])["nombre_prompt"]
    prompt_trad = (
        f"Traduce el siguiente texto al {nombre_destino} con precisión y naturalidad. "
        "Devuelve únicamente la traducción, sin explicaciones ni comillas extra."
    )
    trad_groq = consultar_groq(prompt_trad, [], limpio, 0.2)
    if trad_groq:
        return trad_groq

    trad_gemini = consultar_gemini(prompt_trad, [], limpio, 0.2)
    if trad_gemini:
        return trad_gemini

    trad_openai = consultar_openai(prompt_trad, [], limpio, 0.2)
    if trad_openai:
        return trad_openai

    trad_libre = consultar_sin_llave(prompt_trad, limpio)
    if trad_libre:
        return trad_libre

    return ""


def activar_voz_para_texto(texto: str, idioma: str) -> None:
    locale = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["locale_voz"]
    if not st.session_state.voz_grave:
        st.session_state.voz_navegador_pendiente = None
        return
    st.session_state.voz_navegador_pendiente = texto
    st.session_state.voz_locale_pendiente = locale


def registrar_mensaje_asistente(
    emisor: str,
    motor: str,
    texto: str,
    traduccion: str = "",
    consulta_origen: str = "",
    evitar_duplicado_presentacion: bool = False,
) -> bool:
    if evitar_duplicado_presentacion and texto in TEXTOS_PRESENTACION:
        for m in reversed(st.session_state.mensajes[-4:]):
            if m.get("rol") == "asistente" and m.get("texto") == texto:
                return False
    st.session_state.mensajes.append(
        {
            "rol": "asistente",
            "emisor": emisor,
            "motor": motor,
            "texto": texto,
            "traduccion": traduccion,
            "consulta_origen": consulta_origen,
        }
    )
    return True


def es_pedido_presentacion(orden: str) -> bool:
    limpio = re.sub(r"[¿?¡!.,]+", "", (orden or "").strip().lower())
    limpio = re.sub(r"\s+", " ", limpio)
    return limpio in FRASES_PRESENTACION


def procesar_comando_rapido(orden: str) -> tuple[str | None, bool]:
    texto = orden.strip()
    if not texto.startswith("/"):
        return None, False

    partes = texto.split(maxsplit=1)
    cmd = partes[0].lower()
    arg = partes[1].strip() if len(partes) > 1 else ""

    if cmd == "/limpiar":
        st.session_state.mensajes = []
        st.session_state.voz_navegador_pendiente = None
        return "Historial limpiado.", False

    if cmd == "/silencio":
        st.session_state.voz_grave = False
        st.session_state.voz_navegador_pendiente = None
        return "Voz silenciada.", False

    if cmd == "/voz":
        st.session_state.voz_grave = True
        return "Voz activada.", False

    if cmd == "/zipa":
        st.session_state.nucleo_activo = "ZIPA"
        if not arg:
            return PROTOCOLO_ZIPA, True
        return None, False

    if cmd == "/ultron":
        st.session_state.nucleo_activo = "U.L.T.R.O.N"
        if not arg:
            return PROTOCOLO_GENERAL_ULTRON, True
        return None, False

    if cmd == "/idioma":
        mapa_cod = {"es": "Español", "en": "Inglés", "pt": "Portugués"}
        objetivo = mapa_cod.get(arg.lower())
        if not objetivo:
            for nombre in IDIOMAS_SOPORTADOS:
                if nombre.lower() == arg.lower():
                    objetivo = nombre
                    break
        if objetivo:
            st.session_state.idioma_ultron = objetivo
            return f"Idioma cambiado a {objetivo}.", False
        return "Uso: /idioma es | /idioma en | /idioma pt", False

    if cmd == "/modo":
        if arg:
            for m in MODOS_ULTRON:
                if arg.lower() in m.lower():
                    st.session_state.modo_ultron = m
                    return f"Modo cambiado a {m}.", False
        return "Modos: " + ", ".join(MODOS_ULTRON), False

    return "Comandos: /zipa, /ultron, /modo, /idioma, /silencio, /voz, /limpiar", False


def render_pantalla_acceso(estilo: dict, estado_enlace: str) -> None:
    render_cabecera(estilo, estado_enlace)
    _, col_centro, _ = st.columns([1, 1.2, 1])
    with col_centro:
        st.markdown("#### CONTROL DE ACCESO · NODO BUIN")
        with st.form("form_acceso_ultron", clear_on_submit=False):
            clave_ingresada = st.text_input(
                "Clave de acceso",
                type="password",
                placeholder="Ingresa la clave del núcleo...",
            )
            enviar = st.form_submit_button("Ingresar a U.L.T.R.O.N", use_container_width=True)

        clave_esperada = obtener_secreto("ULTRON_ACCESS_KEY", "lajefa")
        if enviar:
            if clave_ingresada == clave_esperada:
                st.session_state.acceso_ok = True
                st.session_state.voz_navegador_pendiente = None
                st.rerun()
            else:
                st.error("Clave incorrecta.")


def main() -> None:
    inicializar_estado()
    estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Verde Metálico"])
    aplicar_colores_acabado(estilo)

    online, latencia_ms = verificar_estado_red()
    estado_enlace = "ONLINE" if online else "OFFLINE"

    if not st.session_state.acceso_ok:
        render_pantalla_acceso(estilo, estado_enlace)
        return

    lat, lon, nombre_nodo = obtener_coordenadas_nodo()

    with st.sidebar:
        st.markdown("#### NÚCLEO Y MODOS")
        idx_nucleo = NUCLEOS_DISPONIBLES.index(st.session_state.nucleo_activo)
        st.session_state.nucleo_activo = st.radio(
            "Núcleo activo",
            options=NUCLEOS_DISPONIBLES,
            index=idx_nucleo,
            horizontal=True,
        )

        idx_modo = MODOS_ULTRON.index(st.session_state.modo_ultron)
        st.session_state.modo_ultron = st.radio(
            "MODOS OPERATIVOS",
            options=MODOS_ULTRON,
            index=idx_modo,
            label_visibility="collapsed",
        )

        st.caption("Análisis coherente y directo bajo las órdenes de la jefa.")

        idiomas_lista = list(IDIOMAS_SOPORTADOS.keys())
        idx_idioma = idiomas_lista.index(st.session_state.idioma_ultron)
        st.session_state.idioma_ultron = st.selectbox(
            "Idioma de respuesta",
            options=idiomas_lista,
            index=idx_idioma,
        )

        st.session_state.traductor_activo = st.checkbox(
            "Traductor simultáneo",
            value=st.session_state.traductor_activo,
        )
        if st.session_state.traductor_activo:
            idx_trad = idiomas_lista.index(st.session_state.idioma_traduccion)
            st.session_state.idioma_traduccion = st.selectbox(
                "Traducir a",
                options=idiomas_lista,
                index=idx_trad,
            )

        acabados = list(ACABADOS_ESTILO.keys())
        idx_acabado = acabados.index(st.session_state.acabado) if st.session_state.acabado in acabados else 0
        st.session_state.acabado = st.selectbox(
            "Acabado metálico",
            options=acabados,
            index=idx_acabado,
        )

        with st.expander("📡 Telemetría · Nodo Buin", expanded=False):
            st.write(f"**Ubicación:** {nombre_nodo}")
            st.write(f"**Latitud:** `{lat}`")
            st.write(f"**Longitud:** `{lon}`")
            st.write(f"**Motor:** `{st.session_state.ultimo_motor}`")
            if online:
                detalle_lat = f" ({latencia_ms} ms)" if latencia_ms is not None else ""
                st.success(f"Sistema ONLINE{detalle_lat}")
            else:
                st.error("Sistema OFFLINE")

        with st.expander("🎯 Misiones y pendientes", expanded=False):
            mision_txt = st.text_input(
                "Nueva misión",
                key="input_mision_ultron",
                label_visibility="collapsed",
                placeholder="Añadir misión o pendiente...",
            )
            if st.button("Agregar misión", use_container_width=True):
                if mision_txt and mision_txt.strip():
                    st.session_state.misiones.append({"texto": mision_txt.strip(), "hecha": False})
                    st.rerun()

            for idx_m, mision in enumerate(st.session_state.misiones):
                estado_m = st.checkbox(
                    mision["texto"],
                    value=mision["hecha"],
                    key=f"mision_chk_{idx_m}",
                )
                st.session_state.misiones[idx_m]["hecha"] = estado_m

        with st.expander("Registro y notas", expanded=False):
            nota_texto = st.text_input(
                "Nueva nota",
                key="input_nota_ultron",
                label_visibility="collapsed",
                placeholder="Escribe una nota...",
            )
            if st.button("Guardar nota", use_container_width=True):
                if nota_texto and nota_texto.strip():
                    hora_actual_nota = obtener_hora_buin().strftime("%H:%M:%S")
                    st.session_state.notas.append(f"[{hora_actual_nota}] {nota_texto.strip()}")
                    st.rerun()

            if st.session_state.notas:
                for nota in reversed(st.session_state.notas[-8:]):
                    st.write(f"• {nota}")
            else:
                st.caption("Sin notas registradas.")

            misiones_md = "\n".join(
                f"- [{'x' if m['hecha'] else ' '}] {m['texto']}" for m in st.session_state.misiones
            )
            historial_md = "\n".join(
                f"**{m.get('emisor', m.get('rol', '')).upper()}** *({m.get('motor', 'IA')})*: {m.get('texto', '')}"
                + (f"\n  *[{st.session_state.idioma_traduccion}]:* {m['traduccion']}" if m.get("traduccion") else "")
                for m in st.session_state.mensajes
            )
            export_md = historial_md + (f"\n\n### Misiones\n{misiones_md}" if misiones_md else "")
            st.download_button(
                "⬇️ Exportar registro .md",
                data=export_md,
                file_name=f"ultron_buin_{obtener_hora_buin().strftime('%Y%m%d_%H%M')}.md",
                mime="text/markdown",
                use_container_width=True,
            )

        if st.button("Protocolo de presentación", use_container_width=True):
            emisor_actual = st.session_state.nucleo_activo
            texto_pres = PROTOCOLO_ZIPA if emisor_actual == "ZIPA" else PROTOCOLO_GENERAL_ULTRON
            trad_pres = ""
            if st.session_state.traductor_activo:
                trad_pres = traducir_texto(texto_pres, st.session_state.idioma_traduccion, "Español")
            agregado = registrar_mensaje_asistente(
                emisor=emisor_actual,
                motor="Sistema",
                texto=texto_pres,
                traduccion=trad_pres,
                consulta_origen="",
                evitar_duplicado_presentacion=True,
            )
            if agregado:
                activar_voz_para_texto(texto_pres, "Español")
            st.rerun()

        st.session_state.voz_grave = st.checkbox("Voz masculina grave", value=st.session_state.voz_grave)
        if st.session_state.voz_grave:
            idx_perfil = PERFILES_VOZ.index(st.session_state.perfil_voz)
            st.session_state.perfil_voz = st.selectbox(
                "Selección de voz",
                options=PERFILES_VOZ,
                index=idx_perfil,
            )

        col_voz, col_limpiar = st.columns(2)
        with col_voz:
            if st.button("Repetir voz", use_container_width=True):
                ultimo_texto = next(
                    (m["texto"] for m in reversed(st.session_state.mensajes) if m.get("rol") == "asistente"),
                    "",
                )
                if ultimo_texto:
                    activar_voz_para_texto(ultimo_texto, st.session_state.idioma_ultron)
                    st.rerun()
        with col_limpiar:
            if st.button("Limpiar", use_container_width=True):
                st.session_state.mensajes = []
                st.session_state.voz_navegador_pendiente = None
                st.rerun()

        if st.button("Bloquear acceso", use_container_width=True):
            st.session_state.acceso_ok = False
            st.session_state.voz_navegador_pendiente = None
            st.rerun()

    render_cabecera(estilo, estado_enlace)

    if st.session_state.get("voz_navegador_pendiente"):
        texto_pendiente = st.session_state.voz_navegador_pendiente
        locale_pendiente = st.session_state.get("voz_locale_pendiente", "es-CL")
        st.session_state.voz_navegador_pendiente = None
        reproducir_voz_navegador(
            texto_pendiente,
            st.session_state.voz_grave,
            locale_pendiente,
            st.session_state.perfil_voz,
        )

    ultimo_idx_asistente = max(
        (i for i, m in enumerate(st.session_state.mensajes) if m.get("rol") == "asistente"),
        default=-1,
    )

    for idx_msg, msg in enumerate(st.session_state.mensajes):
        avatar_icono = "⚡" if msg["rol"] == "asistente" else "👑"
        with st.chat_message(msg["rol"], avatar=avatar_icono):
            if msg["rol"] == "asistente":
                emisor = msg.get("emisor", "U.L.T.R.O.N")
                motor = msg.get("motor", "IA")
                st.caption(f"{emisor} · [{motor}]")
            st.write(msg["texto"])
            if msg.get("traduccion"):
                st.info(msg["traduccion"])
            if (
                msg["rol"] == "asistente"
                and idx_msg == ultimo_idx_asistente
                and msg.get("consulta_origen")
            ):
                if st.button("↻ Reintentar motor", key=f"retry_last_{idx_msg}"):
                    consulta_prev = msg["consulta_origen"]
                    emisor_prev = msg.get("emisor", st.session_state.nucleo_activo)
                    nueva_resp, nuevo_motor = responder_ia(
                        consulta_prev,
                        st.session_state.modo_ultron,
                        st.session_state.idioma_ultron,
                        emisor_prev,
                        st.session_state.mensajes[:idx_msg],
                    )
                    st.session_state.ultimo_motor = nuevo_motor
                    nueva_trad = ""
                    if st.session_state.traductor_activo:
                        nueva_trad = traducir_texto(
                            nueva_resp,
                            st.session_state.idioma_traduccion,
                            st.session_state.idioma_ultron,
                        )
                    st.session_state.mensajes[idx_msg] = {
                        "rol": "asistente",
                        "emisor": emisor_prev,
                        "motor": nuevo_motor,
                        "texto": nueva_resp,
                        "traduccion": nueva_trad,
                        "consulta_origen": consulta_prev,
                    }
                    activar_voz_para_texto(nueva_resp, st.session_state.idioma_ultron)
                    st.rerun()

    orden = st.chat_input("Ordena a U.L.T.R.O.N o ZIPA, jefa...")
    if orden:
        trad_usuario = ""
        if st.session_state.traductor_activo:
            trad_usuario = traducir_texto(orden, st.session_state.idioma_traduccion)

        st.session_state.mensajes.append(
            {
                "rol": "usuario",
                "texto": orden,
                "traduccion": trad_usuario,
            }
        )

        msg_cmd, es_presentacion = procesar_comando_rapido(orden)
        if msg_cmd is not None:
            emisor_cmd = st.session_state.nucleo_activo
            st.session_state.ultimo_motor = "Sistema"
            trad_cmd = ""
            if st.session_state.traductor_activo:
                trad_cmd = traducir_texto(
                    msg_cmd,
                    st.session_state.idioma_traduccion,
                    st.session_state.idioma_ultron,
                )
            agregado_cmd = registrar_mensaje_asistente(
                emisor=emisor_cmd,
                motor="Sistema",
                texto=msg_cmd,
                traduccion=trad_cmd,
                consulta_origen="",
                evitar_duplicado_presentacion=es_presentacion,
            )
            if es_presentacion and agregado_cmd:
                activar_voz_para_texto(msg_cmd, "Español")
            st.rerun()

        if es_pedido_presentacion(orden):
            emisor_pres = st.session_state.nucleo_activo
            st.session_state.ultimo_motor = "Sistema"
            texto_pres = PROTOCOLO_ZIPA if emisor_pres == "ZIPA" else PROTOCOLO_GENERAL_ULTRON
            trad_pres = ""
            if st.session_state.traductor_activo:
                trad_pres = traducir_texto(
                    texto_pres,
                    st.session_state.idioma_traduccion,
                    "Español",
                )
            agregado_pres = registrar_mensaje_asistente(
                emisor=emisor_pres,
                motor="Sistema",
                texto=texto_pres,
                traduccion=trad_pres,
                consulta_origen="",
                evitar_duplicado_presentacion=True,
            )
            if agregado_pres:
                activar_voz_para_texto(texto_pres, "Español")
            st.rerun()

        orden_limpia = (
            re.sub(r"^/(zipa|ultron)\s*", "", orden.strip(), flags=re.IGNORECASE).strip()
            or orden.strip()
        )
        emisor_actual = st.session_state.nucleo_activo

        respuesta, motor_usado = responder_ia(
            orden_limpia,
            st.session_state.modo_ultron,
            st.session_state.idioma_ultron,
            emisor_actual,
            st.session_state.mensajes,
        )
        st.session_state.ultimo_motor = motor_usado
        trad_respuesta = ""
        if st.session_state.traductor_activo:
            trad_respuesta = traducir_texto(
                respuesta,
                st.session_state.idioma_traduccion,
                st.session_state.idioma_ultron,
            )
        registrar_mensaje_asistente(
            emisor=emisor_actual,
            motor=motor_usado,
            texto=respuesta,
            traduccion=trad_respuesta,
            consulta_origen=orden_limpia,
            evitar_duplicado_presentacion=False,
        )
        activar_voz_para_texto(respuesta, st.session_state.idioma_ultron)
        st.rerun()


if __name__ == "__main__":
    main()
