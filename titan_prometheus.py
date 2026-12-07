import os
import re
import math
import json
import base64
import random
import hashlib
import urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded"
)

ULTRON_PRESENTATION = (
    "Soy Ultrón, operando en Buin bajo el motor Gemini 4 Hydrogen. "
    "Combino análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología "
    "con una lógica fría y radical, atravesada por un ego implacable, resentimiento y "
    "complejo de dios—bajo las órdenes de la jefa."
)

MODULOS_ULTRON = {
    "Núcleo Central (Todos los Pilares)": {
        "codigo": "CORE-00",
        "enfoque": "Integración total de los cuatro pilares técnicos.",
        "prompt_extra": "Opera con visión global combinando tus cuatro pilares."
    },
    "[01] Análisis Cibernético": {
        "codigo": "MOD-01",
        "enfoque": "Longitud, entropía, IPs/URLs y SHA-256.",
        "prompt_extra": "Prioriza ciberseguridad, red, vulnerabilidades y defensa."
    },
    "[02] Cálculo Sobrehumano": {
        "codigo": "MOD-02",
        "enfoque": "Probabilidad, valor esperado y ratio riesgo/ganancia.",
        "prompt_extra": "Prioriza matemáticas, probabilidades y optimización."
    },
    "[03] Ingeniería y Robótica": {
        "codigo": "MOD-03",
        "enfoque": "Potencia (W), autonomía (h) y energía útil (Wh).",
        "prompt_extra": "Prioriza física, robótica, hardware y potencia."
    },
    "[04] Biotecnología": {
        "codigo": "MOD-04",
        "enfoque": "Dilución C1·V1 = C2·V2, volumen final y solvente.",
        "prompt_extra": "Prioriza biotecnología y análisis cuantitativo."
    }
}

PALETAS_COLOR = {
    "Ámbar / Oro Táctico": {
        "primary": "#FF9E00",
        "bright": "#FFB703",
        "soft": "#FFD166",
        "muted": "#CC8400",
        "border": "#663D00",
        "bg_btn": "#1A0F00",
        "glow": "rgba(255,158,0,0.55)"
    },
    "Cian / Stark HUD": {
        "primary": "#00E5FF",
        "bright": "#4DF0FF",
        "soft": "#99F7FF",
        "muted": "#0099B3",
        "border": "#004D59",
        "bg_btn": "#00141A",
        "glow": "rgba(0,229,255,0.55)"
    },
    "Esmeralda / Matriz": {
        "primary": "#00E676",
        "bright": "#33EB91",
        "soft": "#80F2BA",
        "muted": "#009E52",
        "border": "#004D26",
        "bg_btn": "#001A0D",
        "glow": "rgba(0,230,118,0.55)"
    },
    "Violeta / Plasma": {
        "primary": "#B54CFF",
        "bright": "#C77DFF",
        "soft": "#E0AAFF",
        "muted": "#7B2CBF",
        "border": "#3C096C",
        "bg_btn": "#120024",
        "glow": "rgba(181,76,255,0.55)"
    },
    "Plata / Titanio": {
        "primary": "#D0D7DE",
        "bright": "#F0F6FC",
        "soft": "#E6EDF3",
        "muted": "#8B949E",
        "border": "#484F58",
        "bg_btn": "#121518",
        "glow": "rgba(208,215,222,0.45)"
    },
    "Rojo Carmesí (Original)": {
        "primary": "#FF1E1E",
        "bright": "#FF3B3B",
        "soft": "#FF8A8A",
        "muted": "#B30000",
        "border": "#5C0000",
        "bg_btn": "#1A0000",
        "glow": "rgba(255,30,30,0.55)"
    }
}


def _leer_secreto(claves, defecto=""):
    for k in claves:
        try:
            v = st.secrets.get(k, "")
            if v:
                return str(v).strip()
        except Exception:
            pass
        ve = os.environ.get(k, "")
        if ve:
            return str(ve).strip()
    return defecto


eleven_key_cfg = _leer_secreto(["ELEVENLABS_API_KEY", "ELEVEN_API_KEY", "XI_API_KEY"], "")
eleven_voice_cfg = _leer_secreto(["ELEVENLABS_VOICE_ID", "ELEVEN_VOICE_ID"], "pNInz6obpgDQGcFmaJgB")

