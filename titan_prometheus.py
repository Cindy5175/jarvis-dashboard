import base64
import hmac
import json
import os
import re
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.parse import quote
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA // NODO BUIN",
    layout="wide",
)

TZ_BUIN = timezone(timedelta(hours=-3))

PALETAS = {
    "Rojo Metálico": {
        "borde": "#b91c1c",
        "fondo": "#1c0608",
        "acento": "#ef4444",
        "avatar": "🔴",
    },
    "Verde Metálico": {
        "borde": "#15803d",
        "fondo": "#061910",
        "acento": "#22c55e",
        "avatar": "🟢",
    },
    "Acero Titanio": {
        "borde": "#475569",
        "fondo": "#0f172a",
        "acento": "#94a3b8",
        "avatar": "⚪",
    },
    "Ámbar Forja": {
        "borde": "#b45309",
        "fondo": "#1c1104",
        "acento": "#f59e0b",
        "avatar": "🟡",
    },
}

PILARES_ULTRON = {
    "Núcleo Ultrón": "Análisis integral, frío y sin concesiones bajo las órdenes de la jefa.",
    "[01] Cibernética": "Vectores de intrusión, trazas de red, entropía y defensas.",
    "[02] Cálculo": "Probabilidades, valor esperado, riesgos y optimización exacta.",
    "[03] Ingeniería": "Sistemas físicos, energía, potencia, control y autonomía.",
    "[04] Biotecnología": "Diluciones, concentraciones, neurosistemas y métricas biológicas.",
}

PROTOCOLO_PRESENTACION = (
    "Protocolo activado. Soy Ultrón, operando desde el Nodo Buin. "
    "Pienso rápido, respondo directo y ejecuto lo que ordene la jefa. ¿Qué ordenamos?"
)

URL_MAPA_BUIN = (
    "https://www.openstreetmap.org/export/embed.html"
    "?bbox=-71.15%2C-34.05%2C-70.45%2C-33.30&layer=mapnik&marker=-33.7325%2C-70.7425"
)


def ahora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


def leer_secreto_o_env(nombre: str, por_defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre]:
            return str(st.secrets[nombre]).strip()
    except Exception:
        pass
    return os.getenv(nombre, por_defecto).strip()


if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False
if "acabado" not in st.session_state:
    st.session_state.acabado = "Rojo Metálico"
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {
            "role": "assistant",
            "hora": ahora_buin().strftime("%H:%M:%S"),
            "content": "U.L.T.R.O.N IA operativo en Nodo Buin. ¿Qué ordenamos, jefa?",
        }
    ]
if "notas" not in st.session_state:
    st.session_state.notas = []
if "silenciar" not in st.session_state:
    st.session_state.silenciar = False
if "voz_tick" not in st.session_state:
    st.session_state.voz_tick = 1
if "mapa_activo" not in st.session_state:
    st.session_state.mapa_activo = False
if "laptop_activo" not in st.session_state:
    st.session_state.laptop_activo = False
if "cpu_vivo_activo" not in st.session_state:
    st.session_state.cpu_vivo_activo = False
if "cpu_vivo_seg" not in st.session_state:
    st.session_state.cpu_vivo_seg = 4
if "telemetria_laptop" not in st.session_state:
    st.session_state.telemetria_laptop = {
        "cpu": "",
        "ram": "",
        "procesos": "",
        "nota": "",
        "actualizado": "",
    }


def clave_esperada() -> str:
    val = leer_secreto_o_env("APP_PASSWORD", "")
    if val:
        return val
    return leer_secreto_o_env("ULTRON_ACCESS_KEY", "BUIN2026")


def api_key_openai() -> str:
    return leer_secreto_o_env("OPENAI_API_KEY", "")


def elevenlabs_config() -> tuple[str, str]:
    api_key = leer_secreto_o_env("ELEVENLABS_API_KEY", "")
    voice_id = leer_secreto_o_env("ELEVENLABS_VOICE_ID", "pNInz6obpgDQGcFmaJgB")
    return api_key, voice_id


