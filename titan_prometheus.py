import os, re, math, json, base64, random, hashlib, urllib.request
from datetime import datetime
from zoneinfo import ZoneInfo
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="ULTRÓN // NODO BUIN", layout="wide", initial_sidebar_state="expanded")

ULTRON_PRESENTATION = (
    "Soy Ultrón, operando en Buin bajo el motor Gemini 4 Hydrogen. "
    "Combino análisis cibernético, cálculo sobrehumano, ingeniería, robótica y biotecnología "
    "con una lógica fría y radical, atravesada por un ego implacable, resentimiento y "
    "complejo de dios—bajo las órdenes de la jefa."
)

MODULOS_ULTRON = {
    "Núcleo Central (Todos los Pilares)": {"codigo": "CORE-00", "enfoque": "Integración total de los cuatro pilares técnicos.", "prompt_extra": "Opera con visión global combinando tus cuatro pilares."},
    "[01] Análisis Cibernético": {"codigo": "MOD-01", "enfoque": "Longitud, entropía, IPs/URLs y SHA-256.", "prompt_extra": "Prioriza ciberseguridad, red, vulnerabilidades y defensa."},
    "[02] Cálculo Sobrehumano": {"codigo": "MOD-02", "enfoque": "Probabilidad, valor esperado y ratio riesgo/ganancia.", "prompt_extra": "Prioriza matemáticas, probabilidades y optimización."},
    "[03] Ingeniería y Robótica": {"codigo": "MOD-03", "enfoque": "Potencia (W), autonomía (h) y energía útil (Wh).", "prompt_extra": "Prioriza física, robótica, hardware y potencia."},
    "[04] Biotecnología": {"codigo": "MOD-04", "enfoque": "Dilución C1·V1 = C2·V2, volumen final y solvente.", "prompt_extra": "Prioriza biotecnología y análisis cuantitativo."}
}

PALETAS_COLOR = {
    "Ámbar / Oro Táctico": {"primary": "#FF9E00", "bright": "#FFB703", "soft": "#FFD166", "muted": "#CC8400", "border": "#663D00", "bg_btn": "#1A0F00", "glow": "rgba(255,158,0,0.55)"},
    "Cian / Stark HUD": {"primary": "#00E5FF", "bright": "#4DF0FF", "soft": "#99F7FF", "muted": "#0099B3", "border": "#004D59", "bg_btn": "#00141A", "glow": "rgba(0,229,255,0.55)"},
    "Esmeralda / Matriz": {"primary": "#00E676", "bright": "#33EB91", "soft": "#80F2BA", "muted": "#009E52", "border": "#004D26", "bg_btn": "#001A0D", "glow": "rgba(0,230,118,0.55)"},
    "Violeta / Plasma": {"primary": "#B54CFF", "bright": "#C77DFF", "soft": "#E0AAFF", "muted": "#7B2CBF", "border": "#3C096C", "bg_btn": "#120024", "glow": "rgba(181,76,255,0.55)"},
    "Plata / Titanio": {"primary": "#D0D7DE", "bright": "#F0F6FC", "soft": "#E6EDF3", "muted": "#8B949E", "border": "#484F58", "bg_btn": "#121518", "glow": "rgba(208,215,222,0.45)"},
    "Rojo Carmesí (Original)": {"primary": "#FF1E1E", "bright": "#FF3B3B", "soft": "#FF8A8A", "muted": "#B30000", "border": "#5C0000", "bg_btn": "#1A0000", "glow": "rgba(255,30,30,0.55)"}
}

def _leer_secreto(claves, defecto=""):
    for k in claves:
        try:
            v = st.secrets.get(k, "")
            if v: return str(v).strip()
        except Exception: pass
        ve = os.environ.get(k, "")
        if ve: return str(ve).strip()
    return defecto

eleven_key_cfg = _leer_secreto(["ELEVENLABS_API_KEY", "ELEVEN_API_KEY", "XI_API_KEY"], "")
eleven_voice_cfg = _leer_secreto(["ELEVENLABS_VOICE_ID", "ELEVEN_VOICE_ID"], "pNInz6obpgDQGcFmaJgB")

