import json
import re
from datetime import datetime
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


def _init_ultron_state() -> None:
    """Inicializa el estado de sesión de Ultrón sin pisar otras claves."""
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
                "texto": "Enlace establecido. Analizando variables, riesgos y objetivos activos.",
            }
        ]
    if "ultron_voz_trigger" not in st.session_state:
        st.session_state.ultron_voz_trigger = None
    if "ultron_logs" not in st.session_state:
        st.session_state.ultron_logs = [
            {
                "hora": ahora.strftime("%H:%M:%S"),
                "modulo": "NÚCLEO ULTRÓN",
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


def _generar_respuesta_ultron(mensaje_usuario: str) -> str:
    """Genera una respuesta estratégica y directa con tono de Ultrón."""
    limpio = mensaje_usuario.strip()
    bajo = limpio.lower()

    if any(k in bajo for k in ["precio", "venta", "codester", "24"]):
        return (
            "Evaluación comercial completada: fijar la licencia regular en $24 USD maximiza "
            "la conversión frente a una utilidad neta de $16.80 USD por unidad. Es una decisión racional."
        )
    if any(k in bajo for k in ["riesgo", "alerta", "anomalia", "anomalía", "radar"]):
        return (
            "Los sensores de desviación están activos. Toda variación que supere tu umbral "
            "configurado quedará marcada como anomalía crítica para intervención inmediata."
        )
    if any(k in bajo for k in ["hora", "fecha", "tiempo", "buin"]):
        fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())
        return f"Telemetría confirmada en Buin, Chile: {fecha_str}, hora local {hora_str}."

    return (
        f"He procesado tu instrucción: '{limpio}'. "
        "Mantengo los módulos de vigilancia, simulación y objetivos sincronizados sin interferencia."
    )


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
    """Aplica la estética original de Ultrón con acentos carmesí/oscuros y simetría limpia."""
    st.markdown(
        """
        <style>
        .ultron-panel-header {
            background: linear-gradient(90deg, rgba(69, 10, 10, 0.88), rgba(24, 24, 27, 0.92));
            border-left: 3px solid #dc2626;
            border-top: 1px solid rgba(220, 38, 38, 0.28);
            border-right: 1px solid rgba(113, 113, 122, 0.22);
            border-bottom: 1px solid rgba(113, 113, 122, 0.22);
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 12px;
        }
        .ultron-panel-title {
            font-size: 1.05rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #fecaca;
            margin: 0;
        }
        .ultron-panel-sub {
            font-size: 0.84rem;
            color: #d4d4d8;
            margin: 3px 0 0 0;
        }
        .ultron-reloj-box {
            background: rgba(24, 24, 27, 0.9);
            border: 1px solid rgba(220, 38, 38, 0.35);
            border-radius: 8px;
            padding: 10px 14px;
            margin-bottom: 12px;
        }
        .ultron-reloj-hora {
            font-size: 1.25rem;
            font-weight: 700;
            color: #f87171;
            font-variant-numeric: tabular-nums;
            margin: 0;
        }
        .ultron-reloj-fecha {
            font-size: 0.82rem;
            color: #e4e4e7;
            margin: 2px 0 0 0;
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


def _render_barra_tiempo() -> None:
    """Muestra fecha y hora actuales de Buin, Chile, con reloj en vivo y bloqueo de acceso."""
    ahora = _ahora_buin()
    fecha_str, hora_str = _formatear_fecha_hora(ahora)

    col_reloj, col_sync, col_lock = st.columns([4, 1, 1])
    with col_reloj:
        st.markdown(
            f"""
            <div class="ultron-reloj-box">
                <p class="ultron-reloj-hora" id="ultron-live-clock">{hora_str} <span style="font-size:0.78rem;font-weight:500;color:#a1a1aa;">(CLT)</span></p>
                <p class="ultron-reloj-fecha">{fecha_str} · Buin, Chile</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_sync:
        st.write("")
        if st.button("Actualizar", key="btn_sync_hora", use_container_width=True):
            st.rerun()
    with col_lock:
        st.write("")
        if st.button("Bloquear", key="btn_lock_ultron", use_container_width=True):
            st.session_state.ultron_autenticado = False
            st.rerun()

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
                const formatted = new Intl.DateTimeFormat("es-CL", opts).format(now);
                el.innerHTML = `${formatted} <span style="font-size:0.78rem;font-weight:500;color:#a1a1aa;">(CLT)</span>`;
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


def _modulo_control_acceso() -> None:
    """Control de contraseña y configuración de voz masculina."""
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
            rate_voz = st.slider("Velocidad de voz", 0.75, 1.15, 0.96, 0.01, key="voz_rate")
            pitch_voz = st.slider("Tono grave (voz masculina)", 0.55, 1.00, 0.78, 0.01, key="voz_pitch")
            if st.button("Probar voz masculina", key="btn_test_voz", use_container_width=True):
                st.session_state.ultron_voz_trigger = {
                    "texto": "Sistema Ultrón en línea. Protocolos de análisis activos.",
                    "rate": rate_voz,
                    "pitch": pitch_voz,
                }
                st.rerun()


def _modulo_chat_ultron() -> None:
    """Caja de chat interactiva con Ultrón y lectura por voz masculina."""
    with st.expander("Caja de Chat // Comando Ultrón", expanded=True):
        rate_voz = float(st.session_state.get("voz_rate", 0.96))
        pitch_voz = float(st.session_state.get("voz_pitch", 0.78))

        for msg in reversed(st.session_state.ultron_chat[-8:]):
            etiqueta = "ULTRÓN" if msg["rol"] == "ultron" else "OPERADOR"
            st.markdown(f"**`[{msg['hora']}] {etiqueta}`:** {msg['texto']}")

        with st.form("form_chat_ultron", clear_on_submit=True):
            c_txt, c_btn = st.columns([4, 1])
            with c_txt:
                prompt_msg = st.text_input(
                    "Mensaje para Ultrón",
                    placeholder="Escribe una orden, consulta o análisis...",
                    label_visibility="collapsed",
                )
            with c_btn:
                enviar = st.form_submit_button("Enviar", use_container_width=True)

        col_v1, col_v2 = st.columns([2, 1])
        with col_v1:
            if st.button("Escuchar última respuesta (Voz masculina)", key="btn_leer_ultimo", use_container_width=True):
                respuestas = [m["texto"] for m in st.session_state.ultron_chat if m["rol"] == "ultron"]
                if respuestas:
                    st.session_state.ultron_voz_trigger = {
                        "texto": respuestas[-1],
                        "rate": rate_voz,
                        "pitch": pitch_voz,
                    }
                    st.rerun()
        with col_v2:
            if st.button("Limpiar chat", key="btn_limpiar_chat", use_container_width=True):
                st.session_state.ultron_chat = []
                st.rerun()

        if enviar and prompt_msg.strip():
            ahora_str = _ahora_buin().strftime("%H:%M:%S")
            texto_u = prompt_msg.strip()
            respuesta_u = _generar_respuesta_ultron(texto_u)
            st.session_state.ultron_chat.append({"rol": "usuario", "hora": ahora_str, "texto": texto_u})
            st.session_state.ultron_chat.append({"rol": "ultron", "hora": ahora_str, "texto": respuesta_u})
            _registrar_evento("CHAT ULTRÓN", f"Consulta procesada: {texto_u[:60]}", "NORMAL")
            st.session_state.ultron_voz_trigger = {
                "texto": respuesta_u,
                "rate": rate_voz,
                "pitch": pitch_voz,
            }
            st.rerun()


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
    """Renderiza Ultrón alineado a la izquierda con clave, chat, voz masculina y 5 módulos."""
    _init_ultron_state()
    _inyectar_estilo_ultron()

    col_izq, _ = st.columns([2, 1])
    with col_izq:
        st.markdown(
            """
            <div class="ultron-panel-header">
                <p class="ultron-panel-title">SUBSISTEMA ULTRÓN // ANÁLISIS, RIESGO Y CONTROL</p>
                <p class="ultron-panel-sub">Núcleo de comando con acceso protegido, chat táctico y síntesis de voz masculina.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if not st.session_state.ultron_autenticado:
            st.warning("Acceso restringido. Ingresa la clave de seguridad para habilitar Ultrón.")
            with st.form("form_login_ultron"):
                clave_ingresada = st.text_input("Contraseña de acceso", type="password")
                entrar = st.form_submit_button("Desbloquear Ultrón")
            st.caption(f"Clave inicial configurada: `{st.session_state.ultron_clave_activa}`")
            if entrar:
                if clave_ingresada == st.session_state.ultron_clave_activa:
                    st.session_state.ultron_autenticado = True
                    _registrar_evento("ACCESO", "Sesión de Ultrón desbloqueada.", "NORMAL")
                    st.rerun()
                else:
                    st.error("Clave incorrecta. Intenta nuevamente.")
            return

        _render_barra_tiempo()
        _modulo_chat_ultron()
        _modulo_control_acceso()
        _modulo_radar_anomalias()
        _modulo_simulador_escenarios()
        _modulo_analizador_texto()
        _modulo_bitacora_decisiones()
        _modulo_monitor_objetivos()

        if st.session_state.ultron_voz_trigger:
            voz_data = st.session_state.ultron_voz_trigger
            st.session_state.ultron_voz_trigger = None
            _disparar_voz_masculina(
                voz_data["texto"],
                rate=voz_data.get("rate", 0.96),
                pitch=voz_data.get("pitch", 0.78),
            )


if __name__ == "__main__":
    st.set_page_config(page_title="ULTRÓN — Subsistema Analítico", layout="wide")
    render_ultron_suite()