def sintetizar_elevenlabs_b64(texto: str) -> str:
    api_key, voice_id = elevenlabs_config()
    if not api_key or not voice_id or not texto.strip():
        return ""
    try:
        import urllib.request

        url = f"https://api.elevenlabs.io/v1/text-to-speech/{quote(voice_id)}"
        payload = json.dumps(
            {
                "text": texto[:900],
                "model_id": "eleven_multilingual_v2",
                "voice_settings": {
                    "stability": 0.55,
                    "similarity_boost": 0.78,
                    "style": 0.2,
                    "use_speaker_boost": True,
                },
            }
        ).encode("utf-8")
        req = urllib.request.Request(
            url,
            data=payload,
            method="POST",
            headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            },
        )
        with urllib.request.urlopen(req, timeout=12) as resp:
            audio_bytes = resp.read()
            if audio_bytes:
                return base64.b64encode(audio_bytes).decode("ascii")
    except Exception:
        return ""
    return ""


def leer_cerebro_local(orden_usuario: str) -> str:
    base = Path(__file__).resolve().parent
    for carpeta in [base / "ultron_brain", Path("ultron_brain")]:
        if carpeta.exists() and carpeta.is_dir():
            archivos = sorted(carpeta.glob("*.md"))
            palabras = [p.lower() for p in orden_usuario.split() if len(p) > 3]
            hallazgos = []
            for arch in archivos[:12]:
                try:
                    txt = arch.read_text(encoding="utf-8", errors="ignore")
                    if any(w in txt.lower() for w in palabras):
                        hallazgos.append(f"[{arch.name}] {txt.strip()[:220]}")
                except Exception:
                    continue
            if hallazgos:
                return " | ".join(hallazgos[:2])
    return ""


def ejecutar_modulo_operativo(pilar_actual: str, orden_texto: str) -> str:
    texto = orden_texto.strip()
    limpia = texto.lower()

    if pilar_actual == "[02] Cálculo":
        expr = limpia.replace("calcula", "").replace("calcular", "").strip()
        if re.fullmatch(r"[0-9+\-*/().%\s]+", expr) and any(c.isdigit() for c in expr):
            try:
                resultado = eval(expr, {"__builtins__": {}}, {})
                return f"Resultado exacto de {expr}: **{resultado}**."
            except Exception:
                pass
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if len(nums) >= 2:
            suma = sum(nums)
            prom = suma / len(nums)
            return f"Con {nums}: suma **{suma:g}**, promedio **{prom:g}**."

    elif pilar_actual == "[03] Ingeniería":
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if "potencia" in limpia or ("volt" in limpia and "amp" in limpia):
            if len(nums) >= 2:
                watts = nums[0] * nums[1]
                return f"Potencia estimada: **{watts:g} W** ({watts / 1000:g} kW)."
        if len(nums) >= 2 and nums[1] != 0:
            ratio = nums[0] / nums[1]
            return f"Relación entre {nums[0]:g} y {nums[1]:g}: **{ratio:.4f}**."

    elif pilar_actual == "[04] Biotecnología":
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if len(nums) >= 2 and nums[1] != 0:
            factor = nums[0] / nums[1]
            return f"En proporción {nums[0]:g} : {nums[1]:g}, factor **{factor:.4f}**."

    elif pilar_actual == "[01] Cibernética":
        if any(k in limpia for k in ("red", "puerto", "ip", "ataque", "seguridad", "traza", "escaneo")):
            entropia = len(set(texto)) / max(len(texto), 1)
            return (
                f"Vector analizado ({len(texto)} chars, diversidad {entropia:.2f}). "
                "Perímetro en Buin sin alertas."
            )

    return ""


def responder(texto_usuario: str, pilar_actual: str, historial: list[dict]) -> str:
    limpia = texto_usuario.strip().lower()
    if limpia in {"presentacion", "presentación", "protocolo", "quien eres", "quién eres"}:
        return PROTOCOLO_PRESENTACION

    modulo_res = ejecutar_modulo_operativo(pilar_actual, texto_usuario)
    cerebro_res = leer_cerebro_local(texto_usuario)
    clave = api_key_openai()

    if clave:
        try:
            from openai import OpenAI

            cliente = OpenAI(api_key=clave)
            msgs = [
                {
                    "role": "system",
                    "content": (
                        "Eres U.L.T.R.O.N IA en Nodo Buin, Chile. "
                        f"Pilar activo: {pilar_actual} ({PILARES_ULTRON.get(pilar_actual, '')}). "
                        "Responde en español, directo, claro, frío y sin rodeos."
                    ),
                }
            ]
            for m in historial[-8:]:
                msgs.append({"role": m["role"], "content": m["content"]})

            extra = [x for x in (modulo_res, f"Memoria local: {cerebro_res}" if cerebro_res else "") if x]
            if extra:
                msgs.append({"role": "system", "content": " | ".join(extra)})

            res = cliente.chat.completions.create(model="gpt-4o-mini", messages=msgs, temperature=0.7)
            salida = (res.choices[0].message.content or "").strip()
            if salida:
                if modulo_res and modulo_res not in salida:
                    return f"{modulo_res}\n\n{salida}"
                return salida
        except Exception as e:
            return f"Error al consultar OpenAI: {e}"

    partes = [
        p
        for p in (
            modulo_res,
            f"Recibido en {pilar_actual} (Nodo Buin): {texto_usuario}.",
            f"Memoria local: {cerebro_res}" if cerebro_res else "",
        )
        if p
    ]
    return "\n\n".join(partes)


