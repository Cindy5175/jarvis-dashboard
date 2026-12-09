import json
import os
import re
from datetime import datetime
from urllib import error, request
from zoneinfo import ZoneInfo
import streamlit as st
from streamlit.components.v1 import html as st_html


TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_ACCESO_ULTRON = "ULTRON-01"

DIAS_ES = [
    "Lunes",
    "Martes",
    "Miércoles",
    "Jueves",
    "Viernes",
    "Sábado",
    "Domingo",
]
MESES_ES = [
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
]


def _ahora_buin() -> datetime:
    """Devuelve la fecha y hora actual en la zona horaria de Buin, Chile."""
    return datetime.now(TZ_BUIN)


def _formatear_fecha_hora(dt: datetime) -> tuple[str, str]:
    """Formatea fecha en español y hora en formato 24h."""
    dia_semana = DIAS_ES[dt.weekday()]
    mes_nombre = MESES_ES[dt.month - 1]
    fecha_str = f"{dia_semana}, {dt.day} de {mes_nombre} de {dt.year}"
    hora_str = dt.strftime("%H:%M:%S")
    return fecha_str, hora_str


def _obtener_api_key(nombre: str) -> str:
    """Lee una clave desde st.secrets o variables de entorno sin lanzar errores."""
    try:
        if nombre in st.secrets and st.secrets[nombre]:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return os.environ.get(nombre, "").strip()


def _init_ultron_state() -> None:
    """Inicializa el estado de sesión de ULTRON.IA sin pisar otras claves."""
    ahora = _ahora_buin()
    if "ultron_autenticado" not in st.session_state:
        st.session_state.ultron_autenticado = False
    if "ultron_clave_activa" not in st.session_state:
        st.session_state.ultron_clave_activa = CLAVE_ACCESO_ULTRON
    if "ultron_chat" not in st.session_state:
        st.session_state.ultron_chat = [
            {
                "rol": "ultron",
                "hora": ahora.strftime("%H:%M:%S"),
                "texto": "Enlace activo. ¿Qué quieres analizar, consultar o resolver hoy?",
            }
        ]
    if "ultron_voz_trigger" not in st.session_state:
        st.session_state.ultron_voz_trigger = None
    if "ultron_logs" not in st.session_state:
        st.session_state.ultron_logs = [
            {
                "hora": ahora.strftime("%H:%M:%S"),
                "modulo": "NÚCLEO ULTRON.IA",
                "evento": "Subsistema analítico inicializado y sincronizado.",
                "nivel": "NORMAL",
            }
        ]
    if "ultron_objectives" not in st.session_state:
        st.session_state.ultron_objectives = [
            {
                "titulo": "Auditar integridad del paquete de lanzamiento",
                "prioridad": "CRÍTICO",
                "progreso": 85,
            },
            {
                "titulo": "Calibrar umbrales de alerta y simulación",
                "prioridad": "MODERADO",
                "progreso": 50,
            },
        ]


def _registrar_evento(modulo: str, evento: str, nivel: str = "NORMAL") -> None:
    """Agrega una entrada cronológica con la hora actual de Buin."""
    ahora = _ahora_buin()
    st.session_state.ultron_logs.insert(
        0,
        {
            "hora": ahora.strftime("%H:%M:%S"),
            "modulo": modulo,
            "evento": evento,
            "nivel": nivel,
        },
    )


def _llamar_gemini(historial: list[dict], mensaje_usuario: str, contexto_sistema: str) -> str | None:
    """Consulta la API de Gemini si hay GEMINI_API_KEY configurada."""
    api_key = _obtener_api_key("GEMINI_API_KEY")
    if not api_key:
        return None

    contents = []
    for item in historial[-8:]:
        role = "model" if item.get("rol") == "ultron" else "user"
        txt = (item.get("texto") or "").strip()
        if txt:
            contents.append({"role": role, "parts": [{"text": txt}]})
    contents.append({"role": "user", "parts": [{"text": mensaje_usuario}]})

    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {
        "systemInstruction": {"parts": [{"text": contexto_sistema}]},
        "contents": contents,
        "generationConfig": {"temperature": 0.65, "maxOutputTokens": 450},
    }

    req = request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        candidatos = data.get("candidates") or []
        if candidatos:
            partes = (candidatos[0].get("content") or {}).get("parts") or []
            texto = "".join(p.get("text", "") for p in partes).strip()
            if texto:
                return texto
    except (error.URLError, TimeoutError, ValueError, KeyError):
        return None
    return None


def _llamar_openai(historial: list[dict], mensaje_usuario: str, contexto_sistema: str) -> str | None:
    """Consulta la API de OpenAI si hay OPENAI_API_KEY configurada."""
    api_key = _obtener_api_key("OPENAI_API_KEY")
    if not api_key:
        return None

    messages = [{"role": "system", "content": contexto_sistema}]
    for item in historial[-8:]:
        role = "assistant" if item.get("rol") == "ultron" else "user"
        txt = (item.get("texto") or "").strip()
        if txt:
            messages.append({"role": role, "content": txt})
    messages.append({"role": "user", "content": mensaje_usuario})

    req = request.Request(
        "https://api.openai.com/v1/chat/completions",
        data=json.dumps(
            {
                "model": "gpt-4o-mini",
                "messages": messages,
                "temperature": 0.65,
                "max_tokens": 450,
            }
        ).encode("utf-8"),
        headers={
            "Content-Type": "application/json",
            "Authorization": f"Bearer {api_key}",
        },
        method="POST",
    )
    try:
        with request.urlopen(req, timeout=15) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        choices = data.get("choices") or []
        if choices:
            texto = ((choices[0].get("message") or {}).get("content") or "").strip()
            if texto:
                return texto
    except (error.URLError, TimeoutError, ValueError, KeyError):
        return None
    return None


