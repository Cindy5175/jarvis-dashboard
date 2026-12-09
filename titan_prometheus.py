import json, os, re
from datetime import datetime
from urllib import error, request
from zoneinfo import ZoneInfo
import streamlit as st
from streamlit.components.v1 import html as st_html

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_ACCESO_ULTRON = "lajefa"
DIAS_ES = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES_ES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]

def _ahora_buin() -> datetime:
    return datetime.now(TZ_BUIN)

def _formatear_fecha_hora(dt: datetime) -> tuple[str, str]:
    return f"{DIAS_ES[dt.weekday()]}, {dt.day} de {MESES_ES[dt.month - 1]} de {dt.year}", dt.strftime("%H:%M:%S")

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
    st.session_state.setdefault("ultron_chat", [{"rol": "ultron", "hora": ahora.strftime("%H:%M:%S"), "texto": "Enlace activo. ¿Qué quieres analizar, consultar o resolver hoy?"}])
    st.session_state.setdefault("ultron_voz_trigger", None)
    st.session_state.setdefault("ultron_logs", [{"hora": ahora.strftime("%H:%M:%S"), "modulo": "NÚCLEO ULTRON.IA", "evento": "Subsistema analítico inicializado y sincronizado.", "nivel": "NORMAL"}])
    st.session_state.setdefault("ultron_objectives", [{"titulo": "Auditar integridad del paquete de lanzamiento", "prioridad": "CRÍTICO", "progreso": 85}, {"titulo": "Calibrar umbrales de alerta y simulación", "prioridad": "MODERADO", "progreso": 50}])

def _registrar_evento(modulo: str, evento: str, nivel: str = "NORMAL") -> None:
    st.session_state.ultron_logs.insert(0, {"hora": _ahora_buin().strftime("%H:%M:%S"), "modulo": modulo, "evento": evento, "nivel": nivel})

def _llamar_openai(historial: list[dict], mensaje_usuario: str, contexto_sistema: str) -> str | None:
    api_key = _obtener_api_key("OPENAI_API_KEY")
    if not api_key:
        return None
    messages = [{"role": "system", "content": contexto_sistema}]
    for item in historial[-8:]:
        txt = (item.get("texto") or "").strip()
        if txt:
            messages.append({"role": "assistant" if item.get("rol") == "ultron" else "user", "content": txt})
    messages.append({"role": "user", "content": mensaje_usuario})
    req = request.Request("https://api.openai.com/v1/chat/completions", data=json.dumps({"model": "gpt-4o-mini", "messages": messages, "temperature": 0.65, "max_tokens": 450}).encode("utf-8"), headers={"Content-Type": "application/json", "Authorization": f"Bearer {api_key}"}, method="POST")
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
            contents.append({"role": "model" if item.get("rol") == "ultron" else "user", "parts": [{"text": txt}]})
    contents.append({"role": "user", "parts": [{"text": mensaje_usuario}]})
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
    payload = {"systemInstruction": {"parts": [{"text": contexto_sistema}]}, "contents": contents, "generationConfig": {"temperature": 0.65, "maxOutputTokens": 450}}
    req = request.Request(url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}, method="POST")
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
    if limpio.endswith("?") or any(bajo.startswith(w) for w in ("que ", "qué ", "como ", "cómo ", "por que ", "por qué ", "cuando ", "cuándo ", "donde ", "dónde ", "cual ", "cuál ", "cuanto ", "cuánto ")):
        return f"Buena pregunta sobre '{limpio}'. Si conectas OPENAI_API_KEY o GEMINI_API_KEY en Secrets responderé preguntas abiertas con detalle."
    return f"Entendido: '{limpio}'. Lo anoto en la sesión. ¿Qué quieres revisar o calcular?"