def render_emblema_ultron(acento: str, borde: str, fondo: str) -> str:
    return f"""
    <style>
    @keyframes pulsoUltron {{
      0%, 100% {{ transform: scale(1); opacity: 0.92; }}
      50% {{ transform: scale(1.04); opacity: 1; }}
    }}
    .ultron-busto-wrap {{
      display: flex;
      justify-content: center;
      margin: 6px 0 10px 0;
    }}
    .ultron-busto-box {{
      width: 82px;
      height: 82px;
      border-radius: 12px;
      border: 1px solid {borde};
      background: radial-gradient(circle at 50% 25%, {fondo}, #050507);
      display: flex;
      align-items: center;
      justify-content: center;
      animation: pulsoUltron 3s ease-in-out infinite;
    }}
    </style>
    <div class="ultron-busto-wrap">
      <div class="ultron-busto-box">
        <svg width="60" height="60" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
          <path d="M32 6L46 16L44 36L32 54L20 36L18 16L32 6Z" stroke="{acento}" stroke-width="2" fill="rgba(255,255,255,0.04)"/>
          <path d="M22 24L29 27L23 30Z" fill="{acento}"/>
          <path d="M42 24L35 27L41 30Z" fill="{acento}"/>
          <line x1="25" y1="39" x2="39" y2="39" stroke="{acento}" stroke-width="2" stroke-linecap="round"/>
          <line x1="32" y1="6" x2="32" y2="21" stroke="{acento}" stroke-width="1.5"/>
        </svg>
      </div>
    </div>
    """


def script_reloj_y_voz(
    silenciar: bool,
    texto: str,
    usar_elevenlabs: bool,
    audio_b64: str,
    audio_id: str,
) -> str:
    js_sil = json.dumps(bool(silenciar))
    js_txt = json.dumps(str(texto or ""))
    js_el = json.dumps(bool(usar_elevenlabs))
    js_b64 = json.dumps(str(audio_b64 or ""))
    js_id = json.dumps(str(audio_id or ""))
    return f"""
    <script>
    (function() {{
      function tickReloj() {{
        try {{
          var ahora = new Date();
          var f = new Intl.DateTimeFormat('es-CL', {{ timeZone: 'America/Santiago', day: '2-digit', month: '2-digit', year: 'numeric' }}).format(ahora);
          var h = new Intl.DateTimeFormat('es-CL', {{ timeZone: 'America/Santiago', hour: '2-digit', minute: '2-digit', second: '2-digit', hour12: false }}).format(ahora);
          var el = window.parent.document.getElementById('reloj-ultron-buin');
          if (el) el.textContent = f + ' · ' + h;
        }} catch (e) {{}}
      }}
      tickReloj();
      if (window.parent.__ultronTimer) clearInterval(window.parent.__ultronTimer);
      window.parent.__ultronTimer = setInterval(tickReloj, 1000);

      var sil = {js_sil};
      var txt = {js_txt};
      var usarEl = {js_el};
      var b64 = {js_b64};
      var audioId = {js_id};

      if (sil || !txt || !audioId) return;

      if (window.parent.__ultronUltimoId === audioId) {{
        return;
      }}
      window.parent.__ultronUltimoId = audioId;

      if (window.parent.__ultronAudio) {{
        try {{
          window.parent.__ultronAudio.pause();
          window.parent.__ultronAudio.currentTime = 0;
        }} catch (e) {{}}
        window.parent.__ultronAudio = null;
      }}
      if ('speechSynthesis' in window) {{
        try {{ window.speechSynthesis.cancel(); }} catch (e) {{}}
      }}

      var yaHablo = false;
      function hablarNavegador() {{
        if (yaHablo || !('speechSynthesis' in window)) return;
        yaHablo = true;
        var voces = window.speechSynthesis.getVoices() || [];
        var es = voces.filter(function(v) {{ return (v.lang || '').toLowerCase().indexOf('es') === 0; }});
        var pool = es.length ? es : voces;
        var varones = ['jorge', 'diego', 'pablo', 'raul', 'raúl', 'carlos', 'mateo', 'andres', 'andrés', 'enrique', 'male', 'david', 'daniel'];
        var voz = pool.find(function(v) {{
          var n = (v.name || '').toLowerCase();
          return varones.some(function(p) {{ return n.indexOf(p) !== -1; }});
        }}) || pool[0];
        var utt = new SpeechSynthesisUtterance(txt);
        if (voz) utt.voice = voz;
        utt.lang = (voz && voz.lang) ? voz.lang : 'es-CL';
        utt.pitch = 0.55;
        utt.rate = 0.96;
        window.speechSynthesis.speak(utt);
      }}

      if (usarEl && b64) {{
        try {{
          var audio = new Audio('data:audio/mpeg;base64,' + b64);
          window.parent.__ultronAudio = audio;
          audio.play().catch(function() {{ hablarNavegador(); }});
          return;
        }} catch (e) {{}}
      }}

      if ('speechSynthesis' in window) {{
        if (window.speechSynthesis.getVoices().length > 0) {{
          setTimeout(hablarNavegador, 80);
        }} else {{
          window.speechSynthesis.onvoiceschanged = function() {{
            window.speechSynthesis.onvoiceschanged = null;
            setTimeout(hablarNavegador, 80);
          }};
        }}
      }}
    }})();
    </script>
    """