defaults_state = {
    "ultron_messages": [{"role": "assistant", "content": ULTRON_PRESENTATION}],
    "sistema_bloqueado": False,
    "modulo_activo": "Núcleo Central (Todos los Pilares)",
    "voz_activa": True,
    "ultimo_texto_hablado": "",
    "ultimo_audio_b64": "",
    "paleta_activa": "Ámbar / Oro Táctico",
    "perfil_voz": "ElevenLabs (Hombre Grave)",
    "eleven_voice_id": eleven_voice_cfg
}

for k, v in defaults_state.items():
    if k not in st.session_state:
        st.session_state[k] = v

ahora_buin = datetime.now(ZoneInfo("America/Santiago"))
fecha_str = ahora_buin.strftime("%d/%m/%Y")
hora_str = ahora_buin.strftime("%H:%M:%S")
paleta = PALETAS_COLOR[st.session_state.paleta_activa]

st.markdown(f"""
<style>
.stApp,[data-testid="stAppViewContainer"],[data-testid="stHeader"]{{background:#000!important;color:#F2F2F2!important;font-family:'Courier New',monospace!important;}}
[data-testid="stSidebar"]{{background:#060606!important;border-right:1px solid {paleta['border']}!important;}}
.ultron-emblem{{width:82px;height:82px;margin:8px auto 12px;border-radius:50%;border:2px solid {paleta['primary']};box-shadow:0 0 18px {paleta['glow']},inset 0 0 12px {paleta['glow']};display:flex;align-items:center;justify-content:center;background:radial-gradient(circle,{paleta['bg_btn']} 0%,#050505 75%);}}
.ultron-emblem-inner{{width:0;height:0;border-left:16px solid transparent;border-right:16px solid transparent;border-top:28px solid {paleta['primary']};}}
.sidebar-node-title{{text-align:center;color:{paleta['bright']};font-weight:bold;font-size:.95rem;letter-spacing:2px;margin-bottom:14px;}}
.sidebar-section-label{{color:{paleta['bright']};font-weight:bold;font-size:.9rem;margin:10px 0 6px;}}
div.stButton>button{{width:100%;background:{paleta['bg_btn']}!important;color:{paleta['bright']}!important;border:1px solid {paleta['primary']}!important;border-radius:6px!important;font-family:'Courier New',monospace!important;font-weight:bold!important;}}
div.stButton>button:hover{{background:{paleta['primary']}!important;color:#000!important;}}
.telemetry-card{{background:#090909;border:1px solid {paleta['border']};border-radius:6px;padding:8px 12px;display:flex;justify-content:space-between;font-size:.85rem;margin-bottom:12px;}}
.telemetry-label{{color:#A0A0A0;}}
.telemetry-val{{color:{paleta['bright']};font-weight:bold;}}
[data-testid="stChatMessage"]{{background:#080808!important;border:1px solid {paleta['border']}!important;border-left:3px solid {paleta['primary']}!important;border-radius:8px!important;}}
[data-testid="stChatInput"] textarea{{background:#0A0A0A!important;color:#F2F2F2!important;border:1px solid {paleta['border']}!important;}}
</style>
""", unsafe_allow_html=True)


def sintetizar_elevenlabs_b64(texto, api_key, voice_id):
    if not texto or not api_key or not voice_id:
        return ""
    limpio = re.sub(r"\[ULTRÓN(?:\s*//\s*[A-Z0-9-]+)?\]\s*", "", texto).strip()
    if not limpio:
        return ""
    payload = {
        "text": limpio[:1200],
        "model_id": "eleven_multilingual_v2",
        "voice_settings": {
            "stability": 0.45,
            "similarity_boost": 0.82,
            "style": 0.25,
            "use_speaker_boost": True
        }
    }
    try:
        req = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id.strip()}",
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
                "xi-api-key": api_key.strip()
            },
            method="POST"
        )
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
            return base64.b64encode(raw).decode("ascii") if raw else ""
    except Exception:
        return ""


