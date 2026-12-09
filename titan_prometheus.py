import json, os, re
from datetime import datetime
from urllib import error, request
from zoneinfo import ZoneInfo
import streamlit as st
from streamlit.components.v1 import html as st_html

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_ACCESO_ULTRON = "lajefa"
DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre",
]


def _ahora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


def _formatear_fecha_hora(dt: datetime) -> tuple[str, str]:
    return (
        f"{DIAS_ES[dt.weekday()]}, {dt.day} de {MESES_ES[dt.month - 1]} de {dt.year}",
        dt.strftime("%H:%M:%S"),
    )


def _obtener_api_key(nombre: str) -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre]:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return os.environ.get(nombre, "").strip()


def _init_ultron_state() -> None:
    ahora = _ahora_buin()
    st.session_state.setdefault("ultron_autenticado", False)
    st.session_state.setdefault("ultron_clave_activa", CLAVE_ACCESO_ULTRON)
    st.session_state.setdefault(
        "ultron_chat",
        [
            {
                "rol": "ultron",
                "hora": ahora.strftime("%H:%M:%S"),
                "texto": "Enlace activo. ¿Qué quieres analizar, consultar o resolver hoy?",
            }
        ],
    )
    st.session_state.setdefault("ultron_voz_trigger", None)
    st.session_state.setdefault(
        "ultron_logs",
        [
            {
                "hora": ahora.strftime("%H:%M:%S"),
                "modulo": "NÚCLEO ULTRON.IA",
                "evento": "Subsistema analítico inicializado y sincronizado.",
                "nivel": "NORMAL",
            }
        ],
    )
    st.session_state.setdefault(
        "ultron_objectives",
        [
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
        ],
    )


def _registrar_evento(modulo: str, evento: str, nivel: str = "NORMAL") -> None:
    st.session_state.ultron_logs.insert(
        0,
        {
            "hora": _ahora_buin().strftime("%H:%M:%S"),
            "modulo": modulo,
            "evento": evento,
            "nivel": nivel,
        },
    )


def _llamar_openai(historial: list[dict], mensaje_usuario: str, contexto_sistema: str) -> str | None:
    api_key = _obtener_api_key("OPENAI_API_KEY")
    if not api_key:
        return None
    messages = [{"role": "system", "content": contexto_sistema}]
    for item in historial[-8:]:
        txt = (item.get("texto") or "").strip()
        if txt:
            messages.append(
                {
                    "role": "assistant" if item.get("rol") == "ultron" else "user",
                    "content": txt,
                }
            )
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
            return ((choices[0].get("message") or {}).get("content") or "").strip() or None
    except (error.URLError, TimeoutError, ValueError, KeyError):
        return None
    return None


def _llamar_gemini(historial: list[dict], mensaje_usuario: str, contexto_sistema: str) -> str | None:
    api_key = _obtener_api_key("GEMINI_API_KEY")
    if not api_key:
        return None
    contents = []
    for item in historial[-8:]:
        txt = (item.get("texto") or "").strip()
        if txt:
            contents.append(
                {
                    "role": "model" if item.get("rol") == "ultron" else "user",
                    "parts": [{"text": txt}],
                }
            )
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
            return "".join(p.get("text", "") for p in partes).strip() or None
    except (error.URLError, TimeoutError, ValueError, KeyError):
        return None
    return None


def _respuesta_local_fluida(mensaje_usuario: str) -> str:
    limpio = mensaje_usuario.strip()
    bajo = limpio.lower()
    fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())
    if re.search(r"\b(hola|buenas|que tal|qué tal|hey|saludos)\b", bajo):
        return "Hola. Estoy en línea y listo. Pregúntame lo que necesites o dime sobre qué quieres trabajar, revisar o simular."
    if re.search(r"\b(como estas|cómo estás|como andas|cómo andas)\b", bajo):
        return "Operativo y atento. Sin fallas en el núcleo. ¿En qué te ayudo ahora?"
    if any(k in bajo for k in ["hora", "fecha", "día", "dia", "hoy", "buin"]):
        return f"En Buin, Chile son las {hora_str} del {fecha_str}."
    if any(k in bajo for k in ["precio", "venta", "codester", "24", "licencia"]):
        return "Para PromptFlow Studio en Codester, $24 USD en licencia regular equilibra bien el valor percibido con una ganancia neta de $16.80 USD por venta."
    if any(k in bajo for k in ["riesgo", "alerta", "anomalia", "anomalía", "radar"]):
        return "El radar de anomalías está listo para comparar un valor base frente a uno observado y avisarte si cruza tu umbral."
    if limpio.endswith("?") or any(
        bajo.startswith(w)
        for w in (
            "que ", "qué ", "como ", "cómo ", "por que ", "por qué ",
            "cuando ", "cuándo ", "donde ", "dónde ", "cual ", "cuál ",
            "cuanto ", "cuánto ",
        )
    ):
        return f"Buena pregunta sobre '{limpio}'. Si conectas OPENAI_API_KEY o GEMINI_API_KEY en Secrets responderé preguntas abiertas con detalle."
    return f"Entendido: '{limpio}'. Lo anoto en la sesión. ¿Qué quieres revisar o calcular?"


def _generar_respuesta_ultron(mensaje_usuario: str) -> str:
    fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())
    ctx = (
        f"Eres ULTRON.IA, asistente analítico y directo en Streamlit. "
        f"Responde siempre en español claro y natural. Contexto: {fecha_str}, {hora_str} en Buin, Chile."
    )
    hist = st.session_state.get("ultron_chat", [])
    return (
        _llamar_openai(hist, mensaje_usuario, ctx)
        or _llamar_gemini(hist, mensaje_usuario, ctx)
        or _respuesta_local_fluida(mensaje_usuario)
    )


def _disparar_voz_masculina(texto: str, rate: float = 0.96, pitch: float = 0.78) -> None:
    js_html = (
        "<script>"
        "const U_TXT=" + json.dumps(str(texto)) + ";const U_RATE=" + json.dumps(float(rate)) + ";const U_PITCH=" + json.dumps(float(pitch)) + ";"
        "(function(){if(!('speechSynthesis' in window))return;"
        "const hints=['jorge','diego','carlos','juan','mateo','alejandro','pablo','enrique','miguel','david','daniel','mark','alex','male','man','guy','arthur','george'];"
        "function go(){const s=window.speechSynthesis,vs=s.getVoices()||[];"
        "const sc=vs.map(v=>{const n=(v.name||'').toLowerCase(),l=(v.lang||'').toLowerCase();let p=0;if(l.startsWith('es'))p+=30;if(hints.some(h=>n.includes(h)))p+=50;if(n.includes('google')&&l.startsWith('es'))p+=10;return{v,p};}).sort((a,b)=>b.p-a.p);"
        "s.cancel();const u=new SpeechSynthesisUtterance(U_TXT);if(sc.length&&sc[0].p>0){u.voice=sc[0].v;u.lang=sc[0].v.lang||'es-CL';}else{u.lang='es-CL';}u.rate=U_RATE;u.pitch=U_PITCH;s.speak(u);}"
        "if(window.speechSynthesis.getVoices().length>0)go();else{window.speechSynthesis.onvoiceschanged=go;setTimeout(go,150);}})();"
        "</script>"
    )
    st_html(js_html, height=0)


def _inyectar_estilo_ultron() -> None:
    st.markdown(
        "<style>"
        "section[data-testid='stSidebar']{min-width:3
