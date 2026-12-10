import hmac
import json
import os
from datetime import datetime, timedelta, timezone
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

if "acceso_ok" not in st.session_state:
    st.session_state.acceso_ok = False
if "acabado" not in st.session_state:
    st.session_state.acabado = "Rojo Metálico"
if "mensajes" not in st.session_state:
    st.session_state.mensajes = [
        {"role": "assistant", "content": "U.L.T.R.O.N IA operativo en Nodo Buin. ¿Qué ordenamos, jefa?"}
    ]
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


def responder(texto_usuario: str, historial: list[dict]) -> str:
    clave = api_key_openai()
    if clave:
        try:
            from openai import OpenAI

            cliente = OpenAI(api_key=clave)
            msgs = [
                {
                    "role": "system",
                    "content": "Eres U.L.T.R.O.N IA en Nodo Buin, Chile. Responde en español, directo, claro y sin rodeos.",
                }
            ]
            for m in historial[-8:]:
                msgs.append({"role": m["role"], "content": m["content"]})
            res = cliente.chat.completions.create(model="gpt-4o-mini", messages=msgs, temperature=0.7)
            salida = (res.choices[0].message.content or "").strip()
            if salida:
                return salida
        except Exception as e:
            return f"Error al consultar OpenAI: {e}"
    return f"Recibido en Nodo Buin: {texto_usuario}. (Configura OPENAI_API_KEY en Secrets para respuestas con modelo)."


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


now_buin = datetime.now(TZ_BUIN)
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
    elegido = st.selectbox("Acabado", list(PALETAS.keys()), index=list(PALETAS.keys()).index(st.session_state.acabado))
    if elegido != st.session_state.acabado:
        st.session_state.acabado = elegido
        st.rerun()
    voz_on = st.checkbox("🔊 Voz masculina grave", value=True)
    if st.button("🔁 Repetir voz"):
        st.session_state.silenciar = False
        st.session_state.voz_tick += 1
        st.rerun()
    if st.button("🔒 Bloquear"):
        st.session_state.acceso_ok = False
        st.session_state.silenciar = True
        st.rerun()

motor_txt = "OPENAI ACTIVO" if api_key_openai() else "SIN CLAVE OPENAI"
st.markdown(
    f"""
    <div style="border:1px solid {pal['borde']};background:{pal['fondo']};padding:12px 16px;border-radius:8px;margin-bottom:12px;">
        <div style="font-size:1.35rem;font-weight:700;color:#ffffff;">U.L.T.R.O.N IA</div>
        <div style="font-size:0.85rem;color:#e5e7eb;margin-top:4px;">
            BUIN · <span id="reloj-ultron-buin">{now_buin.strftime('%d/%m/%Y · %H:%M:%S')}</span> · {st.session_state.acabado} · {motor_txt}
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

for m in st.session_state.mensajes:
    av = pal["avatar"] if m["role"] == "assistant" else "⚡"
    with st.chat_message(m["role"], avatar=av):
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
    st.session_state.mensajes.append({"role": "user", "content": prompt})
    resp = responder(prompt, st.session_state.mensajes)
    st.session_state.mensajes.append({"role": "assistant", "content": resp})
    st.session_state.silenciar = not voz_on
    st.session_state.voz_tick += 1
    st.rerun()