def _respuesta_local_fluida(mensaje_usuario: str) -> str:
    """Respuesta conversacional de respaldo cuando no hay API externa configurada."""
    limpio = mensaje_usuario.strip()
    bajo = limpio.lower()
    fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())

    if re.search(r"\b(hola|buenas|que tal|qué tal|hey|saludos)\b", bajo):
        return (
            "Hola. Estoy en línea y listo. Pregúntame lo que necesites o dime sobre qué quieres "
            "trabajar, revisar o simular."
        )
    if re.search(r"\b(como estas|cómo estás|como andas|cómo andas)\b", bajo):
        return "Operativo y atento. Sin fallas en el núcleo. ¿En qué te ayudo ahora?"
    if any(k in bajo for k in ["hora", "fecha", "día", "dia", "hoy", "buin"]):
        return f"En Buin, Chile son las {hora_str} del {fecha_str}."
    if any(k in bajo for k in ["precio", "venta", "codester", "24", "licencia"]):
        return (
            "Para PromptFlow Studio en Codester, $24 USD en licencia regular equilibra bien "
            "el valor percibido con una ganancia neta de $16.80 USD por venta, dejando la extendida "
            "más arriba para uso comercial amplio."
        )
    if any(k in bajo for k in ["riesgo", "alerta", "anomalia", "anomalía", "radar"]):
        return (
            "El radar de anomalías está listo para comparar un valor base frente a uno observado "
            "y avisarte si cruza tu porcentaje límite."
        )
    if any(k in bajo for k in ["quien eres", "quién eres", "que haces", "qué haces"]):
        return (
            "Soy ULTRON.IA: un módulo de análisis, simulación, registro de decisiones y chat "
            "con enfoque directo y estratégico."
        )
    if limpio.endswith("?") or any(
        bajo.startswith(w)
        for w in (
            "que ", "qué ", "como ", "cómo ", "por que ", "por qué ",
            "cuando ", "cuándo ", "donde ", "dónde ", "cual ", "cuál ",
            "cuanto ", "cuánto ",
        )
    ):
        return (
            f"Buena pregunta sobre '{limpio}'. Ahora mismo estoy corriendo en modo local sin API "
            "externa conectada, así que si agregas OPENAI_API_KEY o GEMINI_API_KEY en Secrets "
            "podré responder cualquier pregunta abierta con detalle. Mientras tanto, dime qué "
            "dato o cálculo necesitas revisar."
        )

    return (
        f"Entendido: '{limpio}'. Lo anoto en el contexto de la sesión. Si quieres que profundice, "
        "hazme una pregunta concreta o dime qué módulo quieres usar."
    )


def _generar_respuesta_ultron(mensaje_usuario: str) -> str:
    """Genera respuesta fluida usando LLM si está disponible, o respaldo conversacional."""
    fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())
    contexto_sistema = (
        "Eres ULTRON.IA, un asistente analítico, estratégico y directo dentro de un tablero en "
        "Streamlit. Responde siempre en español natural, claro y fluido, contestando realmente "
        "lo que el usuario pregunta o comenta sin repetir fórmulas robóticas. "
        f"Contexto actual: {fecha_str}, hora {hora_str} en Buin, Chile."
    )
    historial = st.session_state.get("ultron_chat", [])

    respuesta_ia = _llamar_openai(historial, mensaje_usuario, contexto_sistema)
    if not respuesta_ia:
        respuesta_ia = _llamar_gemini(historial, mensaje_usuario, contexto_sistema)
    if respuesta_ia:
        return respuesta_ia
    return _respuesta_local_fluida(mensaje_usuario)


def _disparar_voz_masculina(texto: str, rate: float = 0.96, pitch: float = 0.78) -> None:
    """Reproduce un texto con voz masculina en el navegador usando Web Speech API."""
    payload = json.dumps({"text": texto, "rate": rate, "pitch": pitch})
    st_html(
        f"""
        <script>
        (function() {{
            const cfg = {payload};
            if (!("speechSynthesis" in window)) return;

            function speakWithMaleVoice() {{
                const synth = window.speechSynthesis;
                const voices = synth.getVoices() || [];
                const maleHints = [
                    "jorge", "diego", "carlos", "juan", "mateo", "alejandro",
                    "pablo", "enrique", "miguel", "david", "daniel", "mark",
                    "alex", "male", "man", "guy", "arthur", "george"
                ];

                const scored = voices.map((v) => {{
                    const name = (v.name || "").toLowerCase();
                    const lang = (v.lang || "").toLowerCase();
                    let score = 0;
                    if (lang.startsWith("es")) score += 30;
                    if (maleHints.some((h) => name.includes(h))) score += 50;
                    if (name.includes("google") && lang.startsWith("es")) score += 10;
                    return {{ voice: v, score: score }};
                }}).sort((a, b) => b.score - a.score);

                synth.cancel();
                const utter = new SpeechSynthesisUtterance(cfg.text);
                if (scored.length > 0 && scored[0].score > 0) {{
                    utter.voice = scored[0].voice;
                    utter.lang = scored[0].voice.lang || "es-CL";
                }} else {{
                    utter.lang = "es-CL";
                }}
                utter.rate = cfg.rate;
                utter.pitch = cfg.pitch;
                synth.speak(utter);
            }}

            if (window.speechSynthesis.getVoices().length > 0) {{
                speakWithMaleVoice();
            }} else {{
                window