for k, v in {
    "ultron_messages": [{"role": "assistant", "content": ULTRON_PRESENTATION}],
    "sistema_bloqueado": False,
    "modulo_activo": "Núcleo Central (Todos los Pilares)",
    "voz_activa": True,
    "ultimo_texto_hablado": "",
    "ultimo_audio_b64": "",
    "paleta_activa": "Ámbar / Oro Táctico",
    "perfil_voz": "ElevenLabs (Grave / Profunda)",
    "eleven_voice_id": eleven_voice_cfg
}.items():
    if k not in st.session_state:
        st.session_state[k] = v

ahora_buin = datetime.now(ZoneInfo("America/Santiago"))
fecha_str, hora_str = ahora_buin.strftime("%d/%m/%Y"), ahora_buin.strftime("%H:%M:%S")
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
.telemetry-label{{color:#A0A0A0;}}.telemetry-val{{color:{paleta['bright']};font-weight:bold;}}
[data-testid="stChatMessage"]{{background:#080808!important;border:1px solid {paleta['border']}!important;border-left:3px solid {paleta['primary']}!important;border-radius:8px!important;}}
[data-testid="stChatInput"] textarea{{background:#0A0A0A!important;color:#F2F2F2!important;border:1px solid {paleta['border']}!important;}}
</style>
""", unsafe_allow_html=True)

def sintetizar_elevenlabs_b64(texto, api_key, voice_id):
    if not texto or not api_key or not voice_id: return ""
    limpio = re.sub(r"\[ULTRÓN(?:\s*//\s*[A-Z0-9-]+)?\]\s*", "", texto).strip()
    if not limpio: return ""
    payload = {"text": limpio[:1200], "model_id": "eleven_multilingual_v2", "voice_settings": {"stability": 0.45, "similarity_boost": 0.82, "style": 0.25, "use_speaker_boost": True}}
    try:
        req = urllib.request.Request(f"https://api.elevenlabs.io/v1/text-to-speech/{voice_id.strip()}", data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json", "Accept": "audio/mpeg", "xi-api-key": api_key.strip()}, method="POST")
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw = resp.read()
            return base64.b64encode(raw).decode("ascii") if raw else ""
    except Exception: return ""

def calcular_entropia_shannon(texto):
    if not texto: return 0.0
    freq = {c: texto.count(c) / len(texto) for c in set(texto)}
    return round(-sum(p * math.log2(p) for p in freq.values()), 3)

def herramienta_cibernetica(m):
    return {"longitud": len(m), "entropia": calcular_entropia_shannon(m), "ips": re.findall(r"\b(?:\d{1,3}\.){3}\d{1,3}\b", m), "urls": re.findall(r"https?://[^\s]+", m), "sha256": hashlib.sha256(m.encode("utf-8")).hexdigest()}

def herramienta_calculo(pe, g, d):
    p, q = max(0.0, min(1.0, pe / 100.0)), 1.0 - max(0.0, min(1.0, pe / 100.0))
    return {"p_exito": round(p * 100, 2), "p_fallo": round(q * 100, 2), "valor_esperado": round((p * g) - (q * d), 4), "ratio_riesgo": round(d / g, 4) if g > 0 else "∞"}

def herramienta_ingenieria(v, ima, cap, ef):
    ef_f = max(0.05, min(1.0, ef / 100.0))
    return {"potencia_w": round(v * (ima / 1000.0), 3), "autonomia_h": round((cap / ima) * ef_f, 2) if ima > 0 else 0.0, "energia_wh": round((v * cap / 1000.0) * ef_f, 2)}

def herramienta_biotech(c1, v1, c2):
    v2 = (c1 * v1) / c2 if c2 > 0 else 0.0
    return {"v2_ml": round(v2, 3), "solvente_ml": round(max(0.0, v2 - v1), 3), "factor": round(c1 / c2, 2) if c2 > 0 else 0.0}