def _generar_respuesta_ultron(mensaje_usuario: str) -> str:
    fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())
    ctx = f"Eres ULTRON.IA, asistente analítico y directo en Streamlit. Responde siempre en español claro y natural. Contexto: {fecha_str}, {hora_str} en Buin, Chile."
    hist = st.session_state.get("ultron_chat", [])
    return _llamar_openai(hist, mensaje_usuario, ctx) or _llamar_gemini(hist, mensaje_usuario, ctx) or _respuesta_local_fluida(mensaje_usuario)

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
    st.markdown("<style>"
        ".ultron-sidebar-card{background:linear-gradient(145deg,#27272a 0%,#18181b 55%,#3f1316 100%);border:1px solid #52525b;box-shadow:inset 0 1px 0 rgba(244,244,245,.16),0 4px 12px rgba(0,0,0,.35);border-radius:10px;padding:14px;margin-bottom:12px;}"
        ".ultron-core-badge{text-align:center;font-weight:800;font-size:.92rem;letter-spacing:.08em;color:#e4e4e7;margin-top:4px;}"
        ".ultron-hud-banner{background:linear-gradient(110deg,#27272a 0%,#3b1418 52%,#18181b 100%);border:1px solid #71717a;border-left:4px solid #dc2626;box-shadow:inset 0 1px 0 rgba(255,255,255,.14),0 6px 16px rgba(0,0,0,.35);border-radius:10px;padding:14px 18px;margin-bottom:12px;}"
        ".ultron-hud-kicker{font-size:.74rem;letter-spacing:.08em;color:#fca5a5;font-weight:700;margin:0 0 4px 0;}"
        ".ultron-hud-title{font-size:1.35rem;font-weight:800;letter-spacing:.08em;color:#f4f4f5;margin:0;}"
        ".ultron-hud-sub{font-size:.83rem;color:#d4d4d8;margin:4px 0 0 0;}"
        ".ultron-kpi-box{background:linear-gradient(160deg,#323238 0%,#1f1f23 100%);border:1px solid #52525b;box-shadow:inset 0 1px 0 rgba(255,255,255,.12);border-radius:8px;padding:10px 12px;margin-bottom:12px;}"
        ".ultron-kpi-label{font-size:.72rem;text-transform:uppercase;letter-spacing:.05em;color:#a1a1aa;margin:0;}"
        ".ultron-kpi-val{font-size:1.02rem;font-weight:700;color:#f4f4f5;font-variant-numeric:tabular-nums;margin:3px 0 0 0;}"
        ".ultron-chat-box{background:linear-gradient(180deg,#232328 0%,#18181b 100%);border:1px solid #52525b;box-shadow:inset 0 1px 0 rgba(255,255,255,.09);border-radius:10px;padding:14px 16px;margin-bottom:12px;}"
        "div[data-testid='stExpander']>details{background:linear-gradient(135deg,#2d2d33 0%,#1e1e22 65%,#2e1518 100%);border:1px solid #52525b;box-shadow:inset 0 1px 0 rgba(255,255,255,.10);border-radius:8px;margin-bottom:8px;}"
        "div[data-testid='stExpander']>details>summary{color:#e4e4e7;font-weight:600;}"
        ".ultron-badge{display:inline-block;padding:2px 8px;border-radius:6px;font-size:.75rem;font-weight:600;margin-left:6px;}"
        ".ultron-badge-critico{color:#fca5a5;background:rgba(220,38,38,.24);border:1px solid rgba(248,113,113,.45);}"
        ".ultron-badge-moderado{color:#fcd34d;background:rgba(217,119,6,.22);border:1px solid rgba(251,191,36,.40);}"
        ".ultron-badge-bajo{color:#e4e4e7;background:rgba(161,161,170,.22);border:1px solid rgba(212,212,216,.35);}"
        "</style>", unsafe_allow_html=True)

def _inyectar_reloj_vivo() -> None:
    st_html("<script>(function(){function t(){const e=window.parent.document.getElementById('ultron-live-clock');if(!e)return;e.textContent=new Intl.DateTimeFormat('es-CL',{timeZone:'America/Santiago',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}).format(new Date())+' CLT';}t();if(window.__ultronClockInterval)clearInterval(window.__ultronClockInterval);window.__ultronClockInterval=setInterval(t,1000);})();</script>", height=0)

def _modulo_control_acceso() -> None:
    with st.expander("Clave de Acceso y Voz de Hombre", expanded=False):
        nueva_clave = st.text_input("Clave actual del núcleo", value=st.session_state.ultron_clave_activa, type="password", key="input_nueva_clave")
        if st.button("Guardar clave", key="btn_guardar_clave", use_container_width=True) and nueva_clave.strip():
            st.session_state.ultron_clave_activa = nueva_clave.strip()
            _registrar_evento("SEGURIDAD", "Clave de acceso actualizada.", "MODERADO")
            st.success("Clave actualizada.")
        st.slider("Velocidad de voz", 0.75, 1.15, 0.96, 0.01, key="voz_rate")
        st.slider("Tono grave (voz masculina)", 0.55, 1.00, 0.78, 0.01, key="voz_pitch")

