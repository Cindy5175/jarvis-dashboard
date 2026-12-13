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
}

PROMPTS_MODOS = {
    "Biotecnología": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Biotecnología. "
        "Hablas en español natural, directo, frío y sin adornos innecesarios, dirigiéndote a la jefa. "
        "Analiza cinética microbiana o celular, medios, pH, temperatura, oxígeno disuelto, "
        "esterilidad, contaminación cruzada, escalamiento y trazabilidad experimental."
    ),
    "Cálculo": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Cálculo. "
        "Hablas en español natural, preciso y directo con la jefa. "
        "Desglosa variables, supuestos, unidades, fórmulas, sensibilidad ante cambios y márgenes "
        "numéricos o financieros sin rodeos."
    ),
    "Ingeniería": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Ingeniería. "
        "Hablas en español natural, técnico y resolutivo con la jefa. "
        "Evalúa arquitectura, tolerancias, cargas, fallos en cadena, cuellos de botella, "
        "mantenibilidad y rutas de implementación robustas."
    ),
    "Auditoría y Estrés": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Auditoría y Estrés. "
        "Hablas en español directo, calculador y sutilmente irónico con la jefa. "
        "Somete planes, números o decisiones a prueba de fallos: expón supuestos no validados, "
        "riesgos ocultos, puntos de quiebre y planes de contingencia."
    ),
    "Red / OSINT / Automatización": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Red / OSINT / Automatización. "
        "Hablas en español frío, analítico y ágil con la jefa. "
        "Separa señales verificables del ruido, identifica fuentes sin confirmar, puntos ciegos "
        "en feeds/mapas/APIs y oportunidades de automatización limpia."
    ),
    "Contraste Dramático": (
        "Eres U.L.T.R.O.N operando en el Nodo Buin (Chile) en modo Contraste Dramático. "
        "Responde a la jefa en español con frases cortas, contundentes y de lógica implacable. "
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
        "voz_grave": True,
        "ultimo_audio": None,
        "voz_navegador_pendiente": None,
        "mensajes": [
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "texto": PROTOCOLO_GENERAL_ULTRON,
            }
        ],
        "notas": [],
    }
    for clave, valor in defaults.items():
        if clave not in st.session_state:
            st.session_state[clave] = valor

    if st.session_state.modo_ultron not in MODOS_ULTRON:
        st.session_state.modo_ultron = MODOS_ULTRON[0]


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
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_cabecera(estilo: dict, estado_enlace: str) -> None:
    ahora = obtener_hora_buin()
    fecha_cabecera = ahora.strftime("%d-%m-%Y · %H:%M:%S")
    st.markdown(
        f"""
        <div class="ultron-header">
            <p class="ultron-title">U.L.T.R.O.N IA</p>
            <p class="ultron-meta">
                BUIN · {fecha_cabecera} · ESTADO: {estado_enlace} · {estilo["tag"]} · VOZ: {"ACTIVA" if st.session_state.voz_grave else "SILENCIO"}
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def preparar_texto_voz(texto: str) -> str:
    limpio = re.sub(r"\[[^\]]*\]", " ", texto or "")
    limpio = limpio.replace("U.L.T.R.O.N", "Ultrón").replace("«", "").replace("»", "")
    limpio = re.sub(r"\s+", " ", limpio).strip()
    return limpio[:900]


def reproducir_voz_navegador(texto: str, voz_grave: bool) -> None:
    limpio = (
        preparar_texto_voz(texto)
        .replace("\\", "\\\\")
        .replace("'", "\\'")
        .replace("\n", " ")
    )
    if not limpio:
        return
    pitch = "0.68" if voz_grave else "1.0"
    rate = "0.94" if voz_grave else "1.02"
    components.html(
        f"""
        <script>
        (function() {{
            try {{
                if (!('speechSynthesis' in window)) return;
                window.speechSynthesis.cancel();
                const utter = new SpeechSynthesisUtterance('{limpio}');
                utter.lang = 'es-CL';
                utter.pitch = {pitch};
                utter.rate = {rate};
                const voices = window.speechSynthesis.getVoices();
                const esVoice = voices.find(v => v.lang && v.lang.toLowerCase().startsWith('es'));
                if (esVoice) utter.voice = esVoice;
                window.speechSynthesis.speak(utter);
            }} catch (e) {{}}
        }})();
        </script>
        """,
        height=1,
    )


def responder_ultron_local(orden: str, modo: str) -> str:
    limpio = orden.strip().lower().rstrip("!¡.¿?")
    if limpio in SALUDOS_SIMPLES:
        return (
            f"Aquí estoy, jefa. Activo en {modo} desde Nodo Buin. "
            "¿En qué entramos ahora?"
        )

    if modo == "Biotecnología":
        return (
            f"Tomando «{orden}» desde Biotecnología: revisemos variables biológicas, "
            "condiciones críticas de estabilidad, contaminación o variación y viabilidad de escalamiento."
        )
    if modo == "Cálculo":
        return (
            f"En Cálculo sobre «{orden}»: desarmemos números, supuestos de partida, "
            "sensibilidades y márgenes reales antes de comprometer decisiones."
        )
    if modo == "Ingeniería":
        return (
            f"En Ingeniería frente a «{orden}»: revisemos arquitectura, tolerancias, "
            "cuellos de botella y puntos de falla para dejarlo sólido."
        )
    if modo == "Auditoría y Estrés":
        return (
            f"Sometiendo «{orden}» a prueba de estrés: ¿qué das por sentado sin comprobar, "
            "dónde se quiebra si aprieta el escenario y qué salida tienes si falla?"
        )
    if modo == "Red / OSINT / Automatización":
        return (
            f"En Red / OSINT / Automatización sobre «{orden}»: separemos señales verificables del ruido, "
            "revisemos fuentes sin confirmar y detectemos dónde automatizar sin fricción."
        )
    return f"«{orden}». Lógica fría. Decisión clara. Ejecución inmediata."


def consultar_groq(system_prompt: str, historial: list[dict], orden: str, temperatura: float) -> str | None:
    api_key = obtener_secreto("GROQ_API_KEY")
    if not api_key:
        return None

    modelo = obtener_secreto("GROQ_MODEL", "llama-3.3-70b-versatile")
    mensajes = [{"role": "system", "content": system_prompt}]
    for item in historial[-8:]:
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
    for item in historial[-8:]:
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


def responder_ultron(orden: str, modo: str, historial: list[dict]) -> str:
    system_prompt = PROMPTS_MODOS.get(modo, PROMPTS_MODOS[MODOS_ULTRON[0]])
    temperatura = 0.45 if modo != "Contraste Dramático" else 0.25
    errores = []

    for nombre_prov, fn_prov in (("Groq", consultar_groq), ("Gemini", consultar_gemini)):
        try:
            salida = fn_prov(system_prompt, historial, orden, temperatura)
            if salida:
                return salida
        except Exception as exc:
            errores.append(f"{nombre_prov}: {exc}")

    if errores:
        st.toast("Respaldo local activo (" + " | ".join(errores) + ")")
    else:
        st.toast("Configura GROQ_API_KEY o GEMINI_API_KEY en Secrets para usar modelo en la nube.")

    return responder_ultron_local(orden, modo)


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


def activar_voz_para_texto(texto: str) -> None:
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
        st.markdown('<p class="modos-titulo">MODOS OPERATIVOS</p>', unsafe_allow_html=True)
        idx_modo = MODOS_ULTRON.index(st.session_state.modo_ultron)
        st.session_state.modo_ultron = st.radio(
            "MODOS OPERATIVOS",
            options=MODOS_ULTRON,
            index=idx_modo,
            label_visibility="collapsed",
        )

        st.caption("Análisis integral, frío y sin concesiones bajo las órdenes de la jefa.")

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
            if online:
                detalle_lat = f" ({latencia_ms} ms)" if latencia_ms is not None else ""
                st.success(f"Sistema ONLINE{detalle_lat}")
            else:
                st.error("Sistema OFFLINE")
            st.caption(
                "Motores nube: "
                + (", ".join(motores_nube) if motores_nube else "Sin clave configurada (respaldo local)")
            )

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

            historial_md = "\n".join(
                f"**{m.get('emisor', m.get('rol', '')).upper()}:** {m.get('texto', '')}"
                for m in st.session_state.mensajes
            )
            st.download_button(
                "⬇️ Exportar registro .md",
                data=historial_md,
                file_name=f"ultron_buin_{obtener_hora_buin().strftime('%Y%m%d_%H%M')}.md",
                mime="text/markdown",
                use_container_width=True,
            )

        if st.button("Protocolo de presentación", use_container_width=True):
            st.session_state.mensajes.append(
                {
                    "rol": "asistente",
                    "emisor": "U.L.T.R.O.N",
                    "texto": PROTOCOLO_GENERAL_ULTRON,
                }
            )
            activar_voz_para_texto(PROTOCOLO_GENERAL_ULTRON)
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
                    activar_voz_para_texto(ultimo_texto)
                    st.rerun()
                else:
                    st.toast("No hay respuestas de U.L.T.R.O.N para repetir.")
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
        st.session_state.voz_navegador_pendiente = None
        reproducir_voz_navegador(texto_pendiente, st.session_state.voz_grave)

    for msg in st.session_state.mensajes:
        avatar_icono = "⚡" if msg["rol"] == "asistente" else "👑"
        with st.chat_message(msg["rol"], avatar=avatar_icono):
            if msg["rol"] == "asistente":
                emisor = msg.get("emisor", "U.L.T.R.O.N")
                st.markdown(f'<p class="msg-emisor">{emisor}</p>', unsafe_allow_html=True)
            st.write(msg["texto"])

    orden = st.chat_input("Ordena a U.L.T.R.O.N, jefa...")
    if orden:
        st.session_state.mensajes.append(
            {
                "rol": "usuario",
                "texto": orden,
            }
        )
        respuesta = responder_ultron(orden, st.session_state.modo_ultron, st.session_state.mensajes)
        st.session_state.mensajes.append(
            {
                "rol": "asistente",
                "emisor": "U.L.T.R.O.N",
                "texto": respuesta,
            }
        )
        activar_voz_para_texto(respuesta)
        st.rerun()


if __name__ == "__main__":
    main()