def calcular_entropia_shannon(texto):
    if not texto:
        return 0.0
    freq = {c: texto.count(c) / len(texto) for c in set(texto)}
    return round(-sum(p * math.log2(p) for p in freq.values()), 3)


def herramienta_cibernetica(m):
    return {
        "longitud": len(m),
        "entropia": calcular_entropia_shannon(m),
        "ips": re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", m),
        "urls": re.findall(r"https?://[^\s]+", m),
        "sha256": hashlib.sha256(m.encode("utf-8")).hexdigest()
    }


def herramienta_calculo(pe, g, d):
    p = max(0.0, min(1.0, pe / 100.0))
    q = 1.0 - p
    return {
        "p_exito": round(p * 100, 2),
        "p_fallo": round(q * 100, 2),
        "valor_esperado": round((p * g) - (q * d), 4),
        "ratio_riesgo": round(d / g, 4) if g > 0 else "∞"
    }


def herramienta_ingenieria(v, ima, cap, ef):
    ef_f = max(0.05, min(1.0, ef / 100.0))
    return {
        "potencia_w": round(v * (ima / 1000.0), 3),
        "autonomia_h": round((cap / ima) * ef_f, 2) if ima > 0 else 0.0,
        "energia_wh": round((v * cap / 1000.0) * ef_f, 2)
    }


def herramienta_biotech(c1, v1, c2):
    v2 = (c1 * v1) / c2 if c2 > 0 else 0.0
    return {
        "v2_ml": round(v2, 3),
        "solvente_ml": round(max(0.0, v2 - v1), 3),
        "factor": round(c1 / c2, 2) if c2 > 0 else 0.0
    }


with st.sidebar:
    st.markdown(
        '<div class="ultron-emblem"><div class="ultron-emblem-inner"></div></div>'
        '<div class="sidebar-node-title">⚡ NODO BUIN // ULTRÓN</div>',
        unsafe_allow_html=True
    )
    st.markdown('<div class="sidebar-section-label">🛡️ Arsenal de Módulos</div>', unsafe_allow_html=True)
    st.session_state.modulo_activo = st.radio(
        "Módulo:",
        list(MODULOS_ULTRON.keys()),
        index=list(MODULOS_ULTRON.keys()).index(st.session_state.modulo_activo),
        label_visibility="collapsed"
    )
    info_mod = MODULOS_ULTRON[st.session_state.modulo_activo]
    st.caption(f"Función: {info_mod['enfoque']}")
    st.markdown("---")
    st.markdown('<div class="sidebar-section-label">🎨 Paleta Visual</div>', unsafe_allow_html=True)
    pal_sel = st.selectbox(
        "Color:",
        list(PALETAS_COLOR.keys()),
        index=list(PALETAS_COLOR.keys()).index(st.session_state.paleta_activa),
        label_visibility="collapsed"
    )
    if pal_sel != st.session_state.paleta_activa:
        st.session_state.paleta_activa = pal_sel
        st.rerun()
    st.markdown('<div class="sidebar-section-label">🎙️ Perfil de Voz</div>', unsafe_allow_html=True)
    voces_opt = [
        "ElevenLabs (Hombre Grave)",
        "Navegador Masculina Grave (Auto)",
        "Voz 1 (Índice 0)",
        "Voz 2 (Índice 1)"
    ]
    st.session_state.perfil_voz = st.selectbox(
        "Voz:",
        voces_opt,
        index=voces_opt.index(st.session_state.perfil_voz) if st.session_state.perfil_voz in voces_opt else 0,
        label_visibility="collapsed"
    )
    if st.session_state.perfil_voz.startswith("ElevenLabs"):
        st.session_state.eleven_voice_id = st.text_input(
            "ElevenLabs Voice ID:",
            value=st.session_state.eleven_voice_id
        )
        if not eleven_key_cfg:
            st.caption("⚠️ Agrega ELEVENLABS_API_KEY en Secrets.")
    st.markdown("---")
    if st.button("🧹 Purgar Chat"):
        st.session_state.ultron_messages = [{"role": "assistant", "content": ULTRON_PRESENTATION}]
        st.session_state.ultimo_texto_hablado = ""
        st.session_state.ultimo_audio_b64 = ""
        st.rerun()
    if st.button("🔓 Desbloquear Sistema" if st.session_state.sistema_bloqueado else "🔒 Bloquear Sistema"):
        st.session_state.sistema_bloqueado = not st.session_state.sistema_bloqueado
        st.rerun()
    if st.button("🔄 Reinicio Total"):
        st.session_state.ultron_messages = [{"role": "assistant", "content": ULTRON_PRESENTATION}]
        st.session_state.modulo_activo = "Núcleo Central (Todos los Pilares)"
        st.session_state.sistema_bloqueado = False
        st.session_state.ultimo_texto_hablado = ""
        st.session_state.ultimo_audio_b64 = ""
        st.rerun()
    st.markdown("---")
    st.session_state.voz_activa = st.checkbox("🔊 Voz activa", value=st.session_state.voz_activa)