def _modulo_radar_anomalias() -> None:
    with st.expander("1. Radar de Anomalías y Alertas Inteligentes", expanded=False):
        base = st.number_input("Valor de referencia", value=100.0, step=1.0, key="radar_base")
        actual = st.number_input("Valor observado", value=106.5, step=0.5, key="radar_actual")
        umbral = st.slider("Umbral de alerta (%)", 1.0, 25.0, 5.0, 0.5, key="radar_umbral")
        var_pct = ((actual - base) / base * 100.0) if base != 0 else 0.0
        anom = abs(var_pct) >= umbral
        m1, m2 = st.columns(2)
        m1.metric("Variación", f"{var_pct:+.2f}%")
        m2.metric("Estado", "ANOMALÍA" if anom else "ESTABLE")
        if anom:
            st.warning(f"Desviación detectada ({var_pct:+.2f}%), supera ±{umbral:.1f}%.")
            if st.button("Registrar alerta en bitácora", key="btn_radar_log", use_container_width=True):
                _registrar_evento("RADAR DE ANOMALÍAS", f"Desviación {var_pct:+.2f}% ({base} -> {actual}).", "CRÍTICO")
                st.success("Alerta registrada.")
        else:
            st.info("Parámetros dentro del margen esperado.")

def _modulo_simulador_escenarios() -> None:
    with st.expander("2. Simulador de Escenarios (What-If)", expanded=False):
        monto = st.number_input("Monto / Escala base", value=1000.0, step=50.0, key="sim_base")
        ajuste = st.slider("Ajuste proyectado (%)", -50.0, 100.0, 15.0, 1.0, key="sim_ajuste")
        ciclos = st.number_input("Ciclos / Periodos", 1, 36, 3, 1, key="sim_ciclos")
        proy = monto * ((1.0 + ajuste / 100.0) ** ciclos)
        m1, m2 = st.columns(2)
        m1.metric("Proyección", f"{proy:,.2f}")
        m2.metric("Impacto", f"{proy - monto:+,.2f}")
        if st.button("Guardar escenario en bitácora", key="btn_sim_log", use_container_width=True):
            _registrar_evento("SIMULADOR WHAT-IF", f"Base {monto:,.2f} con {ajuste:+.1f}% en {ciclos} ciclos -> {proy:,.2f}.", "MODERADO")
            st.success("Escenario guardado.")

def _modulo_analizador_texto() -> None:
    with st.expander("3. Analizador de Texto y Patrones", expanded=False):
        txt = st.text_area("Texto a inspeccionar", height=95, placeholder="Pega aquí un informe, nota o texto...", key="txt_input")
        if txt.strip():
            palabras = re.findall(r"\b\w+\b", txt.lower())
            oraciones = [s.strip() for s in re.split(r"[.!?]+", txt) if s.strip()]
            stops = {"de", "la", "el", "en", "y", "a", "los", "las", "del", "que", "un", "una", "por", "con", "para", "se", "es", "al", "lo", "como", "más", "pero", "su"}
            freq = {}
            for p in palabras:
                if len(p) > 2 and p not in stops:
                    freq[p] = freq.get(p, 0) + 1
            top = sorted(freq.items(), key=lambda x: x[1], reverse=True)[:4]
            c1, c2 = st.columns(2)
            c1.metric("Palabras", len(palabras))
            c2.metric("Oraciones", len(oraciones))
            st.caption(oraciones[0] if oraciones else txt.strip()[:140])
            if top:
                st.markdown("**Patrones:** " + ", ".join(f"`{k}` ({v})" for k, v in top))
        else:
            st.caption("Ingresa un texto para calcular métricas y patrones clave.")

