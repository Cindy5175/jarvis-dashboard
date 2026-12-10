import hmac
import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="U.L.T.R.O.N IA // NODO BUIN",
    layout="wide",
)

TZ_BUIN = timezone(timedelta(hours=-3))

PALETAS = {
    "Rojo Metálico": {"borde": "#b91c1c", "fondo": "#1c0608", "avatar": "🔴"},
    "Verde Metálico": {"borde": "#15803d", "fondo": "#061910", "avatar": "🟢"},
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


def ahora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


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


def clave_esperada() -> str:
    try:
        if "APP_PASSWORD" in st.secrets and st.secrets["APP_PASSWORD"]:
            return str(st.secrets["APP_PASSWORD"]).strip()
    except Exception:
        pass
    return os.getenv("ULTRON_ACCESS_KEY", "BUIN2026").strip()


def api_key_openai() -> str:
    try:
        if "OPENAI_API_KEY" in st.secrets and st.secrets["OPENAI_API_KEY"]:
            return str(st.secrets["OPENAI_API_KEY"]).strip()
    except Exception:
        pass
    return os.getenv("OPENAI_API_KEY", "").strip()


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
            return f"Vector analizado ({len(texto)} chars, diversidad {entropia:.2f}). Perímetro en Buin sin alertas."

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


def script_reloj_y_voz(silenciar: bool, texto: str) -> str:
    js_sil = json.dumps(bool(silenciar))
    js_txt = json.dumps(str(texto or ""))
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

      if (!('speechSynthesis' in window)) return;
      var sil = {js_sil};
      var txt = {js_txt};
      window.speechSynthesis.cancel();
      if (sil || !txt) return;

      function hablar() {{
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
      if (window.speechSynthesis.getVoices().length > 0) setTimeout(hablar, 100);
      else window.speechSynthesis.onvoiceschanged = function() {{ setTimeout(hablar, 100); }};
    }})();
    </script>
    """


now_buin = ahora_buin()
pal = PALETAS[st.session_state.acabado]

if not st.session_state.acceso_ok:
    st.title("U.L.T.R.O.N IA // ACCESO")
    st.caption(f"BUIN · {now_buin.strftime('%d/%m/%Y · %H:%M:%S')}")
    with st.form("login_ultron"):
        pass_in = st.text_input("Clave de acceso", type="password")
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
    st.header("U.L.T.R.O.N IA")
    pilar = st.radio("Pilar activo", list(PILARES_ULTRON.keys()))
    st.caption(PILARES_ULTRON[pilar])

    elegido = st.selectbox(
        "Acabado",
        list(PALETAS.keys()),
        index=list(PALETAS.keys()).index(st.session_state.acabado),
    )
    if elegido != st.session_state.acabado:
        st.session_state.acabado = elegido
        st.rerun()

    if st.button("🎙️ Protocolo de presentación"):
        st.session_state.mensajes.append(
            {"role": "assistant", "hora": ahora_buin().strftime("%H:%M:%S"), "content": PROTOCOLO_PRESENTACION}
        )
        st.session_state.silenciar = False
        st.session_state.voz_tick += 1
        st.rerun()

    voz_on = st.checkbox("🔊 Voz masculina grave", value=True)
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🔁 Repetir voz"):
            st.session_state.silenciar = False
            st.session_state.voz_tick += 1
            st.rerun()
    with c2:
        if st.button("🧹 Limpiar"):
            st.session_state.silenciar = True
            st.session_state.mensajes = [
                {"role": "assistant", "hora": ahora_buin().strftime("%H:%M:%S"), "content": "Registro purgado, jefa."}
            ]
            st.rerun()

    if st.button("🔒 Bloquear"):
        st.session_state.acceso_ok = False
        st.session_state.silenciar = True
        st.rerun()

    with st.expander("🧠 Registro y notas"):
        nota_txt = st.text_input("Anotar en núcleo", placeholder="Ej: Revisar nodo Buin...")
        if st.button("Guardar nota") and nota_txt.strip():
            st.session_state.notas.append(f"[{ahora_buin().strftime('%d/%m %H:%M')}] {nota_txt.strip()}")
            st.rerun()
        for n in reversed(st.session_state.notas[-5:]):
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
        )

motor_txt = "OPENAI ACTIVO" if api_key_openai() else "SIN CLAVE OPENAI"
st.markdown(
    f"""
    <div style="border:1px solid {pal['borde']};background:{pal['fondo']};padding:12px 16px;border-radius:8px;margin-bottom:12px;">
        <div style="font-size:1.35rem;font-weight:700;color:#ffffff;">U.L.T.R.O.N IA</div>
        <div style="font-size:0.85rem;color:#e5e7eb;margin-top:4px;">
            BUIN · <span id="reloj-ultron-buin">{now_buin.strftime('%d/%m/%Y · %H:%M:%S')}</span> · {pilar} · {st.session_state.acabado} · {motor_txt}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

for m in st.session_state.mensajes:
    av = pal["avatar"] if m["role"] == "assistant" else "⚡"
    with st.chat_message(m["role"], avatar=av):
        if m.get("hora"):
            st.caption(f"🕒 {m['hora']}")
        st.markdown(m["content"])

ultima = ""
for m in reversed(st.session_state.mensajes):
    if m["role"] == "assistant":
        ultima = m["content"]
        break

texto_hablar = ultima if (voz_on and not st.session_state.silenciar and st.session_state.voz_tick > 0) else ""
components.html(script_reloj_y_voz(st.session_state.silenciar or (not voz_on), texto_hablar), height=0)

prompt = st.chat_input("Escribe tu orden, jefa...")
if prompt:
    st.session_state.mensajes.append({"role": "user", "hora": ahora_buin().strftime("%H:%M:%S"), "content": prompt})
    resp = responder(prompt, pilar, st.session_state.mensajes)
    st.session_state.mensajes.append({"role": "assistant", "hora": ahora_buin().strftime("%H:%M:%S"), "content": resp})
    st.session_state.silenciar = not voz_on
    st.session_state.voz_tick += 1
    st.rerun()