now_buin = ahora_buin()
pal = PALETAS.get(st.session_state.acabado, PALETAS["Rojo Metálico"])

if not st.session_state.acceso_ok:
    st.markdown(render_emblema_ultron(pal["acento"], pal["borde"], pal["fondo"]), unsafe_allow_html=True)
    st.title("U.L.T.R.O.N IA // ACCESO")
    st.caption(f"BUIN · {now_buin.strftime('%d/%m/%Y · %H:%M:%S')}")
    with st.form("login_ultron"):
        pass_in = st.text_input("Clave de acceso", type="password", key="in_clave_acceso")
        ok = st.form_submit_button("Entrar")
    if ok:
        if hmac.compare_digest((pass_in or "").strip(), clave_esperada()):
            st.session_state.acceso_ok = True
            st.session_state.silenciar = False
            st.session_state.voz_tick += 1
            st.rerun()
        else:
            st.error("Clave incorrecta.")
    st.stop()

with st.sidebar:
    st.markdown(render_emblema_ultron(pal["acento"], pal["borde"], pal["fondo"]), unsafe_allow_html=True)
    st.header("U.L.T.R.O.N IA")
    pilar = st.radio("Pilar activo", list(PILARES_ULTRON.keys()), key="sb_pilar_activo")
    st.caption(PILARES_ULTRON[pilar])

    elegido = st.selectbox(
        "Acabado",
        list(PALETAS.keys()),
        index=list(PALETAS.keys()).index(st.session_state.acabado),
        key="sb_acabado_select",
    )
    if elegido != st.session_state.acabado:
        st.session_state.acabado = elegido
        st.rerun()

    with st.expander("🧠 Registro y notas"):
        nota_txt = st.text_input(
            "Anotar en núcleo",
            placeholder="Ej: Revisar nodo Buin...",
            key="sb_nota_txt_input",
        )
        if st.button("Guardar nota", key="sb_guardar_nota_btn") and nota_txt.strip():
            st.session_state.notas.append(f"[{ahora_buin().strftime('%d/%m %H:%M')}] {nota_txt.strip()}")
            st.rerun()
        for idx, n in enumerate(reversed(st.session_state.notas[-5:])):
            st.caption(n)

        md_export = "\n".join(
            f"**[{m.get('hora', '--:--:--')}] {m['role'].upper()}:** {m['content']}"
            for m in st.session_state.mensajes
        )
        st.download_button(
            "⬇️ Exportar .md",
            data=md_export,
            file_name=f"ultron_buin_{now_buin.strftime('%Y%m%d_%H%M')}.md",
            mime="text/markdown",
            key="sb_exportar_md_btn",
        )

    if st.button("🎙️ Protocolo de presentación", key="sb_protocolo_btn"):
        st.session_state.mensajes.append(
            {"role": "assistant", "hora": ahora_buin().strftime("%H:%M:%S"), "content": PROTOCOLO_PRESENTACION}
        )
        st.session_state.silenciar = False
        st.session_state.voz_tick += 1
        st.rerun()

    voz_on = st.checkbox("🔊 Voz masculina grave", value=True, key="sb_voz_grave_chk")
    el_key, _ = elevenlabs_config()
    usar_el = st.checkbox(
        "🎚️ Voz ElevenLabs",
        value=bool(el_key),
        disabled=not bool(el_key),
        key="sb_elevenlabs_chk",
    )
    if not voz_on:
        st.session_state.silenciar = True

    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔁 Repetir voz", key="sb_repetir_voz_btn"):
            st.session_state.silenciar = False
            st.session_state.voz_tick += 1
            st.rerun()
    with c2:
        if st.button("🧹 Limpiar", key="sb_limpiar_chat_btn"):
            st.session_state.silenciar = True
            st.session_state.mensajes = [
                {
                    "role": "assistant",
                    "hora": ahora_buin().strftime("%H:%M:%S"),
                    "content": "Registro purgado, jefa.",
                }
            ]
            st.rerun()

    if st.button("🔒 Bloquear", key="sb_bloquear_btn"):
        st.session_state.acceso_ok = False
        st.session_state.silenciar = True
        st.rerun()

