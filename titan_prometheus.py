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
                window.speechSynthesis.onvoiceschanged = speakWithMaleVoice;
                setTimeout(speakWithMaleVoice, 150);
            }}
        }})();
        </script>
        """,
        height=0,
    )


def _inyectar_estilo_ultron() -> None:
    """Aplica la estética carmesí/oscura de ULTRON.IA con distribución simétrica tipo panel de control."""
    st.markdown(
        """
        <style>
        .ultron-sidebar-card {
            background: rgba(24, 24, 27, 0.92);
            border: 1px solid rgba(220, 38, 38, 0.30);
            border-radius: 10px;
            padding: 14px;
            margin-bottom: 12px;
        }
        .ultron-core-badge {
            text-align: center;
            font-weight: 700;
            font-size: 0.92rem;
            letter-spacing: 0.06em;
            color: #fca5a5;
            margin-top: 6px;
        }
        .ultron-hud-banner {
            background: linear-gradient(90deg, rgba(69, 10, 10, 0.88), rgba(24, 24, 27, 0.94));
            border: 1px solid rgba(220, 38, 38, 0.42);
            border-left: 4px solid #dc2626;
            border-radius: 10px;
            padding: 14px 18px;
            margin-bottom: 12px;
        }
        .ultron-hud-kicker {
            font-size: 0.75rem;
            letter-spacing: 0.08em;
            color: #fca5a5;
            font-weight: 600;
            margin: 0 0 4px 0;
        }
        .ultron-hud-title {
            font-size: 1.35rem;
            font-weight: 800;
            letter-spacing: 0.07em;
            color: #f4f4f5;
            margin: 0;
        }
        .ultron-hud-sub {
            font-size: 0.83rem;
            color: #d4d4d8;
            margin: 4px 0 0 0;
        }
        .ultron-kpi-box {
            background: rgba(24, 24, 27, 0.92);
            border: 1px solid rgba(220, 38, 38, 0.32);
            border-radius: 8px;
            padding: 10px 12px;
            margin-bottom: 12px;
        }
        .ultron-kpi-label {
            font-size: 0.72rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            color: #a1a1aa;
            margin: 0;
        }
        .ultron-kpi-val {
            font-size: 1.02rem;
            font-weight: 700;
            color: #fca5a5;
            font-variant-numeric: tabular-nums;
            margin: 3px 0 0 0;
        }
        .ultron-chat-box {
            background: rgba(15, 23, 42, 0.55);
            border: 1px solid rgba(220, 38, 38, 0.28);
            border-radius: 10px;
            padding: 14px 16px;
            margin-bottom: 12px;
        }
        .ultron-badge {
            display: inline-block;
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.75rem;
            font-weight: 600;
            margin-left: 6px;
        }
        .ultron-badge-critico {
            color: #fca5a5;
            background: rgba(220, 38, 38, 0.22);
            border: 1px solid rgba(248, 113, 113, 0.45);
        }
        .ultron-badge-moderado {
            color: #fcd34d;
            background: rgba(217, 119, 6, 0.20);
            border: 1px solid rgba(251, 191, 36, 0.40);
        }
        .ultron-badge-bajo {
            color: #e4e4e7;
            background: rgba(113, 113, 122, 0.22);
            border: 1px solid rgba(161, 161, 170, 0.35);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _inyectar_reloj_vivo() -> None:
    """Actualiza segundo a segundo la hora de Buin en el encabezado sin recargar la página."""
    st_html(
        """
        <script>
        (function() {
            function tickClock() {
                const el = window.parent.document.getElementById("ultron-live-clock");
                if (!el) return;
                const now = new Date();
                const opts = {
                    timeZone: "America/Santiago",
                    hour: "2-digit",
                    minute: "2-digit",
                    second: "2-digit",
                    hour12: false
                };
                el.textContent = new Intl.DateTimeFormat("es-CL", opts).format(now) + " CLT";
            }
            tickClock();
            if (window.__ultronClockInterval) {
                clearInterval(window.__ultronClockInterval);
            }
            window.__ultronClockInterval = setInterval(tickClock, 1000);
        })();
        </script>
        """,
        height=0,
    )


def _render_columna_izquierda() -> None:
    """Columna lateral de control y acciones rápidas, siguiendo la distribución de J.A.R.V.I.S."""
    st.markdown(
        """
        <div class="ultron-sidebar-card">
            <div class="ultron-core-badge">NÚCLEO BUIN // ULTRON.IA</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown("**Arsenal de Control**")

    if st.button("Purgar Chat", key="side_purgar_chat", use_container_width=True):
        st.session_state.ultron_chat = []
        st.rerun()

    if st.button("Bloquear Sistema", key="side_bloquear", use_container_width=True):
        st.session_state.ultron_autenticado = False
        st.rerun()

    if st.button("Reinicio Total", key="side_reinicio", use_container_width=True):
        for k in [
            "ultron_chat",
            "ultron_logs",
            "ultron_objectives",
            "ultron_voz_trigger",
        ]:
            st.session_state.pop(k, None)
        _init_ultron_state()
        st.rerun()

    if st.button("Sincronizar Hora", key="side_sync_hora", use_container_width=True):
        st.rerun()

    tiene_motor_ia = bool(_obtener_api_key("OPENAI_API_KEY") or _obtener_api_key("GEMINI_API_KEY"))
    estado_motor = "LLM Conectado" if tiene_motor_ia else "Modo Local"
    st.markdown(f"- **Voz masculina:** Activa")
    st.markdown(f"- **Motor chat:** {estado_motor}")


def _render_hud_superior() -> None:
    """Cabecera principal y barra de indicadores en fila como el panel derecho de J.A.R.V.I.S."""
    ahora = _ahora_buin()
    fecha_str, hora_str = _formatear_fecha_hora(ahora)
    tiene_motor_ia = bool(_obtener_api_key("OPENAI_API_KEY") or _obtener_api_key("GEMINI_API_KEY"))
    alertas_criticas = sum(
        1 for item in st.session_state.ultron_logs if item.get("nivel") == "CRÍTICO"
    )
    objetivos_activos = len(st.session_state.ultron_objectives)

    st.markdown(
        f"""
        <div class="ultron-hud-banner">
            <p class="ultron-hud-kicker">ULTRON-HUD // NODO BUIN (-33.73°S, -70.74°W)</p>
            <p class="ultron-hud-title">ULTRON.IA</p>
            <p class="ultron-hud-sub">{fecha_str} · Satelital // Buin, Chile</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    k1, k2, k3, k4 = st.columns(4)
    with k1:
        st.markdown(
            f"""
            <div class="ultron-kpi-box">
                <p class="ultron-kpi-label">Hora Buin</p>
                <p class="ultron-kpi-val" id="ultron-live-clock">{hora_str} CLT</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k2:
        st.markdown(
            f"""
            <div class="ultron-kpi-box">
                <p class="ultron-kpi-label">Núcleo Chat</p>
                <p class="ultron-kpi-val">{"OPENAI / LLM" if tiene_motor_ia else "LOCAL"}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k3:
        st.markdown(
            f"""
            <div class="ultron-kpi-box">
                <p class="ultron-kpi-label">Alertas Críticas</p>
                <p class="ultron-kpi-val">{alertas_criticas}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with k4:
        st.markdown(
            f"""
            <div class="ultron-kpi-box">
                <p class="ultron-kpi-label">Objetivos Activos</p>
                <p class="ultron-kpi-val">{objetivos_activos}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_consola_chat() -> None:
    """Consola principal de chat con voz masculina y entrada de texto abajo como en J.A.R.V.I.S."""
    rate_voz = float(st.session_state.get("voz_rate", 0.96))
    pitch_voz = float(st.session_state.get("voz_pitch", 0.78))

    b1, b2, b3 = st.columns([2, 2, 1])
    with b1:
        if st.button("Escuchar última respuesta", key="btn_leer_ultimo", use_container_width=True):
            respuestas = [m["texto"] for m in st.session_state.ultron_chat if m["rol"] == "ultron"]
            if respuestas:
                st.session_state.ultron_voz_trigger = {
                    "texto": respuestas[-1],
                    "rate": rate_voz,
                    "pitch": pitch_voz,
                }
                st.rerun()
    with b2:
        if st.button("Probar voz masculina", key="btn_test_voz_hud", use_container_width=True):
            st.session_state.ultron_voz_trigger = {
                "texto": "Sistema ULTRON.IA en línea. Protocolos de análisis activos.",
                "rate": rate_voz,
                "pitch": pitch_voz,
            }
            st.rerun()
    with b3:
        if st.button("Limpiar", key="btn_limpiar_chat_hud", use_container_width=True):
            st.session_state.ultron_chat = []
            st.rerun()

    st.markdown('<div class="ultron-chat-box">', unsafe_allow_html=True)
    if st.session_state.ultron_chat:
        for msg in st.session_state.ultron_chat[-8:]:
            etiqueta = "ULTRON.IA" if msg["rol"] == "ultron" else "OPERADOR"
            st.markdown(f"**`[{msg['hora']}] {etiqueta}`:** {msg['texto']}")
    else:
        st.caption("Sin mensajes en la consola activa.")
    st.markdown("</div>", unsafe_allow_html=True)

    with st.form("form_chat_ultron", clear_on_submit=True):
        c_txt, c_btn = st.columns([5, 1])
        with c_txt:
            prompt_msg = st.text_input(
                "Escribe tu orden o conversa con ULTRON.IA",
                placeholder="Escribe tu orden, pregunta o análisis...",
                label_visibility="collapsed",
            )
        with c_btn:
            enviar = st.form_submit_button("Enviar", use_container_width=True)

    if enviar and prompt_msg.strip():
        ahora_str = _ahora_buin().strftime("%H:%M:%S")
        texto_u = prompt_msg.strip()
        respuesta_u = _generar_respuesta_ultron(texto_u)
        st.session_state.ultron_chat.append({"rol": "usuario", "hora": ahora_str, "texto": texto_u})
        st.session_state.ultron_chat.append({"rol": "ultron", "hora": ahora_str, "texto": respuesta_u})
        _registrar_evento("CHAT ULTRON.IA", f"Consulta procesada: {texto_u[:60]}", "NORMAL")
        st.session_state.ultron_voz_trigger = {
            "texto": respuesta_u,
            "rate": rate_voz,
            "pitch": pitch_voz,
        }
        st.rerun()


def _modulo_control_acceso() -> None:
    """Control de contraseña y ajuste de voz masculina."""
    with st.expander("Clave de Acceso y Voz de Hombre", expanded=False):
        c1, c2 = st.columns(2)
        with c1:
            nueva_clave = st.text_input(
                "Clave actual del núcleo",
                value=st.session_state.ultron_clave_activa,
                type="password",
                key="input_nueva_clave",
            )
            if st.button("Guardar clave", key="btn_guardar_clave", use_container_width=True):
                if nueva_clave.strip():
                    st.session_state.ultron_clave_activa = nueva_clave.strip()
                    _registrar_evento("SEGURIDAD", "Clave de acceso actualizada.", "MODERADO")
                    st.success("Clave actualizada.")
        with c2:
            st.slider("Velocidad de voz", 0.75, 1.15, 0.96, 0.01, key="voz_rate")
            st.slider("Tono grave (voz masculina)", 0.55, 1.00, 0.78, 0.01, key="voz_pitch")


def _modulo_radar_anomalias() -> None:
    """1. Radar de anomalías y alertas inteligentes."""
    with st.expander("1. Radar de Anomalías y Alertas Inteligentes", expanded=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            valor_base = st.number_input("Valor de referencia", value=100.0, step=1.0, key="radar_base")
        with c2:
            valor_actual = st.number_input("Valor observado", value=106.5, step=0.5, key="radar_actual")
        with c3:
            umbral_pct = st.slider(
                "Umbral de alerta (%)",
                min_value=1.0,
                max_value=25.0,
                value=5.0,
                step=0.5,
                key="radar_umbral",
            )

        variacion_pct = ((valor_actual - valor_base) / valor_base * 100.0) if valor_base != 0 else 0.0
        anomalia_detectada = abs(variacion_pct) >= umbral_pct

        m1, m2, m3 = st.columns(3)
        m1.metric("Variación", f"{variacion_pct:+.2f}%")
        m2.metric("Umbral activo", f"±{umbral_pct:.1f}%")
        m3.metric("Estado del radar", "ANOMALÍA" if anomalia_detectada else "ESTABLE")

        if anomalia_detectada:
            st.warning(
                f"Desviación detectada ({variacion_pct:+.2f}%), supera el umbral de ±{umbral_pct:.1f}%."
            )
            if st.button("Registrar alerta en bitácora", key="btn_radar_log"):
                _registrar_evento(
                    "RADAR DE ANOMALÍAS",
                    f"Desviación {variacion_pct:+.2f}% (base {valor_base} -> actual {valor_actual}).",
                    "CRÍTICO",
                )
                st.success("Alerta registrada en la bitácora.")
        else:
            st.info("Parámetros dentro del margen esperado. Sin anomalías críticas.")


def _modulo_simulador_escenarios() -> None:
    """2. Simulador de escenarios (What-If)."""
    with st.expander("2. Simulador de Escenarios (What-If)", expanded=False):
        c1, c2, c3 = st.columns(3)
        with c1:
            monto_inicial = st.number_input("Monto / Escala base", value=1000.0, step=50.0, key="sim_base")
        with c2:
            ajuste_pct = st.slider(
                "Ajuste proyectado (%)",
                min_value=-50.0,
                max_value=100.0,
                value=15.0,
                step=1.0,
                key="sim_ajuste",
            )
        with c3:
            ciclos = st.number_input("Ciclos / Periodos", min_value=1, max_value=36, value=3, step=1, key="sim_ciclos")

        factor = 1.0 + (ajuste_pct / 100.0)
        proyeccion_final = monto_inicial * (factor ** ciclos)
        delta_total = proyeccion_final - monto_inicial

        m1, m2, m3 = st.columns(3)
        m1.metric("Proyección final", f"{proyeccion_final:,.2f}")
        m2.metric("Impacto neto", f"{delta_total:+,.2f}")
        m3.metric("Factor acumulado", f"{(factor ** ciclos):.2f}x")

        if st.button("Guardar escenario en bitácora", key="btn_sim_log"):
            _registrar_evento(
                "SIMULADOR WHAT-IF",
                f"Base {monto_inicial:,.2f} con {ajuste_pct:+.1f}% en {ciclos} ciclos -> {proyeccion_final:,.2f}.",
                "MODERADO",
            )
            st.success("Escenario guardado en la bitácora.")


def _modulo_analizador_texto() -> None:
    """3. Analizador de texto y patrones."""
    with st.expander("3. Analizador de Texto y Patrones", expanded=False):
        texto_entrada = st.text_area(
            "Texto a inspeccionar",
            height=110,
            placeholder="Pega aquí un informe, nota o texto para extraer métricas, frases clave y patrones...",
            key="txt_input",
        )

        if texto_entrada.strip():
            palabras = re.findall(r"\b\w+\b", texto_entrada.lower())
            oraciones = [s.strip() for s in re.split(r"[.!?]+", texto_entrada) if s.strip()]
            stopwords = {
                "de", "la", "el", "en", "y", "a", "los", "las", "del", "que", "un", "una",
                "por", "con", "para", "se", "es", "al", "lo", "como", "más", "pero", "su",
            }
            frecuencias = {}
            for p in palabras:
                if len(p) > 2 and p not in stopwords:
                    frecuencias[p] = frecuencias.get(p, 0) + 1

            top_patrones = sorted(frecuencias.items(), key=lambda x: x[1], reverse=True)[:5]

            c1, c2, c3 = st.columns(3)
            c1.metric("Palabras", len(palabras))
            c2.metric("Oraciones", len(oraciones))
            c3.metric("Términos únicos", len(set(palabras)))

            resumen_corto = oraciones[0] if oraciones else texto_entrada.strip()[:160]
            st.markdown("**Resumen de primera línea / foco:**")
            st.write(resumen_corto)

            if top_patrones:
                patrones_str = ", ".join([f"`{k}` ({v})" for k, v in top_patrones])
                st.markdown(f"**Patrones recurrentes:** {patrones_str}")
        else:
            st.caption("Ingresa un texto para calcular métricas y patrones clave.")


def _modulo_bitacora_decisiones() -> None:
    """4. Registro de decisiones y bitácora del sistema."""
    with st.expander("4. Registro de Decisiones y Bitácora del Sistema", expanded=False):
        c1, c2, c3 = st.columns([2, 3, 1])
        with c1:
            nivel_nuevo = st.selectbox("Nivel", ["NORMAL", "MODERADO", "CRÍTICO"], key="log_nivel")
        with c2:
            nota_decision = st.text_input(
                "Decisión o evento del sistema",
                placeholder="Ej. Se aprueba estrategia de precio en $24 USD",
                key="log_nota",
            )
        with c3:
            st.write("")
            st.write("")
            if st.button("Anotar", key="btn_log_add", use_container_width=True):
                if nota_decision.strip():
                    _registrar_evento("DECISIÓN MANUAL", nota_decision.strip(), nivel_nuevo)
                    st.rerun()

        col_ctrl1, col_ctrl2 = st.columns([4, 1])
        with col_ctrl2:
            if st.button("Purgar bitácora", key="btn_log_clear", use_container_width=True):
                st.session_state.ultron_logs = []
                st.rerun()

        if st.session_state.ultron_logs:
            for item in st.session_state.ultron_logs[:10]:
                st.markdown(
                    f"- **`[{item['hora']}]`** **{item['modulo']}** (`{item['nivel']}`) — {item['evento']}"
                )
        else:
            st.caption("Bitácora vacía.")


def _modulo_monitor_objetivos() -> None:
    """5. Monitor de tareas y objetivos críticos."""
    with st.expander("5. Monitor de Tareas y Objetivos Críticos", expanded=False):
        c1, c2, c3, c4 = st.columns([3, 2, 2, 1])
        with c1:
            nuevo_obj = st.text_input(
                "Nuevo objetivo",
                placeholder="Ej. Subir capturas de pantalla a Codester",
                key="obj_titulo",
            )
        with c2:
            nueva_prio = st.selectbox("Prioridad", ["CRÍTICO", "MODERADO", "BAJO"], key="obj_prio")
        with c3:
            nuevo_prog = st.slider("Avance (%)", 0, 100, 25, step=5, key="obj_prog")
        with c4:
            st.write("")
            st.write("")
            if st.button("Añadir", key="btn_obj_add", use_container_width=True):
                if nuevo_obj.strip():
                    st.session_state.ultron_objectives.append(
                        {
                            "titulo": nuevo_obj.strip(),
                            "prioridad": nueva_prio,
                            "progreso": nuevo_prog,
                        }
                    )
                    st.rerun()

        for idx, obj in enumerate(st.session_state.ultron_objectives):
            badge_class = {
                "CRÍTICO": "ultron-badge-critico",
                "MODERADO": "ultron-badge-moderado",
                "BAJO": "ultron-badge-bajo",
            }.get(obj["prioridad"], "ultron-badge-bajo")

            r1, r2, r3 = st.columns([4, 3, 1])
            with r1:
                st.markdown(
                    f"**{obj['titulo']}** <span class='ultron-badge {badge_class}'>{obj['prioridad']}</span>",
                    unsafe_allow_html=True,
                )
            with r2:
                nuevo_val = st.slider(
                    f"Progreso #{idx + 1}",
                    0,
                    100,
                    int(obj["progreso"]),
                    step=5,
                    key=f"slider_obj_{idx}",
                    label_visibility="collapsed",
                )
                st.session_state.ultron_objectives[idx]["progreso"] = nuevo_val
                st.progress(nuevo_val / 100.0)
            with r3:
                if st.button("Quitar", key=f"del_obj_{idx}", use_container_width=True):
                    st.session_state.ultron_objectives.pop(idx)
                    st.rerun()


def render_ultron_suite() -> None:
    """Renderiza ULTRON.IA con distribución de dos columnas similar a J.A.R.V.I.S."""
    _init_ultron_state()
    _inyectar_estilo_ultron()

    if not st.session_state.ultron_autenticado:
        _, col_login, _ = st.columns([1, 2, 1])
        with col_login:
            st.markdown(
                """
                <div class="ultron-hud-banner">
                    <p class="ultron-hud-kicker">ULTRON-HUD // ACCESO PROTEGIDO</p>
                    <p class="ultron-hud-title">ULTRON.IA</p>
                    <p class="ultron-hud-sub">Ingresa la clave de seguridad para activar el núcleo.</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            with st.form("form_login_ultron"):
                clave_ingresada = st.text_input("Contraseña de acceso", type="password")
                entrar = st.form_submit_button("Desbloquear ULTRON.IA", use_container_width=True)
            if entrar:
                if clave_ingresada == st.session_state.ultron_clave_activa:
                    st.session_state.ultron_autenticado = True
                    _registrar_evento("ACCESO", "Sesión de ULTRON.IA desbloqueada.", "NORMAL")
                    st.rerun()
                else:
                    st.error("Clave incorrecta. Intenta nuevamente.")
        return

    col_lateral, col_principal = st.columns([1, 3.2], gap="large")

    with col_lateral:
        _render_columna_izquierda()

    with col_principal:
        _render_hud_superior()
        _render_consola_chat()
        _modulo_control_acceso()
        _modulo_radar_anomalias()
        _modulo_simulador_escenarios()
        _modulo_analizador_texto()
        _modulo_bitacora_decisiones()
        _modulo_monitor_objetivos()
        _inyectar_reloj_vivo()

    if st.session_state.ultron_voz_trigger:
        voz_data = st.session_state.ultron_voz_trigger
        st.session_state.ultron_voz_trigger = None
        _disparar_voz_masculina(
            voz_data["texto"],
            rate=voz_data.get("rate", 0.96),
            pitch=voz_data.get("pitch", 0.78),
        )


if __name__ == "__main__":
    st.set_page_config(page_title="ULTRON.IA", layout="wide")
    render_ultron_suite()