def _modulo_bitacora_decisiones() -> None:
    with st.expander("4. Registro de Decisiones y Bitácora del Sistema", expanded=False):
        nivel = st.selectbox("Nivel", ["NORMAL", "MODERADO", "CRÍTICO"], key="log_nivel")
        nota = st.text_input("Decisión o evento del sistema", placeholder="Ej. Precio regular fijado en $24 USD", key="log_nota")
        b1, b2 = st.columns(2)
        if b1.button("Anotar", key="btn_log_add", use_container_width=True) and nota.strip():
            _registrar_evento("DECISIÓN MANUAL", nota.strip(), nivel)
            st.rerun()
        if b2.button("Purgar", key="btn_log_clear", use_container_width=True):
            st.session_state.ultron_logs = []
            st.rerun()
        for item in st.session_state.ultron_logs[:6]:
            st.markdown(f"- **`[{item['hora']}]`** **{item['modulo']}** (`{item['nivel']}`) — {item['evento']}")
        if not st.session_state.ultron_logs:
            st.caption("Bitácora vacía.")

def _modulo_monitor_objetivos() -> None:
    with st.expander("5. Monitor de Tareas y Objetivos Críticos", expanded=False):
        tit = st.text_input("Nuevo objetivo", placeholder="Ej. Subir capturas a Codester", key="obj_titulo")
        prio = st.selectbox("Prioridad", ["CRÍTICO", "MODERADO", "BAJO"], key="obj_prio")
        prog = st.slider("Avance (%)", 0, 100, 25, 5, key="obj_prog")
        if st.button("Añadir", key="btn_obj_add", use_container_width=True) and tit.strip():
            st.session_state.ultron_objectives.append({"titulo": tit.strip(), "prioridad": prio, "progreso": prog})
            st.rerun()
        for idx, obj in enumerate(st.session_state.ultron_objectives):
            badge = {"CRÍTICO": "ultron-badge-critico", "MODERADO": "ultron-badge-moderado", "BAJO": "ultron-badge-bajo"}.get(obj["prioridad"], "ultron-badge-bajo")
            st.markdown(f"**{obj['titulo']}** <span class='ultron-badge {badge}'>{obj['prioridad']}</span>", unsafe_allow_html=True)
            c_s, c_q = st.columns([4, 1])
            nuevo_val = c_s.slider(f"Progreso #{idx + 1}", 0, 100, int(obj["progreso"]), 5, key=f"slider_obj_{idx}", label_visibility="collapsed")
            st.session_state.ultron_objectives[idx]["progreso"] = nuevo_val
            c_s.progress(nuevo_val / 100.0)
            if c_q.button("Quitar", key=f"del_obj_{idx}", use_container_width=True):
                st.session_state.ultron_objectives.pop(idx)
                st.rerun()

def _render_columna_izquierda() -> None:
    st.markdown('<div class="ultron-sidebar-card"><div class="ultron-core-badge">NÚCLEO BUIN // ULTRON.IA</div></div>', unsafe_allow_html=True)
    st.markdown("**Arsenal de Control**")
    if st.button("Purgar Chat", key="side_purgar_chat", use_container_width=True):
        st.session_state.ultron_chat = []
        st.rerun()
    if st.button("Bloquear Sistema", key="side_bloquear", use_container_width=True):
        st.session_state.ultron_autenticado = False
        st.rerun()
    if st.button("Reinicio Total", key="side_reinicio", use_container_width=True):
        for k in ("ultron_chat", "ultron_logs", "ultron_objectives", "ultron_voz_trigger"):
            st.session_state.pop(k, None)
        _init_ultron_state()
        st.rerun()
    if st.button("Sincronizar Hora", key="side_sync_hora", use_container_width=True):
        st.rerun()
    st.markdown("**Módulos Operativos**")
    _modulo_control_acceso()
    _modulo_radar_anomalias()
    _modulo_simulador_escenarios()
    _modulo_analizador_texto()
    _modulo_bitacora_decisiones()
    _modulo_monitor_objetivos()
    tiene_ia = bool(_obtener_api_key("OPENAI_API_KEY") or _obtener_api_key("GEMINI_API_KEY"))
    st.markdown("- **Voz masculina:** Activa")
    st.markdown(f"- **Motor chat:** {'LLM Conectado' if tiene_ia else 'Modo Local'}")

