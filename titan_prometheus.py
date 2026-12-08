import re
from datetime import datetime
import streamlit as st


def _init_ultron_state() -> None:
    """Inicializa el estado de sesión de los módulos Ultrón sin pisar otras claves."""
    if "ultron_logs" not in st.session_state:
        st.session_state.ultron_logs = [
            {
                "hora": datetime.now().strftime("%H:%M:%S"),
                "modulo": "NÚCLEO ULTRÓN",
                "evento": "Subsistema analítico inicializado en modo de vigilancia.",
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
    """Agrega una entrada cronológica a la bitácora de Ultrón."""
    st.session_state.ultron_logs.insert(
        0,
        {
            "hora": datetime.now().strftime("%H:%M:%S"),
            "modulo": modulo,
            "evento": evento,
            "nivel": nivel,
        },
    )


def _inyectar_estilo_ultron() -> None:
    """Aplica acentos sobrios carmesí/ámbar y simetría de tarjetas sin alterar el layout general."""
    st.markdown(
        """
        <style>
        .ultron-header {
            background: linear-gradient(90deg, rgba(127, 29, 29, 0.35), rgba(30, 41, 59, 0.65));
            border-left: 4px solid #ef4444;
            padding: 12px 16px;
            border-radius: 8px;
            margin-bottom: 14px;
        }
        .ultron-title {
            font-size: 1.15rem;
            font-weight: 700;
            letter-spacing: 0.06em;
            color: #fca5a5;
            margin: 0;
        }
        .ultron-subtitle {
            font-size: 0.85rem;
            color: #cbd5e1;
            margin: 2px 0 0 0;
        }
        .ultron-badge-critico {
            color: #fca5a5;
            background-color: rgba(239, 68, 68, 0.18);
            border: 1px solid rgba(239, 68, 68, 0.45);
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .ultron-badge-moderado {
            color: #fcd34d;
            background-color: rgba(245, 158, 11, 0.18);
            border: 1px solid rgba(245, 158, 11, 0.45);
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        .ultron-badge-bajo {
            color: #93c5fd;
            background-color: rgba(59, 130, 246, 0.18);
            border: 1px solid rgba(59, 130, 246, 0.45);
            padding: 2px 8px;
            border-radius: 6px;
            font-size: 0.78rem;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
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
            umbral_pct = st.slider("Umbral de alerta (%)", min_value=1.0, max_value=25.0, value=5.0, step=0.5, key="radar_umbral")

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
            ajuste_pct = st.slider("Ajuste proyectado (%)", min_value=-50.0, max_value=100.0, value=15.0, step=1.0, key="sim_ajuste")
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
            placeholder="Pega aquí un informe, nota o texto para extraer métricas, frases clave y tono...",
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
            nota_decision = st.text_input("Decisión o evento del sistema", placeholder="Ej. Se aprueba estrategia de precio en $24 USD", key="log_nota")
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
            nuevo_obj = st.text_input("Nuevo objetivo", placeholder="Ej. Subir capturas de pantalla a Codester", key="obj_titulo")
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
                    f"**{obj['titulo']}** <span class='{badge_class}'>{obj['prioridad']}</span>",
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
    """Renderiza los 5 módulos Ultrón en una grilla simétrica."""
    _init_ultron_state()
    _inyectar_estilo_ultron()

    st.markdown(
        """
        <div class="ultron-header">
            <p class="ultron-title">SUBSISTEMA ULTRÓN // ANÁLISIS, RIESGO Y CONTROL</p>
            <p class="ultron-subtitle">Módulos operativos independientes para vigilancia, simulación, texto, bitácora y prioridades.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    fila_superior_izq, fila_superior_der = st.columns(2)
    with fila_superior_izq:
        _modulo_radar_anomalias()
        _modulo_analizador_texto()
    with fila_superior_der:
        _modulo_simulador_escenarios()
        _modulo_bitacora_decisiones()

    _modulo_monitor_objetivos()


if __name__ == "__main__":
    st.set_page_config(page_title="ULTRÓN — Subsistema Analítico", layout="wide")
    render_ultron_suite()
