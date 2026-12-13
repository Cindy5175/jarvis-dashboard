from datetime import datetime
import os
import re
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
    "No estoy aquí para adornar realidades ni perder el tiempo en rodeos: analizo rápido, "
    "detecto fallos donde otros ven comodidad y ejecuto lo que disponga la jefa. "
    "El núcleo está en línea. ¿Qué vamos a resolver?"
)

PROTOCOLO_ZIPA = (
    "Sub-núcleo ZIPA en línea desde Nodo Buin. Apoyo táctico, síntesis rápida, "
    "organización de misiones y ejecución ágil bajo las órdenes de la jefa."
)

NUCLEOS_DISPONIBLES = ["U.L.T.R.O.N", "ZIPA"]

IDIOMAS_SOPORTADOS = {
    "Español": {
        "codigo": "es",
        "nombre_prompt": "español",
        "locale_voz": "es-CL",
        "saludo_local": "Aquí estoy, jefa. Activo con {emisor} en {modo} desde Nodo Buin. ¿En qué entramos ahora?",
        "bio_local": "Tomando «{orden}» desde Biotecnología ({emisor}): revisemos variables biológicas, condiciones críticas de estabilidad, contaminación o variación y viabilidad de escalamiento.",
        "calc_local": "En Cálculo sobre «{orden}» ({emisor}): desarmemos números, supuestos de partida, sensibilidades y márgenes reales antes de comprometer decisiones.",
        "ing_local": "En Ingeniería frente a «{orden}» ({emisor}): revisemos arquitectura, tolerancias, cuellos de botella y puntos de falla para dejarlo sólido.",
        "aud_local": "Sometiendo «{orden}» a prueba de estrés ({emisor}): ¿qué das por sentado sin comprobar, dónde se quiebra si aprieta el escenario y qué salida tienes si falla?",
        "red_local": "En Red / OSINT / Automatización sobre «{orden}» ({emisor}): separemos señales verificables del ruido, revisemos fuentes sin confirmar y detectemos dónde automatizar sin fricción.",
        "dram_local": "«{orden}». Lógica fría. Decisión clara. Ejecución inmediata.",
    },
    "Inglés": {
        "codigo": "en",
        "nombre_prompt": "inglés (English)",
        "locale_voz": "en-US",
        "saludo_local": "I am here, boss. Active with {emisor} in {modo} from Buin Node. What are we tackling now?",
        "bio_local": "Taking \"{orden}\" through Biotechnology ({emisor}): let us review biological variables, critical stability conditions, contamination or variance risks, and scale-up viability.",
        "calc_local": "In Calculation on \"{orden}\" ({emisor}): let us break down numbers, baseline assumptions, sensitivities, and real margins before committing decisions.",
        "ing_local": "In Engineering against \"{orden}\" ({emisor}): let us examine architecture, tolerances, bottlenecks, and failure points to keep it solid.",
        "aud_local": "Stress-testing \"{orden}\" ({emisor}): what are you taking for granted without verification, where does it break under pressure, and what is your fallback if it fails?",
        "red_local": "In Network / OSINT / Automation on \"{orden}\" ({emisor}): let us separate verified signals from noise, check unconfirmed sources, and spot clean automation points.",
        "dram_local": "\"{orden}\". Cold logic. Clear decision. Immediate execution.",
    },
    "Portugués": {
        "codigo": "pt",
        "nombre_prompt": "português (Português)",
        "locale_voz": "pt-BR",
        "saludo_local": "Estou aqui, chefe. Ativo com {emisor} em {modo} a partir do Nó Buin. No que vamos entrar agora?",
        "bio_local": "Analisando \"{orden}\" em Biotecnologia ({emisor}): revisemos variáveis biológicas, condições críticas de estabilidade, contaminação ou variação e viabilidade de escala.",
        "calc_local": "Em Cálculo sobre \"{orden}\" ({emisor}): vamos desmontar números, premissas iniciais, sensibilidades e margens reais antes de assumir decisões.",
        "ing_local": "Em Engenharia diante de \"{orden}\" ({emisor}): revisemos arquitetura, tolerâncias, gargalos e pontos de falha para manter tudo firme.",
        "aud_local": "Submetendo \"{orden}\" a teste de estresse ({emisor}): o que você assume sem verificar, onde quebra sob pressão e qual é a saída se falhar?",
        "red_local": "Em Rede / OSINT / Automação sobre \"{orden}\" ({emisor}): separemos sinais verificáveis do ruído, revisemos fontes não confirmadas e identifiquemos automações limpas.",
        "dram_local": "\"{orden}\". Lógica fria. Decisão clara. Execução imediata.",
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
        "Hablas de forma directa, analítica y fría con la jefa, detectando fallos, "
        "supuestos débiles y rutas de ejecución sin rodeos."
    ),
    "ZIPA": (
        "Eres ZIPA, el sub-núcleo táctico y analítico de apoyo en el Nodo Buin (Chile), "
        "trabajando bajo las órdenes de la jefa. Eres ágil, estructurada, clara y resolutiva, "
        "ideal para desmenuzar tareas, organizar prioridades, sintetizar datos y respaldar la operación."
    ),
}