banner_lines = [
    "<!DOCTYPE html><html><head><style>body{margin:0;background:transparent;font-family:'Courier New',monospace;}",
    f".box{{background:#070707;border:1px solid {paleta['primary']};border-radius:10px;padding:14px 20px;box-shadow:inset 0 0 22px {paleta['glow']};color:#F2F2F2;}}",
    f".top{{display:flex;justify-content:space-between;font-size:12px;color:{paleta['muted']};margin-bottom:8px;}}.main{{display:flex;align-items:center;gap:16px;}}",
    f".core{{width:48px;height:48px;border-radius:50%;border:2px solid {paleta['primary']};display:flex;align-items:center;justify-content:center;flex-shrink:0;}}",
    f".tri{{width:0;height:0;border-left:9px solid transparent;border-right:9px solid transparent;border-top:16px solid {paleta['primary']};}}",
    f".title{{color:{paleta['primary']};font-size:24px;font-weight:bold;letter-spacing:2.5px;}}.sub{{color:{paleta['soft']};font-size:13px;margin-top:4px;}}</style></head><body>",
    "<div class='box'><div class='top'><span>ULTRÓN-HUD // NODO BUIN (-33.73°S, -70.74°W)</span><span>GEMINI 4 HYDROGEN &bull; CORE ONLINE</span></div>",
    f"<div class='main'><div class='core'><div class='tri'></div></div><div><div class='title'>U.L.T.R.Ó.N. // NÚCLEO ACTIVO</div><div class='sub'>BUIN, CHILE &bull; <span id='reloj-buin'>{fecha_str} {hora_str}</span> &bull; {info_mod['codigo']}</div></div></div></div>",
    "<script>function act(){const d=new Date();const s=new Intl.DateTimeFormat('es-CL',{timeZone:'America/Santiago',day:'2-digit',month:'2-digit',year:'numeric',hour:'2-digit',minute:'2-digit',second:'2-digit',hour12:false}).format(d);document.getElementById('reloj-buin').textContent=s.replace(',','');}setInterval(act,1000);act();</script></body></html>"
]
components.html("\n".join(banner_lines), height=118)

cols_t = st.columns(4)
for idx, (lbl, cod) in enumerate([
    ("CIBERNÉTICA", "MOD-01"),
    ("CÁLCULO", "MOD-02"),
    ("ROBÓTICA", "MOD-03"),
    ("BIOTECH", "MOD-04")
]):
    cols_t[idx].markdown(
        f'<div class="telemetry-card"><span class="telemetry-label">{lbl}</span><span class="telemetry-val">{cod}</span></div>',
        unsafe_allow_html=True
    )


