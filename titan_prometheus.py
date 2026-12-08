import re
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st
from streamlit.components.v1 import html as st_html


TZ_BUIN = ZoneInfo("America/Santiago")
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
    """Inicializa el estado de sesión sin pisar otras claves."""
    ahora = _ahora_buin()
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
    if "ultron_live_clock" not in st.session_state:
        st.session_state.ultron_live_clock = True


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


def _inyectar_estilo_ultron() -> None:
    """Restaura la estética oscura con acentos azul/cian sobrios y simetría limpia."""
    st.markdown(
        """
        <style>
        .ultron-panel-header {
            background: linear-gradient(90deg, rgba(15, 23, 42, 0.92), rgba(30, 41, 59, 0.78));
            border-left: 3px solid #38bdf8;
            border-top: 1px solid rgba(148, 163, 184, 0.16);
            border-right: 1px solid rgba(148, 163, 184, 0.16);
            border-bottom: 1px solid rgba(148, 163, 184, 0.16);
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 12px;
        }
        .ultron-panel-title {
            font-size: 1.05rem;
            font-weight: 700;
            letter-spacing: 0.05em;
            color: #e2e8f0;
            margin: 0;
        }
        .ultron-panel-sub {
            font-size: 0.84rem;
            color: #94a3b8;
            margin: 3px 0 0 0;
        }
        .ultron-reloj-box {
            background: rgba(15, 23, 42, 0.85);
            border: 1px solid rgba(56, 189, 248, 0.28);
            border-radius: 8px;
            padding: 10px 14px;
            margin-bottom: 12px;
        }
        .ultron-reloj-hora {
            font-size: 1.25rem;
            font-weight: 700;
            color: #38bdf8;
            font-variant-numeric: tabular-nums;
            margin: 0;
        }
        .ultron-reloj-fecha {
            font-size: 0.82rem;
            color: #cbd5e1;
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
            color: #f87171;
            background: rgba(248, 113, 113, 0.14);
            border: 1px solid rgba(248, 113, 113, 0.35);
        }
        .ultron-badge-moderado {
            color: #fbbf24;
            background: rgba(251, 191, 36, 0.14);
            border: 1px solid rgba(251, 191, 36, 0.35);
        }
        .ultron-badge-bajo {
            color: #38bdf8;
            background: rgba(56, 189, 248, 0.14);
            border: 1px solid rgba(56, 189, 248, 0.35);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_barra_tiempo() -> None:
    """Muestra fecha y hora actuales de Buin, Chile, con reloj vivo en navegador y sincronización Python."""
    ahora = _ahora_buin()
    fecha_str, hora_str = _formatear_fecha_hora(ahora)

    col_reloj, col_sync = st.columns([4, 1])
    with col_reloj:
        st.markdown(
            f"""
            <div class="ultron-reloj-box">
                <p class="ultron-reloj-hora" id="ultron-live-clock">{hora_str} <span style="font-size:0.78rem;font-weight:500;color:#94a3b8;">(CLT)</span></p>
                <p class="ultron-reloj-fecha">{fecha_str} · Buin, Chile</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_sync:
        st.write("")
        if st.button("Actualizar", key="btn_sync_hora", use_container_width=True):
            st.rerun()

    if st.session_state.ultron_live_clock:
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
                    el.innerHTML = `${formatted} <span style="font-size:0.78rem;font-weight:500;color:#94a3b8;">(CLT)</span>`;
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
    """Renderiza los 5 módulos alineados a la izquierda con fecha y hora en vivo."""
    _init_ultron_state()
    _inyectar_estilo_ultron()

    col_izq, _ = st.columns([2, 1])
    with col_izq:
        st.markdown(
            """
            <div class="ultron-panel-header">
                <p class="ultron-panel-title">SUBSISTEMA ULTRÓN // ANÁLISIS, RIESGO Y CONTROL</p>
                <p class="ultron-panel-sub">Módulos operativos alineados a la izquierda con telemetría de tiempo sincronizada.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )
        _render_barra_tiempo()
        _modulo_radar_anomalias()
        _modulo_simulador_escenarios()
        _modulo_analizador_texto()
        _modulo_bitacora_decisiones()
        _modulo_monitor_objetivos()


if __name__ == "__main__":
    st.set_page_config(page_title="ULTRÓN — Subsistema Analítico", layout="wide")
    render_ultron_suite()