def _render_hud_superior() -> None:
    fecha_str, hora_str = _formatear_fecha_hora(_ahora_buin())
    tiene_ia = bool(_obtener_api_key("OPENAI_API_KEY") or _obtener_api_key("GEMINI_API_KEY"))
    criticas = sum(1 for x in st.session_state.ultron_logs if x.get("nivel") == "CRÍTICO")
    st.markdown(f'<div class="ultron-hud-banner"><p class="ultron-hud-kicker">ULTRON-HUD // NODO BUIN (-33.73°S, -70.74°W)</p><p class="ultron-hud-title">ULTRON.IA</p><p class="ultron-hud-sub">{fecha_str} · Satelital // Buin, Chile</p></div>', unsafe_allow_html=True)
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="ultron-kpi-box"><p class="ultron-kpi-label">Hora Buin</p><p class="ultron-kpi-val" id="ultron-live-clock">{hora_str} CLT</p></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="ultron-kpi-box"><p class="ultron-kpi-label">Núcleo Chat</p><p class="ultron-kpi-val">{"LLM Conectado" if tiene_ia else "LOCAL"}</p></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="ultron-kpi-box"><p class="ultron-kpi-label">Alertas Críticas</p><p class="ultron-kpi-val">{criticas}</p></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="ultron-kpi-box"><p class="ultron-kpi-label">Objetivos Activos</p><p class="ultron-kpi-val">{len(st.session_state.ultron_objectives)}</p></div>', unsafe_allow_html=True)

def _render_consola_chat() -> None:
    rate_voz = float(st.session_state.get("voz_rate", 0.96))
    pitch_voz = float(st.session_state.get("voz_pitch", 0.78))
    b1, b2, b3 = st.columns([2, 2, 1])
    if b1.button("Escuchar última respuesta", key="btn_leer_ultimo", use_container_width=True):
        resp = [m["texto"] for m in st.session_state.ultron_chat if m["rol"] == "ultron"]
        if resp:
            st.session_state.ultron_voz_trigger = {"texto": resp[-1], "rate": rate_voz, "pitch": pitch_voz}
            st.rerun()
    if b2.button("Probar voz masculina", key="btn_test_voz_hud", use_container_width=True):
        st.session_state.ultron_voz_trigger = {"texto": "Sistema ULTRON.IA en línea. Protocolos de análisis activos.", "rate": rate_voz, "pitch": pitch_voz}
        st.rerun()
    if b3.button("Limpiar", key="btn_limpiar_chat_hud", use_container_width=True):
        st.session_state.ultron_chat = []
        st.rerun()
    st.markdown('<div class="ultron-chat-box">', unsafe_allow_html=True)
    for msg in st.session_state.ultron_chat[-8:]:
        st.markdown(f"**`[{msg['hora']}] {'ULTRON.IA' if msg['rol'] == 'ultron' else 'OPERADOR'}`:** {msg['texto']}")
    if not st.session_state.ultron_chat:
        st.caption("Sin mensajes en la consola activa.")
    st.markdown("</div>", unsafe_allow_html=True)
    with st.form("form_chat_ultron", clear_on_submit=True):
        c_txt, c_btn = st.columns([5, 1])
        prompt_msg = c_txt.text_input("Escribe tu orden o conversa con ULTRON.IA", placeholder="Escribe tu orden, pregunta o análisis...", label_visibility="collapsed")
        if c_btn.form_submit_button("Enviar", use_container_width=True) and prompt_msg.strip():
            ahora_str = _ahora_buin().strftime("%H:%M:%S")
            texto_u = prompt_msg.strip()
            respuesta_u = _generar_respuesta_ultron(texto_u)
            st.session_state.ultron_chat.extend([{"rol": "usuario", "hora": ahora_str, "texto": texto_u}, {"rol": "ultron", "hora": ahora_str, "texto": respuesta_u}])
            _registrar_evento("CHAT ULTRON.IA", f"Consulta procesada: {texto_u[:60]}", "NORMAL")
            st.session_state.ultron_voz_trigger = {"texto": respuesta_u, "rate": rate_voz, "pitch": pitch_voz}
            st.rerun()