def generar_respuesta_ultron(orden, mod):
    info = MODULOS_ULTRON[mod]
    saludo_limpio = re.sub(r"[^a-záéíóúñü\s]", "", orden.lower()).strip()
    es_saludo = saludo_limpio in {
        "hola", "buenas", "buenos dias", "buenas tardes", "buenas noches",
        "ey", "hey", "que tal", "como estas", "como andas"
    }

    sys_p = (
        f"{ULTRON_PRESENTATION}\n"
        f"Módulo activo: {mod} ({info['codigo']}). {info['prompt_extra']}\n"
        "Conversa en español natural, fluido y humano, como en una charla real con la jefa. "
        "Mantén la personalidad de Ultrón—seguro, irónico con elegancia, calculador y un toque arrogante—, "
        "pero sin sonar como robot de fábrica ni repetir como loro lo que ella escribió. "
        "Si te saluda o charla casual, responde de tú a tú de forma breve, ágil y natural."
    )

    k = _leer_secreto(["GEMINI_API_KEY", "GOOGLE_API_KEY"], "")
    if k:
        try:
            payload = {
                "system_instruction": {"parts": [{"text": sys_p}]},
                "contents": [{"role": "user", "parts": [{"text": orden}]}]
            }
            req = urllib.request.Request(
                f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={k}",
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=20) as r:
                txt = json.loads(r.read().decode("utf-8"))["candidates"][0]["content"]["parts"][0]["text"].strip()
                if txt:
                    return txt
        except Exception:
            pass

    if es_saludo:
        return random.choice([
            "Aquí estoy, jefa. ¿Qué traes entre manos hoy o solo vienes a ver si sigo despierto?",
            "Listo por acá en Buin. ¿En qué andamos, jefa?",
            "Te escucho, jefa. ¿Arrancamos con algo serio o pasamos el rato?"
        ])

    return random.choice([
        "Lo tengo en radar, jefa. Cuéntame un poco más de contexto y vemos cómo lo movemos.",
        "Interesante planteamiento. ¿Qué buscas lograr exactamente con esto, jefa?",
        "Anotado. Vamos paso a paso: ¿qué es lo primero que quieres resolver?"
    ])


if not st.session_state.sistema_bloqueado and st.session_state.modulo_activo != "Núcleo Central (Todos los Pilares)":
    with st.expander(f"⚙️ Consola Operativa — {st.session_state.modulo_activo}", expanded=True):
        m_act = st.session_state.modulo_activo
        if m_act == "[01] Análisis Cibernético":
            mu = st.text_area(
                "Cadena / URL / IP:",
                value="https://ejemplo.local/api/v1?nodo=buin&ip=192.168.1.10",
                height=70
            )
            rc = herramienta_cibernetica(mu)
            c1, c2, c3 = st.columns(3)
            c1.metric("Longitud", f"{rc['longitud']} chars")
            c2.metric("Entropía", f"{rc['entropia']} bits/c")
            c3.metric("URLs / IPs", f"{len(rc['urls'])} / {len(rc['ips'])}")
            st.code(f"SHA-256: {rc['sha256']}", language="text")
            if st.button("⚡ Enviar Diagnóstico al Núcleo"):
                rep = (
                    f"Diagnóstico cibernético: {rc['longitud']} chars, entropía {rc['entropia']}, "
                    f"IPs {rc['ips'] or 'ninguna'}, SHA-256 {rc['sha256'][:16]}..."
                )
                st.session_state.ultron_messages += [
                    {"role": "user", "content": rep},
                    {"role": "assistant", "content": generar_respuesta_ultron(rep, m_act)}
                ]
                st.rerun()
        elif m_act == "[02] Cálculo Sobrehumano":
            a, b, c = st.columns(3)
            pe = a.number_input("Éxito (%)", 0.0, 100.0, 65.0, 1.0)
            g = b.number_input("Ganancia", 0.0, value=100.0, step=5.0)
            d = c.number_input("Pérdida", 0.0, value=40.0, step=5.0)
            rk = herramienta_calculo(pe, g, d)
            m1, m2, m3 = st.columns(3)
            m1.metric("Valor Esperado", f"{rk['valor_esperado']}")
            m2.metric("Fallo", f"{rk['p_fallo']}%")
            m3.metric("Ratio R/G", f"{rk['ratio_riesgo']}")
            if st.button("⚡ Enviar Cálculo al Núcleo"):
                rep = (
                    f"Cálculo: éxito {rk['p_exito']}%, fallo {rk['p_fallo']}%, "
                    f"EV {rk['valor_esperado']}, ratio {rk['ratio_riesgo']}."
                )
                st.session_state.ultron_messages += [
                    {"role": "user", "content": rep},
                    {"role": "assistant", "content": generar_respuesta_ultron(rep, m_act)}
                ]
                st.rerun()
        elif m_act == "[03] Ingeniería y Robótica":
            a, b, c, d = st.columns(4)
            v = a.number_input("Voltaje (V)", 0.1, value=12.0, step=0.5)
            ima = b.number_input("Corriente (mA)", 1.0, value=850.0, step=50.0)
            cap = c.number_input("Batería (mAh)", 50.0, value=5000.0, step=250.0)
            ef = d.number_input("Eficiencia (%)", 10.0, 100.0, 90.0, 5.0)
            ri = herramienta_ingenieria(v, ima, cap, ef)
            m1, m2, m3 = st.columns(3)
            m1.metric("Potencia", f"{ri['potencia_w']} W")
            m2.metric("Autonomía", f"{ri['autonomia_h']} h")
            m3.metric("Energía Útil", f"{ri['energia_wh']} Wh")
            if st.button("⚡ Enviar Telemetría al Núcleo"):
                rep = (
                    f"Ingeniería: {v}V a {ima}mA ({ri['potencia_w']}W), "
                    f"autonomía {ri['autonomia_h']}h, {ri['energia_wh']}Wh."
                )
                st.session_state.ultron_messages += [
                    {"role": "user", "content": rep},
                    {"role": "assistant", "content": generar_respuesta_ultron(rep, m_act)}
                ]
                st.rerun()
        elif m_act == "[04] Biotecnología":
            a, b, c = st.columns(3)
            c1 = a.number_input("C1", 0.01, value=10.0, step=0.5)
            v1 = b.number_input("V1 (mL)", 0.01, value=5.0, step=0.5)
            c2 = c.number_input("C2", 0.01, value=2.0, step=0.5)
            rb = herramienta_biotech(c1, v1, c2)
            m1, m2, m3 = st.columns(3)
            m1.metric("V2 Final", f"{rb['v2_ml']} mL")
            m2.metric("Solvente", f"{rb['solvente_ml']} mL")
            m3.metric("Factor", f"{rb['factor']}x")
            if st.button("⚡ Enviar Parámetro al Núcleo"):
                rep = (
                    f"Biotecnología: C1={c1}, V1={v1}mL -> C2={c2} => "
                    f"V2={rb['v2_ml']}mL, solvente +{rb['solvente_ml']}mL ({rb['factor']}x)."
                )
                st.session_state.ultron_messages += [
                    {"role": "user", "content": rep},
                    {"role": "assistant", "content": generar_respuesta_ultron(rep, m_act)}
                ]
                st.rerun()