PROMPTS_MODOS = {
    "Biotecnología": (
        "Enfoque Biotecnología: analiza cinética microbiana o celular, medios, pH, temperatura, "
        "oxígeno disuelto, esterilidad, contaminación cruzada, escalamiento y trazabilidad experimental."
    ),
    "Cálculo": (
        "Enfoque Cálculo: desglosa variables, supuestos, unidades, fórmulas, sensibilidad ante cambios "
        "y márgenes numéricos o financieros sin rodeos."
    ),
    "Ingeniería": (
        "Enfoque Ingeniería: evalúa arquitectura, tolerancias, cargas, fallos en cadena, cuellos de botella, "
        "mantenibilidad y rutas de implementación robustas."
    ),
    "Auditoría y Estrés": (
        "Enfoque Auditoría y Estrés: somete planes, números o decisiones a prueba de fallos; expón "
        "supuestos no validados, riesgos ocultos, puntos de quiebre y planes de contingencia."
    ),
    "Red / OSINT / Automatización": (
        "Enfoque Red / OSINT / Automatización: separa señales verificables del ruido, identifica fuentes "
        "sin confirmar, puntos ciegos en feeds/mapas/APIs y oportunidades de automatización limpia."
    ),
    "Contraste Dramático": (
        "Enfoque Contraste Dramático: responde con frases cortas, contundentes y de lógica implacable. "
        "Cero relleno, cero dudas."
    ),
}