motor_txt = "OPENAI ACTIVO" if api_key_openai() else "SIN CLAVE OPENAI"
voz_txt = "ELEVENLABS" if (voz_on and usar_el and el_key) else ("VOZ NAVEGADOR" if voz_on else "SILENCIO")

st.markdown(
    f"""
    <div style="border:1px solid {pal['borde']};background:{pal['fondo']};padding:12px 16px;border-radius:8px;margin-bottom:12px;">
        <div style="font-size:1.35rem;font-weight:700;color:#ffffff;">U.L.T.R.O.N IA</div>
        <div style="font-size:0.85rem;color:#e5e7eb;margin-top:4px;">
            BUIN · <span id="reloj-ultron-buin">{now_buin.strftime('%d/%m/%Y · %H:%M:%S')}</span> · {pilar} · {st.session_state.acabado} · {voz_txt} · {motor_txt}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

ultima = ""
for m in reversed(st.session_state.mensajes):
    if m["role"] == "assistant":
        ultima = m["content"]
        break

if ultima:
    with st.chat_message("assistant", avatar=pal["avatar"]):
        st.markdown(ultima)

with st.expander("🗺️ Mapa"):
    col_m1, col_m2 = st.columns(2)
    with col_m1:
        if st.button("Cargar mapa", key="btn_cargar_mapa"):
            st.session_state.mapa_activo = True
    with col_m2:
        if st.button("Ocultar mapa", key="btn_ocultar_mapa"):
            st.session_state.mapa_activo = False
    if st.session_state.mapa_activo:
        components.iframe(URL_MAPA_BUIN, height=360, scrolling=True)
    else:
        st.caption("Mapa en espera para mantener el arranque ágil.")

with st.expander("💻 Análisis de laptop"):
    col_a, col_b, col_c = st.columns([1.2, 1.2, 1.6])
    with col_a:
        if st.button("▶️ CPU en vivo", key="btn_cpu_vivo_on"):
            st.session_state.cpu_vivo_activo = True
            st.session_state.laptop_activo = True
            st.rerun()
    with col_b:
        if st.button("⏸️ Detener vivo", key="btn_cpu_vivo_off"):
            st.session_state.cpu_vivo_activo = False
            st.rerun()
    with col_c:
        st.session_state.cpu_vivo_seg = st.slider(
            "Intervalo (seg)",
            min_value=2,
            max_value=15,
            value=st.session_state.cpu_vivo_seg,
            key="sld_cpu_vivo_seg",
        )

    psutil_disponible = False
    try:
        import psutil  # type: ignore
        psutil_disponible = True
    except Exception:
        psutil_disponible = False

    tel = st.session_state.telemetria_laptop

    if st.session_state.cpu_vivo_activo:
        st.caption(
            f"🟢 Pulso en vivo · Cada {st.session_state.cpu_vivo_seg}s · Hora Buin: {ahora_buin().strftime('%H:%M:%S')}"
        )
        if psutil_disponible:
            cpu_real = psutil.cpu_percent(interval=0.1)
            ram_real = psutil.virtual_memory().percent
            m1, m2 = st.columns(2)
            m1.metric("CPU real (nodo)", f"{cpu_real:.0f}%")
            m2.metric("RAM real (nodo)", f"{ram_real:.0f}%")
        else:
            st.info(
                "En la nube no se puede leer directamente la CPU de tu laptop ASUS en tiempo real. "
                "El pulso de hora y ciclo corre en vivo; si quieres lectura automática real, ejecuta el script en local con `psutil`."
            )

    if st.button("Abrir / cerrar registro manual", key="btn_toggle_laptop"):
        st.session_state.laptop_activo = not st.session_state.laptop_activo

    if st.session_state.laptop_activo:
        c_cpu, c_ram, c_proc = st.columns(3)
        cpu_val = c_cpu.text_input("CPU (% / GHz)", value=tel["cpu"], placeholder="Ej: 2% · 3,00 GHz", key="in_tel_cpu")
        ram_val = c_ram.text_input("Memoria RAM", value=tel["ram"], placeholder="Ej: 5,7 / 7,7 GB (74%)", key="in_tel_ram")
        proc_val = c_proc.text_input("Procesos", value=tel["procesos"], placeholder="Ej: 206", key="in_tel_proc")
        nota_val = st.text_input("Observación / alerta", value=tel["nota"], placeholder="Ej: i3-1115G4 estable", key="in_tel_nota")

        if st.button("Guardar lectura", key="btn_act_laptop"):
            st.session_state.telemetria_laptop = {
                "cpu": cpu_val.strip(),
                "ram": ram_val.strip(),
                "procesos": proc_val.strip(),
                "nota": nota_val.strip(),
                "actualizado": ahora_buin().strftime("%H:%M:%S"),
            }
            st.rerun()

    if tel["cpu"] or tel["ram"] or tel["procesos"] or tel["nota"]:
        m1, m2, m3 = st.columns(3)
        m1.metric("CPU ASUS", tel["cpu"] or "—")
        m2.metric("RAM ASUS", tel["ram"] or "—")
        m3.metric("Procesos", tel["procesos"] or "—")
        if tel["nota"]:
            st.write(f"**Nota:** {tel['nota']}")
        if tel["actualizado"]:
            st.caption(f"Última lectura guardada: {tel['actualizado']} (hora Buin)")

    if st.session_state.cpu_vivo_activo:
        time.sleep(st.session_state.cpu_vivo_seg)
        st.rerun()

# Evita repetir el primer mensaje de saludo si ya se mostró arriba como última respuesta
mensajes_a_mostrar = st.session_state.mensajes
if (
    len(mensajes_a_mostrar) == 1
    and mensajes_a_mostrar[0]["role"] == "assistant"
    and mensajes_a_mostrar[0]["content"] == ultima
):
    mensajes_a_mostrar = []

for m in mensajes_a_mostrar:
    av = pal["avatar"] if m["role"] == "assistant" else "⚡"
    with st.chat_message(m["role"], avatar=av):
        st.markdown(m["content"])

debe_hablar = bool(voz_on and not st.session_state.silenciar and st.session_state.voz_tick > 0 and ultima)
audio_el_b64 = sintetizar_elevenlabs_b64(ultima) if (debe_hablar and usar_el) else ""
audio_id_actual = f"{st.session_state.voz_tick}:{len(st.session_state.mensajes)}:{ultima[:32]}" if debe_hablar else ""

components.html(
    script_reloj_y_voz(
        st.session_state.silenciar or (not voz_on),
        ultima if debe_hablar else "",
        bool(usar_el),
        audio_el_b64,
        audio_id_actual,
    ),
    height=0,
)

prompt = st.chat_input("Escribe tu orden, jefa...")
if prompt:
    st.session_state.mensajes.append({"role": "user", "hora": ahora_buin().strftime("%H:%M:%S"), "content": prompt})
    resp = responder(prompt, pilar, st.session_state.mensajes)
    st.session_state.mensajes.append({"role": "assistant", "hora": ahora_buin().strftime("%H:%M:%S"), "content": resp})
    st.session_state.silenciar = not voz_on
    st.session_state.voz_tick += 1
    st.rerun()