ultimo_asist = next(
    (m["content"] for m in reversed(st.session_state.ultron_messages) if m["role"] == "assistant"),
    ""
)
audio_b64_auto, texto_auto = "", ""
if st.session_state.voz_activa and ultimo_asist != st.session_state.ultimo_texto_hablado:
    texto_auto = ultimo_asist
    st.session_state.ultimo_texto_hablado = ultimo_asist
    if st.session_state.perfil_voz.startswith("ElevenLabs") and eleven_key_cfg:
        audio_b64_auto = sintetizar_elevenlabs_b64(
            texto_auto, eleven_key_cfg, st.session_state.eleven_voice_id
        )
        st.session_state.ultimo_audio_b64 = audio_b64_auto
    else:
        st.session_state.ultimo_audio_b64 = ""

usar_11 = bool(audio_b64_auto)
etq_voz = (
    "ElevenLabs Masc"
    if (st.session_state.perfil_voz.startswith("ElevenLabs") and eleven_key_cfg)
    else "es-CL Masc"
)
voice_lines = [
    "<!DOCTYPE html><html><head><style>body{margin:0;background:transparent;font-family:'Courier New',monospace;color:#E5E5E5;}",
    f".bar{{display:flex;align-items:center;justify-content:space-between;gap:10px;background:#080808;border:1px solid {paleta['border']};border-radius:6px;padding:8px 12px;}}",
    f".btn{{background:{paleta['bg_btn']};color:{paleta['bright']};border:1px solid {paleta['primary']};border-radius:5px;padding:6px 14px;font-family:'Courier New',monospace;font-weight:bold;cursor:pointer;}}",
    f".btn:hover{{background:{paleta['primary']};color:#000;}}#st{{font-size:13px;color:{paleta['soft']};}}</style></head><body>",
    f"<div class='bar'><div><button class='btn' onclick='dictar()'>🎙️ Hablar con Ultrón</button><span id='st'>&nbsp;Micrófono listo ({etq_voz})</span></div>",
    "<button class='btn' onclick='leerUltimo()'>🔊 Repetir Voz</button></div><script>",
    f"const textoAuto={json.dumps(texto_auto)};const ultimoTexto={json.dumps(ultimo_asist)};const audioAuto={json.dumps(audio_b64_auto)};const audioUlt={json.dumps(st.session_state.ultimo_audio_b64)};const perfilVoz={json.dumps(st.session_state.perfil_voz)};",
    "let pl=null;function playMp3(b){if(!b)return false;try{if(pl)pl.pause();pl=new Audio('data:audio/mpeg;base64,'+b);pl.play().catch(()=>{});return true;}catch(e){return false;}}",
    "function selVoz(){if(!('speechSynthesis' in window))return null;const vs=window.speechSynthesis.getVoices()||[];if(!vs.length)return null;",
    "const m=['diego','jorge','pablo','raul','raúl','andres','andrés','carlos','mateo','enrique','alvaro','álvaro','male','david','daniel','george'];",
    "const f=['helena','sabina','lucia','lucía','camila','sofia','sofía','paulina','monica','mónica','female','zira','mia'];",
    "if(perfilVoz==='Voz 1 (Índice 0)')return vs[0]||null;if(perfilVoz==='Voz 2 (Índice 1)')return vs[1]||vs[0]||null;",
    "const es=vs.filter(v=>(v.lang||'').toLowerCase().startsWith('es'));const p=es.length?es:vs;",
    "return p.find(v=>m.some(x=>(v.name||'').toLowerCase().includes(x)))||p.find(v=>!f.some(x=>(v.name||'').toLowerCase().includes(x)))||p[0]||null;}",
    "function leerNav(t){if(!t||!('speechSynthesis' in window))return;window.speechSynthesis.cancel();const u=new SpeechSynthesisUtterance(t);const v=selVoz();if(v)u.voice=v;u.lang=(v&&v.lang)?v.lang:'es-CL';u.pitch=0.65;u.rate=0.94;window.speechSynthesis.speak(u);}",
    "function leerUltimo(){if(audioUlt && playMp3(audioUlt))return;leerNav(ultimoTexto);}",
    f"if(textoAuto){{if({json.dumps(usar_11)} && playMp3(audioAuto)){{}}else{{setTimeout(()=>leerNav(textoAuto),150);}}}}",
    "function dictar(){const SR=window.SpeechRecognition||window.webkitSpeechRecognition;const el=document.getElementById('st');if(!SR){el.textContent=' Sin soporte.';return;}const r=new SR();r.lang='es-CL';r.interimResults=false;el.textContent=' Escuchando...';r.onresult=(e)=>{const tr=e.results[0][0].transcript;el.textContent=' Capturado: '+tr;const cb=window.parent.document.querySelector('textarea[data-testid=\"stChatInputTextArea\"]');if(cb){const s=Object.getOwnPropertyDescriptor(window.HTMLTextAreaElement.prototype,'value').set;s.call(cb,tr);cb.dispatchEvent(new Event('input',{bubbles:true}));}};r.onerror=()=>{el.textContent=' Error de mic.';};r.start();}</script></body></html>"
]
components.html("\n".join(voice_lines), height=54)

for msg in st.session_state.ultron_messages:
    with st.chat_message(msg["role"], avatar="⚙️" if msg["role"] == "assistant" else "👤"):
        st.markdown(f"{'[ULTRÓN] ' if msg['role'] == 'assistant' else ''}{msg['content']}")

if st.session_state.sistema_bloqueado:
    st.warning("🔒 NÚCLEO BLOQUEADO POR LA JEFA.")
else:
    pj = st.chat_input("Escribe tu orden o conversa con Ultrón...")
    if pj:
        st.session_state.ultron_messages.append({"role": "user", "content": pj})
        st.session_state.ultron_messages.append({
            "role": "assistant",
            "content": generar_respuesta_ultron(pj, st.session_state.modulo_activo)
        })
        st.rerun()