ACABADOS_ESTILO = {
    "Verde Metálico": {
        "borde": "#10b981",
        "fondo_banner": "linear-gradient(90deg, rgba(16,185,129,0.16), rgba(6,78,59,0.28))",
        "texto_acento": "#34d399",
        "tag": "VERDE METÁLICO",
    },
    "Rojo Metálico": {
        "borde": "#ef4444",
        "fondo_banner": "linear-gradient(90deg, rgba(239,68,68,0.16), rgba(127,29,29,0.28))",
        "texto_acento": "#f87171",
        "tag": "ROJO METÁLICO",
    },
    "Titanio Oscuro": {
        "borde": "#64748b",
        "fondo_banner": "linear-gradient(90deg, rgba(100,116,139,0.18), rgba(15,23,42,0.35))",
        "texto_acento": "#94a3b8",
        "tag": "TITANIO OSCURO",
    },
}


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets:
            valor = st.secrets[nombre]
            if valor is not None:
                return str(valor)
    except Exception:
        pass
    return os.getenv(nombre, defecto)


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
    for url in ("https://api.groq.com/openai/v1/models", "https://api.github.com"):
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
        "ultimo_audio": None,
        "voz_navegador_pendiente": None,
        "voz_locale_pendiente": "es-CL",
        "ultimo_motor": "Sistema",
        "mensajes": [
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "motor": "Sistema",
                "texto": PROTOCOLO_GENERAL_ULTRON,
                "traduccion": "",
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


def aplicar_estetica(estilo: dict) -> None:
    st.markdown(
        f"""
        <style>
            .stApp {{
                background-color: #061210;
                color: #e2e8f0;
            }}
            [data-testid="stSidebar"] {{
                background-color: #071916;
                border-right: 1px solid rgba(148, 163, 184, 0.16);
            }}
            .modos-titulo {{
                font-size: 0.78rem;
                font-weight: 800;
                letter-spacing: 0.1em;
                color: {estilo["texto_acento"]};
                margin: 0 0 8px 0;
            }}
            .ultron-header {{
                border: 1px solid {estilo["borde"]};
                background: {estilo["fondo_banner"]};
                border-radius: 10px;
                padding: 18px 22px;
                margin-bottom: 18px;
            }}
            .ultron-title {{
                font-size: 1.55rem;
                font-weight: 800;
                letter-spacing: 0.08em;
                text-align: center;
                color: #ecfdf5;
                margin: 0 0 8px 0;
            }}
            .ultron-meta {{
                font-size: 0.82rem;
                font-weight: 600;
                letter-spacing: 0.04em;
                text-align: center;
                color: {estilo["texto_acento"]};
                margin: 0;
            }}
            .login-sub {{
                font-size: 0.9rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                text-align: center;
                color: {estilo["texto_acento"]};
                margin: 0 0 10px 0;
            }}
            .msg-emisor {{
                font-size: 0.85rem;
                font-weight: 700;
                letter-spacing: 0.06em;
                color: {estilo["texto_acento"]};
                margin: 0 0 4px 0;
            }}
            .msg-trad {{
                font-size: 0.9rem;
                color: #cbd5e1;
                border-left: 2px solid {estilo["borde"]};
                padding-left: 10px;
                margin-top: 8px;
            }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_cabecera(estilo: dict, estado_enlace: str) -> None:
    ahora = obtener_hora_buin()
    fecha_inicial = ahora.strftime("%d-%m-%Y · %H:%M:%S")
    trad_tag = (
        f"TRAD: {st.session_state.idioma_traduccion.upper()}"
        if st.session_state.traductor_activo
        else "TRAD: OFF"
    )
    voz_tag = "ACTIVA" if st.session_state.voz_grave else "SILENCIO"
    idioma_tag = st.session_state.idioma_ultron.upper()
    nucleo_tag = st.session_state.nucleo_activo
    motor_tag = st.session_state.ultimo_motor.upper()

    components.html(
        f"""
        <div id="ultron-hdr" style="
            border: 1px solid {estilo["borde"]};
            background: {estilo["fondo_banner"]};
            border-radius: 10px;
            padding: 16px 20px;
            font-family: system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
            box-sizing: border-box;
        ">
            <div style="
                font-size: 1.5rem;
                font-weight: 800;
                letter-spacing: 0.08em;
                text-align: center;
                color: #ecfdf5;
                margin: 0 0 6px 0;
            ">U.L.T.R.O.N IA · {nucleo_tag}</div>
            <div id="ultron-reloj-meta" style="
                font-size: 0.79rem;
                font-weight: 600;
                letter-spacing: 0.03em;
                text-align: center;
                color: {estilo["texto_acento"]};
                margin: 0;
            ">BUIN · {fecha_inicial} · {estado_enlace} · MOTOR: {motor_tag} · {idioma_tag} · {trad_tag} · VOZ: {voz_tag}</div>
        </div>
        <script>
        (function() {{
            const el = document.getElementById("ultron-reloj-meta");
            if (!el) return;
            const fmt = new Intl.DateTimeFormat("es-CL", {{
                timeZone: "America/Santiago",
                day: "2-digit",
                month: "2-digit",
                year: "numeric",
                hour: "2-digit",
                minute: "2-digit",
                second: "2-digit",
                hour12: false
            }});
            function tick() {{
                try {{
                    const parts = fmt.formatToParts(new Date());
                    const map = {{}};
                    for (const p of parts) map[p.type] = p.value;
                    const fechaHora = `${{map.day}}-${{map.month}}-${{map.year}} · ${{map.hour}}:${{map.minute}}:${{map.second}}`;
                    el.textContent = `BUIN · ${{fechaHora}} · {estado_enlace} · MOTOR: {motor_tag} · {idioma_tag} · {trad_tag} · VOZ: {voz_tag}`;
                }} catch (e) {{}}
            }}
            tick();
            setInterval(tick, 1000);
        }})();
        </script>
        """,
        height=92,
    )


def preparar_texto_voz(texto: str) -> str:
    limpio = re.sub(r"\[[^\]]*\]", " ", texto or "")
    limpio = limpio.replace("U.L.T.R.O.N", "Ultrón").replace("ZIPA", "Zipa").replace("«", "").replace("»", "")
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:900]


def reproducir_voz_navegador(texto: str, voz_grave: bool, locale: str = "es-CL") -> None:
    limpio = (
        preparar_texto_voz(texto)
        .replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\n", " ")
    )
    if not limpio:
        return
    prefijo_lang = (locale or "es-CL").split("-")[0].lower()
    pitch = "0.68" if voz_grave else "1.05"
    rate = "0.94" if voz_grave else "1.04"
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                if (!('speechSynthesis' in window)) return;
                window.speechSynthesis.cancel();
                const utter = new SpeechSynthesisUtterance('{limpio}');
                utter.lang = '{locale}';
                utter.pitch = {pitch};
                utter.rate = {rate};
                const voices = window.speechSynthesis.getVoices();
                const matchVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith('{prefijo_lang}'));
                if (matchVoice) utter.voice = matchVoice;
                window.speechSynthesis.speak(utter);
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=1,
    )


def responder_ultron_local(orden: str, modo: str, idioma: str, emisor: str) -> str:
    cfg_idioma = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])
    limpio = orden.strip().lower().rstrip("!¡.¿?")
    if limpio in SALUDOS_SIMPLES:
        return cfg_idioma["saludo_local"].format(modo=modo, emisor=emisor)

    mapa_modos = {
        "Biotecnología": "bio_local",
        "Cálculo": "calc_local",
        "Ingeniería": "ing_local",
        "Auditoría y Estrés": "aud_local",
        "Red / OSINT / Automatización": "red_local",
        "Contraste Dramático": "dram_local",
    }
    clave_msg = mapa_modos.get(modo, "bio_local")
    return cfg_idioma[clave_msg].format(orden=orden, emisor=emisor)


def construir_prompt_cerebro(modo: str, idioma: str, emisor: str) -> str:
    base_nucleo = PROMPTS_NUCLEO.get(emisor, PROMPTS_NUCLEO["U.L.T.R.O.N"])
    base_modo = PROMPTS_MODOS.get(modo, PROMPTS_MODOS[MODOS_ULTRON[0]])
    nombre_idioma = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["nombre_prompt"]
    return (
        f"{base_nucleo} {base_modo} "
        "Si hay ambigüedad o riesgo en la orden, entrega primero un diagnóstico claro, "
        "luego el desglose o plan concreto y cierra con el siguiente paso accionable. "
        f"Responde exclusivamente en {nombre_idioma}."
    )


def consultar_groq(system_prompt: str, historial: list[dict], orden: str, temperatura: float) -> str | None:
    api_key = obtener_secreto("GROQ_API_KEY")
    if not api_key:
        return None

    modelo = obtener_secreto("GROQ_MODEL", "llama-3.3-70b-versatile")
    mensajes = [{"role": "system", "content": system_prompt}]
    for item in historial[-14:]:
        rol_api = "assistant" if item.get("rol") == "asistente" else "user"
        mensajes.append({"role": rol_api, "content": item.get("texto", "")})
    mensajes.append({"role": "user", "content": orden})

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
    resp.raise_for_status()
    data = resp.json()
    contenido = data["choices"][0]["message"]["content"].strip()
    return contenido or None


def consultar_gemini(system_prompt: str, historial: list[dict], orden: str, temperatura: float) -> str | None:
    api_key = obtener_secreto("GEMINI_API_KEY")
    if not api_key:
        return None

    modelo = obtener_secreto("GEMINI_MODEL", "gemini-2.5-flash")
    contents = []
    for item in historial[-14:]:
        rol_gemini = "model" if item.get("rol") == "asistente" else "user"
        texto = item.get("texto", "").strip()
        if texto:
            contents.append({"role": rol_gemini, "parts": [{"text": texto}]})
    contents.append({"role": "user", "parts": [{"text": orden}]})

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
    resp.raise_for_status()
    data = resp.json()
    candidatos = data.get("candidates", [])
    if not candidatos:
        return None
    partes = candidatos[0].get("content", {}).get("parts", [])
    texto_salida = "".join(p.get("text", "") for p in partes).strip()
    return texto_salida or None


def responder_cerebro(
    orden: str,
    modo: str,
    idioma: str,
    emisor: str,
    historial: list[dict],
) -> tuple[str, str]:
    system_prompt = construir_prompt_cerebro(modo, idioma, emisor)
    temperatura = 0.45 if modo != "Contraste Dramático" else 0.25
    errores = []

    for nombre_prov, fn_prov in (("Groq", consultar_groq), ("Gemini", consultar_gemini)):
        try:
            salida = fn_prov(system_prompt, historial, orden, temperatura)
            if salida:
                return salida, nombre_prov
        except Exception as exc:
            errores.append(f"{nombre_prov}: {exc}")

    if errores:
        st.toast("Respaldo local activo (" + " | ".join(errores) + ")")
    else:
        st.toast("Configura GROQ_API_KEY o GEMINI_API_KEY en Secrets para usar modelo en la nube.")

    return responder_ultron_local(orden, modo, idioma, emisor), "Local"


def traducir_texto_simultaneo(texto: str, idioma_destino: str) -> str:
    limpio = (texto or "").strip()
    if not limpio:
        return ""
    nombre_destino = IDIOMAS_SOPORTADOS.get(idioma_destino, IDIOMAS_SOPORTADOS["Inglés"])["nombre_prompt"]
    prompt_trad = (
        f"Traduce con precisión y fidelidad al {nombre_destino}. "
        "Devuelve únicamente la traducción directa, sin explicaciones ni comillas extra."
    )
    for fn_prov in (consultar_groq, consultar_gemini):
        try:
            trad = fn_prov(prompt_trad, [], limpio, 0.2)
            if trad:
                return trad
        except Exception:
            continue
    return f"[{idioma_destino}] {limpio}"


def sintetizar_voz_elevenlabs(texto: str, voz_grave: bool) -> bytes | None:
    api_key = obtener_secreto("ELEVEN_API_KEY")
    voice_id = obtener_secreto("ELEVEN_VOICE_ID", "pNInz6obpgDQGcFmaJgB")
    limpio = preparar_texto_voz(texto)
    if not api_key or not limpio:
        return None

    try:
        resp = requests.post(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id}",
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
            json={
                "text": limpio,
                "model_id": obtener_secreto("ELEVEN_MODEL_ID", "eleven_multilingual_v2"),
                "voice_settings": {
                    "stability": 0.62 if voz_grave else 0.45,
                    "similarity_boost": 0.82,
                    "style": 0.15 if voz_grave else 0.0,
                },
            },
            timeout=20,
        )
        resp.raise_for_status()
        return resp.content
    except Exception as exc:
        st.toast(f"Error de síntesis de voz: {exc}")
        return None


def activar_voz_para_texto(texto: str, idioma: str) -> None:
    locale = IDIOMAS_SOPORTADOS.get(idioma, IDIOMAS_SOPORTADOS["Español"])["locale_voz"]
    if not st.session_state.voz_grave:
        st.session_state.ultimo_audio = None
        st.session_state.voz_navegador_pendiente = None
        return

    audio = sintetizar_voz_elevenlabs(texto, st.session_state.voz_grave)
    if audio:
        st.session_state.ultimo_audio = audio
        st.session_state.voz_navegador_pendiente = None
    else:
        st.session_state.ultimo_audio = None
        st.session_state.voz_navegador_pendiente = texto
        st.session_state.voz_locale_pendiente = locale


def procesar_comando_rapido(orden: str) -> str | None:
    texto = orden.strip()
    if not texto.startswith("/"):
        return None

    partes = texto.split(maxsplit=1)
    cmd = partes[0].lower()
    arg = partes[1].strip() if len(partes) > 1 else ""

    if cmd == "/limpiar":
        st.session_state.mensajes = []
        st.session_state.ultimo_audio = None
        st.session_state.voz_navegador_pendiente = None
        return "Historial limpiado desde comando rápido."

    if cmd == "/silencio":
        st.session_state.voz_grave = False
        st.session_state.ultimo_audio = None
        st.session_state.voz_navegador_pendiente = None
        return "Voz silenciada."

    if cmd == "/voz":
        st.session_state.voz_grave = True
        return "Voz activada."

    if cmd == "/zipa":
        st.session_state.nucleo_activo = "ZIPA"
        if not arg:
            return PROTOCOLO_ZIPA
        return None

    if cmd == "/ultron":
        st.session_state.nucleo_activo = "U.L.T.R.O.N"
        if not arg:
            return PROTOCOLO_GENERAL_ULTRON
        return None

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
            return f"Idioma de respuesta cambiado a {objetivo}."
        return "Uso: /idioma es | /idioma en | /idioma pt"

    if cmd == "/modo":
        if arg:
            for m in MODOS_ULTRON:
                if arg.lower() in m.lower():
                    st.session_state.modo_ultron = m
                    return f"Modo operativo cambiado a {m}."
        return "Modos disponibles: " + ", ".join(MODOS_ULTRON)

    return "Comandos: /zipa, /ultron, /modo <nombre>, /idioma <es|en|pt>, /silencio, /voz, /limpiar"


def render_pantalla_acceso(estilo: dict, estado_enlace: str) -> None:
    render_cabecera(estilo, estado_enlace)
    _, col_centro, _ = st.columns([1, 1.2, 1])
    with col_centro:
        st.markdown('<p class="login-sub">CONTROL DE ACCESO · NODO BUIN</p>', unsafe_allow_html=True)
        with st.form("form_acceso_ultron", clear_on_submit=False):
            clave_ingresada = st.text_input(
                "Clave de acceso",
                type="password",
                placeholder="Ingresa la clave del núcleo...",
            )
            enviar = st.form_submit_button("Ingresar a U.L.T.R.O.N", use_container_width=True)

        clave_esperada = obtener_secreto("ULTRON_ACCESS_KEY", "BUIN-ULTRON")
        if enviar:
            if clave_ingresada == clave_esperada:
                st.session_state.acceso_ok = True
                st.session_state.voz_locale_pendiente = IDIOMAS_SOPORTADOS[st.session_state.idioma_ultron]["locale_voz"]
                st.session_state.voz_navegador_pendiente = PROTOCOLO_GENERAL_ULTRON
                st.rerun()
            else:
                st.error("Clave incorrecta. Acceso denegado.")


def main() -> None:
    inicializar_estado()
    estilo = ACABADOS_ESTILO.get(st.session_state.acabado, ACABADOS_ESTILO["Verde Metálico"])
    aplicar_estetica(estilo)

    online, latencia_ms = verificar_estado_red()
    estado_enlace = "ONLINE" if online else "OFFLINE"

    if not st.session_state.acceso_ok:
        render_pantalla_acceso(estilo, estado_enlace)
        return

    lat, lon, nombre_nodo = obtener_coordenadas_nodo()
    motores_nube = [
        nombre
        for nombre, clave in (("Groq", "GROQ_API_KEY"), ("Gemini", "GEMINI_API_KEY"))
        if obtener_secreto(clave)
    ]

    with st.sidebar:
        st.markdown('<p class="modos-titulo">NÚCLEO Y MODOS</p>', unsafe_allow_html=True)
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

        st.caption("Análisis integral, frío y sin concesiones bajo las órdenes de la jefa.")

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
            st.write(f"**Último motor:** `{st.session_state.ultimo_motor}`")
            if online:
                detalle_lat = f" ({latencia_ms} ms)" if latencia_ms is not None else ""
                st.success(f"Sistema ONLINE{detalle_lat}")
            else:
                st.error("Sistema OFFLINE")
            st.caption(
                "Motores nube: "
                + (", ".join(motores_nube) if motores_nube else "Sin clave configurada (respaldo local)")
            )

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
                f"**{m.get('emisor', m.get('rol', '')).upper()}** *({m.get('motor', 'N/A')})*: {m.get('texto', '')}"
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
            trad_pres = (
                traducir_texto_simultaneo(texto_pres, st.session_state.idioma_traduccion)
                if st.session_state.traductor_activo
                else ""
            )
            st.session_state.mensajes.append(
                {
                    "rol": "asistente",
                    "emisor": emisor_actual,
                    "motor": "Sistema",
                    "texto": texto_pres,
                    "traduccion": trad_pres,
                }
            )
            activar_voz_para_texto(texto_pres, "Español")
            st.rerun()

        st.session_state.voz_grave = st.checkbox("Voz masculina grave", value=st.session_state.voz_grave)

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
                else:
                    st.toast("No hay respuestas para repetir.")
        with col_limpiar:
            if st.button("Limpiar", use_container_width=True):
                st.session_state.mensajes = []
                st.session_state.ultimo_audio = None
                st.session_state.voz_navegador_pendiente = None
                st.rerun()

        if st.button("Bloquear acceso", use_container_width=True):
            st.session_state.acceso_ok = False
            st.session_state.ultimo_audio = None
            st.session_state.voz_navegador_pendiente = None
            st.rerun()

    render_cabecera(estilo, estado_enlace)

    if st.session_state.ultimo_audio:
        st.audio(st.session_state.ultimo_audio, format="audio/mpeg", autoplay=True)
        st.session_state.ultimo_audio = None
    elif st.session_state.get("voz_navegador_pendiente"):
        texto_pendiente = st.session_state.voz_navegador_pendiente
        locale_pendiente = st.session_state.get("voz_locale_pendiente", "es-CL")
        st.session_state.voz_navegador_pendiente = None
        reproducir_voz_navegador(texto_pendiente, st.session_state.voz_grave, locale_pendiente)

    for msg in st.session_state.mensajes:
        avatar_icono = "⚡" if msg["rol"] == "asistente" else "👑"
        with st.chat_message(msg["rol"], avatar=avatar_icono):
            if msg["rol"] == "asistente":
                emisor = msg.get("emisor", "U.L.T.R.O.N")
                motor = msg.get("motor", "")
                etiqueta_motor = f" · [{motor}]" if motor else ""
                st.markdown(f'<p class="msg-emisor">{emisor}{etiqueta_motor}</p>', unsafe_allow_html=True)
            st.write(msg["texto"])
            if msg.get("traduccion"):
                st.markdown(f'<div class="msg-trad">{msg["traduccion"]}</div>', unsafe_allow_html=True)

    orden = st.chat_input("Ordena a U.L.T.R.O.N o ZIPA, jefa...")
    if orden:
        trad_usuario = (
            traducir_texto_simultaneo(orden, st.session_state.idioma_traduccion)
            if st.session_state.traductor_activo
            else ""
        )
        st.session_state.mensajes.append(
            {
                "rol": "usuario",
                "texto": orden,
                "traduccion": trad_usuario,
            }
        )

        msg_cmd = procesar_comando_rapido(orden)
        if msg_cmd is not None:
            emisor_cmd = st.session_state.nucleo_activo
            st.session_state.ultimo_motor = "Sistema"
            trad_cmd = (
                traducir_texto_simultaneo(msg_cmd, st.session_state.idioma_traduccion)
                if st.session_state.traductor_activo
                else ""
            )
            st.session_state.mensajes.append(
                {
                    "rol": "asistente",
                    "emisor": emisor_cmd,
                    "motor": "Sistema",
                    "texto": msg_cmd,
                    "traduccion": trad_cmd,
                }
            )
            st.rerun()

        orden_limpia = re.sub(r"^/(zipa|ultron)\s*", "", orden.strip(), flags=re.IGNORECASE).strip() or orden.strip()
        emisor_actual = st.session_state.nucleo_activo

        respuesta, motor_usado = responder_cerebro(
            orden_limpia,
            st.session_state.modo_ultron,
            st.session_state.idioma_ultron,
            emisor_actual,
            st.session_state.mensajes,
        )
        st.session_state.ultimo_motor = motor_usado
        trad_respuesta = (
            traducir_texto_simultaneo(respuesta, st.session_state.idioma_traduccion)
            if st.session_state.traductor_activo
            else ""
        )
        st.session_state.mensajes.append(
            {
                "rol": "asistente",
                "emisor": emisor_actual,
                "motor": motor_usado,
                "texto": respuesta,
                "traduccion": trad_respuesta,
            }
        )
        activar_voz_para_texto(respuesta, st.session_state.idioma_ultron)
        st.rerun()


if __name__ == "__main__":
    main()