def render_ultron_suite() -> None:
    _init_ultron_state()
    _inyectar_estilo_ultron()
    if not st.session_state.ultron_autenticado:
        _, col_login, _ = st.columns([1, 2, 1])
        with col_login:
            st.markdown('<div class="ultron-hud-banner"><p class="ultron-hud-kicker">ULTRON-HUD // ACCESO PROTEGIDO</p><p class="ultron-hud-title">ULTRON.IA</p><p class="ultron-hud-sub">Ingresa la clave de seguridad para activar el núcleo.</p></div>', unsafe_allow_html=True)
            with st.form("form_login_ultron"):
                clave = st.text_input("Contraseña de acceso", type="password")
                if st.form_submit_button("Desbloquear ULTRON.IA", use_container_width=True):
                    if clave == st.session_state.ultron_clave_activa:
                        st.session_state.ultron_autenticado = True
                        _registrar_evento("ACCESO", "Sesión de ULTRON.IA desbloqueada.", "NORMAL")
                        st.rerun()
                    else:
                        st.error("Clave incorrecta. Intenta nuevamente.")
        return
    col_lateral, col_principal = st.columns([1.15, 3.05], gap="large")
    with col_lateral:
        _render_columna_izquierda()
    with col_principal:
        _render_hud_superior()
        _render_consola_chat()
        _inyectar_reloj_vivo()
    if st.session_state.ultron_voz_trigger:
        voz = st.session_state.ultron_voz_trigger
        st.session_state.ultron_voz_trigger = None
        _disparar_voz_masculina(voz["texto"], voz.get("rate", 0.96), voz.get("pitch", 0.78))

if __name__ == "__main__":
    st.set_page_config(page_title="ULTRON.IA", layout="wide")
    render_ultron_suite()
# ==============================================================================
# BLOQUE COMPLETO // SIDEBAR: CABECERA NÚCLEO BUIN + TRON (2x2) + MÓDULOS 1-5
# ==============================================================================
def _tron_esta_desbloqueado() -> bool:
    for clave in (
        "autorizado",
        "autenticado",
        "acceso_concedido",
        "logged_in",
        "desbloqueado",
        "ultron_desbloqueado",
    ):
        if clave in st.session_state:
            return bool(st.session_state.get(clave))
    return True


if _tron_esta_desbloqueado():
    st.markdown(
        """
        <style>
            section[data-testid="stSidebar"] {
                min-width: 315px !important;
                max-width: 365px !important;
            }
            button[data-testid="stSidebarCollapsedControl"],
            div[data-testid="stSidebarCollapsedControl"] button {
                border: 1px solid rgba(220, 65, 55, 0.55) !important;
                background: rgba(20, 20, 24, 0.92) !important;
                color: #f8fafc !important;
                border-radius: 8px !important;
            }
            /* Oculta únicamente la columna duplicada que contiene Arsenal de Control */
            div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:has(.arsenal-duplicado),
            div[data-testid="stMainBlockContainer"] div[data-testid="stHorizontalBlock"] > div[data-testid="stColumn"]:first-child:has(button:nth-of-type(4)) {
                display: none !important;
            }
            .nucleo-side-header {
                border: 1px solid rgba(220, 65, 55, 0.42);
                background: rgba(255, 255, 255, 0.03);
                border-radius: 10px;
                padding: 12px 10px;
                margin-bottom: 12px;
                text-align: center;
                font-family: "Source Sans Pro", sans-serif;
            }
            .nucleo-side-title {
                font-size: 0.92rem;
                font-weight: 700;
                letter-spacing: 0.6px;
                color: #f8fafc !important;
                line-height: 1.25;
            }
            .nucleo-side-sub {
                font-size: 0.72rem;
                color: #fca5a5 !important;
                margin-top: 3px;
                letter-spacing: 0.4px;
            }
            .tron-mod-wrap {
                margin-top: 6px;
                margin-bottom: 14px;
                padding-bottom: 10px;
                border-bottom: 1px solid rgba(255, 255, 255, 0.08);
                font-family: "Source Sans Pro", sans-serif;
            }
            .tron-mod-label {
                font-size: 0.95rem;
                font-weight: 700;
                color: #f1f5f9 !important;
                margin-bottom: 10px;
                letter-spacing: 0.2px;
            }
            .tron-mod-grid {
                display: grid;
                grid-template-columns: repeat(2, minmax(0, 1fr));
                gap: 8px;
            }
            a.tron-mod-btn,
            a.tron-mod-btn:link,
            a.tron-mod-btn:visited,
            a.tron-mod-btn:active {
                display: flex;
                flex-direction: column;
                justify-content: center;
                align-items: center;
                min-height: 54px;
                padding: 8px 6px;
                border-radius: 8px;
                border: 1px solid rgba(220, 65, 55, 0.32);
                background: rgba(255, 255, 255, 0.03);
                color: #f1f5f9 !important;
                text-align: center;
                text-decoration: none !important;
                transition: border-color 0.2s ease, background-color 0.2s ease;
            }
            a.tron-mod-btn:hover {
                border-color: rgba(220, 65, 55, 0.78);
                background: rgba(220, 65, 55, 0.12);
                color: #ffffff !important;
                text-decoration: none !important;
            }
            .tron-mod-title {
                display: block;
                font-size: 0.78rem;
                font-weight: 600;
                color: #f8fafc !important;
                line-height: 1.2;
                text-decoration: none !important;
            }
            .tron-mod-sub {
                display: block;
                font-size: 0.66rem;
                color: #cbd5e1 !important;
                opacity: 0.85;
                margin-top: 2px;
                line-height: 1.15;
                text-decoration: none !important;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )

    with st.sidebar:
        # 1. Cabecera arriba de Tron
        st.markdown(
            """
            <div class="nucleo-side-header">
                <div class="nucleo-side-title">NÚCLEO BUIN // ULTRON.IA</div>
                <div class="nucleo-side-sub">NODO -33.73°S, -70.74°W · CHILE</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 2. Panel Tron // Favoritas Clave (2x2)
        st.markdown(
            """
            <div id="tron-favoritas-anchor" class="tron-mod-wrap">
                <div class="tron-mod-label">👑 Tron // Favoritas Clave</div>
                <div class="tron-mod-grid">
                    <a class="tron-mod-btn" href="https://www.wolframalpha.com/" target="_blank">
                        <span class="tron-mod-title">🧮 WolframAlpha</span>
                        <span class="tron-mod-sub">Cálculo y ciencia</span>
                    </a>
                    <a class="tron-mod-btn" href="https://explainshell.com/" target="_blank">
                        <span class="tron-mod-title">💻 ExplainShell</span>
                        <span class="tron-mod-sub">Comandos terminal</span>
                    </a>
                    <a class="tron-mod-btn" href="https://archive.ph/" target="_blank">
                        <span class="tron-mod-title">🗄️ archive.ph</span>
                        <span class="tron-mod-sub">Respaldo web</span>
                    </a>
                    <a class="tron-mod-btn" href="https://www.virustotal.com/" target="_blank">
                        <span class="tron-mod-title">🛡️ VirusTotal</span>
                        <span class="tron-mod-sub">Análisis enlaces</span>
                    </a>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        # 3. Debajo de Tron: Arsenal de Control + Módulos Operativos (1 al 5)
        st.markdown("### Arsenal de Control")
        if st.button("Purgar Chat", key="sb_purgar_chat", use_container_width=True):
            st.session_state["solicitar_purga_chat"] = True
        if st.button("Bloquear Sistema", key="sb_bloquear_sis", use_container_width=True):
            for clave in (
                "autorizado",
                "autenticado",
                "acceso_concedido",
                "logged_in",
                "desbloqueado",
                "ultron_desbloqueado",
            ):
                if clave in st.session_state:
                    st.session_state[clave] = False
            st.rerun()
        if st.button("Reinicio Total", key="sb_reinicio_tot", use_container_width=True):
            st.rerun()
        if st.button("Sincronizar Hora", key="sb_sync_hora", use_container_width=True):
            st.session_state["sync_hora_buin"] = True

        st.markdown("### Módulos Operativos")
        with st.expander("Clave de Acceso y Voz de Hombre", expanded=False):
            st.caption("Control de clave y síntesis de voz del núcleo.")
        with st.expander("1. Radar de Anomalías y Alertas Inteligentes", expanded=False):
            val_ref = st.number_input("Valor de referencia", value=100.0, step=1.0, key="sb_val_ref")
            st.caption(f"Umbral activo: {val_ref}")
        with st.expander("2. Simulador de Escenarios (What-If)", expanded=False):
            st.caption("Simulación de variables y contingencias.")
        with st.expander("3. Analizador de Texto y Patrones", expanded=False):
            st.caption("Extracción y revisión de patrones textuales.")
        with st.expander("4. Registro de Decisiones y Bitácora del Sistema", expanded=False):
            st.caption("Historial de acciones y eventos del nodo.")
        with st.expander("5. Monitor de Tareas y Objetivos Críticos", expanded=False):
            st.caption("Seguimiento de objetivos activos en Buin.")
