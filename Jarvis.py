from __future__ import annotations

import asyncio
from datetime import datetime
import os
import re
from urllib.parse import quote
from zoneinfo import ZoneInfo

import requests
import streamlit as st
import streamlit.components.v1 as components

try:
    from duckduckgo_search import DDGS
except Exception:
    DDGS = None

TZ_BUIN = ZoneInfo("America/Santiago")
TICKERS_DEFECTO = ["VOO", "O", "MCD", "MS", "PG", "JNJ", "KO"]

st.set_page_config(
    page_title="J.A.R.V.I.S — Nodo Buin",
    page_icon="🔺",
    layout="wide",
    initial_sidebar_state="expanded",
)


def obtener_secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def obtener_hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()


def saludo_dinamico() -> str:
    hora = obtener_hora_buin().hour
    if 5 <= hora < 12:
        tramo = "Buenos días"
    elif 12 <= hora < 20:
        tramo = "Buenas tardes"
    else:
        tramo = "Buenas noches"
    return f"{tramo}, jefa. J.A.R.V.I.S operativo en Nodo Buin."


def sintetizar_voz_jarvis(texto: str) -> tuple[bytes | None, str]:
    limpio = re.sub(r"\s+", " ", (texto or "")).strip()[:600]
    if not limpio:
        return None, "Texto vacío para síntesis."

    try:
        import edge_tts
    except Exception:
        return None, "Falta instalar edge-tts en requirements.txt."

    voz = obtener_secreto("JARVIS_EDGE_VOICE", "es-CL-LorenzoNeural")
    tono = obtener_secreto("JARVIS_EDGE_PITCH", "-12Hz")
    velocidad = obtener_secreto("JARVIS_EDGE_RATE", "-8%")

    async def _generar() -> bytes:
        com = edge_tts.Communicate(limpio, voice=voz, pitch=tono, rate=velocidad)
        chunks: list[bytes] = []
        async for item in com.stream():
            if item.get("type") == "audio" and item.get("data"):
                chunks.append(item["data"])
        return b"".join(chunks)

    try:
        loop = asyncio.new_event_loop()
        try:
            audio_bytes = loop.run_until_complete(_generar())
        finally:
            loop.close()
        if audio_bytes:
            return audio_bytes, "OK"
        return None, "Edge TTS no devolvió audio."
    except Exception as exc:
        return None, f"Error Edge TTS: {exc}"


@st.cache_data(ttl=300, show_spinner=False)
def obtener_clima_buin() -> dict | None:
    url = (
        "https://api.open-meteo.com/v1/forecast"
        "?latitude=-33.733&longitude=-70.74"
        "&current=temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
        "&timezone=America%2FSantiago"
    )
    try:
        resp = requests.get(url, timeout=6)
        if resp.status_code == 200:
            return resp.json().get("current") or {}
    except Exception:
        pass
    return None


@st.cache_data(ttl=300, show_spinner=False)
def obtener_divisas() -> dict[str, float]:
    out: dict[str, float] = {}
    try:
        resp = requests.get("https://open.er-api.com/v6/latest/USD", timeout=6)
        if resp.status_code == 200:
            rates = resp.json().get("rates") or {}
            if "CLP" in rates:
                out["USD_CLP"] = float(rates["CLP"])
            if "EUR" in rates and float(rates["EUR"]) > 0:
                out["EUR_USD"] = 1.0 / float(rates["EUR"])
                if "CLP" in rates:
                    out["EUR_CLP"] = float(rates["CLP"]) / float(rates["EUR"])
    except Exception:
        pass
    return out


@st.cache_data(ttl=120, show_spinner=False)
def consultar_ticker(simbolo: str) -> dict | None:
    sym = quote(simbolo.strip().upper())
    if not sym:
        return None
    url = f"https://query1.finance.yahoo.com/v8/finance/chart/{sym}?interval=1d&range=5d"
    try:
        resp = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=6)
        if resp.status_code == 200:
            result = (resp.json().get("chart", {}).get("result") or [{}])[0]
            meta = result.get("meta") or {}
            precio = meta.get("regularMarketPrice")
            prev = meta.get("chartPreviousClose") or meta.get("previousClose")
            if precio is not None:
                pct = 0.0
                if prev:
                    pct = ((float(precio) - float(prev)) / float(prev)) * 100.0
                return {
                    "ticker": sym,
                    "precio": float(precio),
                    "pct": pct,
                    "moneda": str(meta.get("currency", "USD")),
                }
    except Exception:
        pass
    return None


@st.cache_data(ttl=180, show_spinner=False)
def buscar_web(consulta: str, max_res: int = 4) -> list[dict]:
    limpia = (consulta or "").strip()
    if not limpia:
        return []
    if DDGS is not None:
        try:
            items: list[dict] = []
            with DDGS() as ddgs:
                for row in ddgs.text(limpia, max_results=max_res):
                    items.append(
                        {
                            "titulo": row.get("title") or "Resultado",
                            "resumen": row.get("body") or "",
                            "url": row.get("href") or "",
                        }
                    )
            if items:
                return items
        except Exception:
            pass
    try:
        url = f"https://en.wikipedia.org/api/rest_v1/page/summary/{quote(limpia)}"
        resp = requests.get(url, headers={"User-Agent": "JARVIS-NodoBuin/1.0"}, timeout=5)
        if resp.status_code == 200:
            data = resp.json()
            if data.get("extract"):
                return [
                    {
                        "titulo": data.get("title") or limpia,
                        "resumen": data.get("extract") or "",
                        "url": data.get("content_urls", {}).get("desktop", {}).get("page", ""),
                    }
                ]
    except Exception:
        pass
    return []


def consultar_llm_jarvis(prompt: str, historial: list[dict]) -> tuple[str, str]:
    limpio = (prompt or "").strip()
    saludos = {
        "hola",
        "buenas",
        "buenos dias",
        "buenos días",
        "buenas tardes",
        "buenas noches",
        "hey",
        "que tal",
        "qué tal",
    }
    if limpio.lower().rstrip("!?. ") in saludos:
        return saludo_dinamico(), "Local"

    sistema = (
        "Eres J.A.R.V.I.S, asistente personal en Nodo Buin, Chile. "
        "Responde en español con elegancia, claridad y brevedad útil."
    )

    groq_key = obtener_secreto("GROQ_API_KEY")
    if groq_key:
        mensajes = [{"role": "system", "content": sistema}]
        for m in historial[-10:]:
            rol = "assistant" if m.get("rol") == "asistente" else "user"
            mensajes.append({"role": rol, "content": m.get("texto", "")})
        mensajes.append({"role": "user", "content": limpio})
        try:
            resp = requests.post(
                "https://api.groq.com/openai/v1/chat/completions",
                headers={"Authorization": f"Bearer {groq_key}", "Content-Type": "application/json"},
                json={
                    "model": obtener_secreto("GROQ_MODEL", "llama-3.3-70b-versatile"),
                    "messages": mensajes,
                    "temperature": 0.4,
                },
                timeout=20,
            )
            if resp.status_code == 200:
                txt = resp.json()["choices"][0]["message"]["content"].strip()
                if txt:
                    return txt, "Groq"
        except Exception:
            pass

    openai_key = obtener_secreto("OPENAI_API_KEY")
    if openai_key:
        mensajes = [{"role": "system", "content": sistema}]
        for m in historial[-10:]:
            rol = "assistant" if m.get("rol") == "asistente" else "user"
            mensajes.append({"role": rol, "content": m.get("texto", "")})
        mensajes.append({"role": "user", "content": limpio})
        try:
            resp = requests.post(
                "https://api.openai.com/v1/chat/completions",
                headers={"Authorization": f"Bearer {openai_key}", "Content-Type": "application/json"},
                json={
                    "model": obtener_secreto("OPENAI_MODEL", "gpt-4o-mini"),
                    "messages": mensajes,
                    "temperature": 0.4,
                },
                timeout=20,
            )
            if resp.status_code == 200:
                txt = resp.json()["choices"][0]["message"]["content"].strip()
                if txt:
                    return txt, "OpenAI"
        except Exception:
            pass

    gemini_key = obtener_secreto("GEMINI_API_KEY")
    if gemini_key:
        try:
            modelo = obtener_secreto("GEMINI_MODEL", "gemini-2.5-flash")
            url = f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent?key={gemini_key}"
            resp = requests.post(
                url,
                json={"contents": [{"role": "user", "parts": [{"text": f"{sistema}\n\n{limpio}"}]}]},
                timeout=20,
            )
            if resp.status_code == 200:
                cands = resp.json().get("candidates") or []
                if cands:
                    partes = cands[0].get("content", {}).get("parts") or []
                    txt = "".join(p.get("text", "") for p in partes).strip()
                    if txt:
                        return txt, "Gemini"
        except Exception:
            pass

    resultados = buscar_web(limpio, max_res=2)
    if resultados:
        top = resultados[0]
        return f"{top['titulo']}: {top['resumen']}", "Web"
    return (
        "Sin motor LLM activo. Agrega GROQ_API_KEY, OPENAI_API_KEY o GEMINI_API_KEY en Secrets y haz Reboot app.",
        "Local",
    )


def inicializar_estado() -> None:
    defaults = {
        "mensajes": [{"rol": "asistente", "motor": "Sistema", "texto": saludo_dinamico()}],
        "voz_auto_jarvis": False,
        "jarvis_audio_bytes": None,
        "jarvis_audio_estado": "",
        "notas_jarvis": [],
        "tareas_jarvis": [],
        "bitacora_jarvis": [],
        "ultimo_busqueda": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def aplicar_estilo_stark() -> None:
    st.markdown(
        """
        <style>
        .stApp {
            background: radial-gradient(circle at top, #0d1b2a 0%, #060911 65%);
            color: #e2e8f0;
        }
        [data-testid="stSidebar"] {
            background-color: #070c16;
            border-right: 1px solid #1e3a5f;
        }
        [data-testid="stExpander"] {
            border: 1px solid #1d4ed8;
            border-radius: 10px;
            background-color: rgba(15, 23, 42, 0.72);
            margin-bottom: 6px;
        }
        [data-testid="stExpander"] summary {
            color: #93c5fd;
            font-weight: 600;
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_banner_stark() -> None:
    fecha_hoy = obtener_hora_buin().strftime("%d-%m-%Y")
    html_banner = f"""
    <div style="
        display:flex;align-items:center;gap:16px;
        border:1px solid #38bdf8;
        background:linear-gradient(90deg,rgba(14,116,144,0.25),rgba(15,23,42,0.85));
        border-radius:14px;padding:12px 18px;font-family:sans-serif;color:#f8fafc;
    ">
      <svg width="60" height="60" viewBox="0 0 100 100" aria-label="Arc Reactor">
        <circle cx="50" cy="50" r="44" fill="#071324" stroke="#38bdf8" stroke-width="3"/>
        <polygon points="50,18 78,68 22,68" fill="none" stroke="#7dd3fc" stroke-width="3"/>
        <circle cx="50" cy="52" r="14" fill="#38bdf8" fill-opacity="0.35" stroke="#e0f2fe" stroke-width="2.5"/>
      </svg>
      <div style="flex:1;min-width:0;">
        <div style="font-size:1.25rem;font-weight:800;letter-spacing:0.04em;">J.A.R.V.I.S · NODO BUIN</div>
        <div style="font-size:0.85rem;color:#7dd3fc;">
          Fecha: {fecha_hoy} · Hora: <span id="reloj-buin">--:--:--</span> · 15 módulos tácticos · Voz Edge TTS
        </div>
      </div>
      <svg width="76" height="60" viewBox="0 0 120 100" aria-label="Globo Orbital">
        <circle cx="56" cy="50" r="28" fill="#082f49" stroke="#38bdf8" stroke-width="2"/>
        <ellipse cx="56" cy="50" rx="28" ry="10" fill="none" stroke="#7dd3fc" stroke-width="1.2"/>
        <ellipse cx="56" cy="50" rx="10" ry="28" fill="none" stroke="#7dd3fc" stroke-width="1.2"/>
        <ellipse cx="56" cy="50" rx="50" ry="15" transform="rotate(-18 56 50)" fill="none" stroke="#bae6fd" stroke-width="1.5" stroke-dasharray="4 3"/>
        <circle cx="101" cy="34" r="5" fill="#f8fafc"/>
      </svg>
    </div>
    <script>
      function tickBuin() {{
        const el = document.getElementById("reloj-buin");
        if (!el) return;
        const now = new Date();
        el.textContent = now.toLocaleTimeString("es-CL", {{
          timeZone: "America/Santiago",
          hour12: false
        }});
      }}
      tickBuin();
      setInterval(tickBuin, 1000);
    </script>
    """
    components.html(html_banner, height=96)


def render_modulos_jarvis() -> None:
    # 1. Clima Buin
    with st.expander("1. 🌤️ Clima Buin", expanded=False):
        clima = obtener_clima_buin()
        if clima:
            st.metric("Temperatura", f"{clima.get('temperature_2m', 'N/D')} °C")
            st.caption(
                f"Humedad: {clima.get('relative_humidity_2m', 'N/D')}% · "
                f"Viento: {clima.get('wind_speed_10m', 'N/D')} km/h"
            )
        else:
            st.caption("Sin lectura meteorológica disponible.")

    # 2. Dólar y Euro
    with st.expander("2. 💱 Dólar & Euro", expanded=False):
        fx = obtener_divisas()
        if fx:
            if "USD_CLP" in fx:
                st.metric("USD / CLP", f"${fx['USD_CLP']:,.2f}")
            if "EUR_CLP" in fx:
                st.metric("EUR / CLP", f"${fx['EUR_CLP']:,.2f}")
        else:
            st.caption("Sin cotizaciones FX en este momento.")

    # 3. Búsqueda Web
    with st.expander("3. 🔎 Búsqueda Web", expanded=False):
        q = st.text_input("Consulta rápida", key="jarvis_web_q")
        if st.button("Buscar", key="jarvis_web_btn", use_container_width=True) and q.strip():
            st.session_state["ultimo_busqueda"] = buscar_web(q.strip(), max_res=3)
        for item in st.session_state.get("ultimo_busqueda", []):
            st.markdown(f"**{item['titulo']}**")
            st.caption(item["resumen"][:220])
            if item["url"]:
                st.markdown(f"[Abrir enlace]({item['url']})")

    # 4. Cámara
    with st.expander("4. 📷 Cámara", expanded=False):
        foto = st.camera_input("Capturar visual", key="jarvis_cam")
        if foto is not None:
            st.image(foto, caption="Captura activa", use_container_width=True)

    # 5. Voz (Programar + Reproducir)
    with st.expander("5. 🎙️ Voz (Programar / Reproducir)", expanded=False):
        st.caption("Motor: Edge TTS (es-CL-LorenzoNeural · grave)")
        st.session_state["voz_auto_jarvis"] = st.toggle(
            "Programar síntesis automática en chat",
            value=bool(st.session_state["voz_auto_jarvis"]),
        )
        guion = st.text_area(
            "Texto a programar",
            value="Enlace confirmado, jefa. J.A.R.V.I.S en línea desde el Nodo Buin.",
            height=70,
            key="jarvis_voz_guion",
        )
        c1, c2 = st.columns(2)
        with c1:
            if st.button("Programar voz", key="jarvis_prog_voz", use_container_width=True):
                audio_bytes, estado_voz = sintetizar_voz_jarvis(guion)
                st.session_state["jarvis_audio_bytes"] = audio_bytes
                st.session_state["jarvis_audio_estado"] = estado_voz
        with c2:
            if st.button("Limpiar audio", key="jarvis_limpiar_voz", use_container_width=True):
                st.session_state["jarvis_audio_bytes"] = None
                st.session_state["jarvis_audio_estado"] = ""

        if st.session_state.get("jarvis_audio_bytes"):
            st.audio(st.session_state["jarvis_audio_bytes"], format="audio/mpeg")
        elif st.session_state.get("jarvis_audio_estado") not in (None, "", "OK"):
            st.caption(st.session_state["jarvis_audio_estado"])

    # 6. Enlace Orbital Starlink
    with st.expander("6. 🛰️ Enlace Starlink Buin", expanded=False):
        st.caption("Coordenadas: -33.7330, -70.7400 · Región Metropolitana")
        st.link_button(
            "Mapa satelital OSM",
            "https://www.openstreetmap.org/?mlat=-33.733&mlon=-70.74#map=10/-33.733/-70.74",
            use_container_width=True,
        )

    # 7. Cartera
    with st.expander("7. 📈 Cartera Acciones", expanded=False):
        for sym in TICKERS_DEFECTO:
            info = consultar_ticker(sym)
            if info:
                st.write(f"**{info['ticker']}**: {info['precio']:.2f} {info['moneda']} ({info['pct']:+.2f}%)")
            else:
                st.caption(f"{sym}: N/D")

    # 8. Cotizador Puntual
    with st.expander("8. 💹 Cotizador Puntual", expanded=False):
        sym_in = st.text_input("Ticker (ej. NVDA, AAPL)", key="jarvis_ticker_in")
        if sym_in.strip():
            info = consultar_ticker(sym_in.strip())
            if info:
                st.metric(info["ticker"], f"{info['precio']:.2f} {info['moneda']}", f"{info['pct']:+.2f}%")
            else:
                st.caption("No encontrado.")

    # 9. Notas Rápidas
    with st.expander("9. 📝 Notas", expanded=False):
        with st.form("jarvis_nota_form", clear_on_submit=True):
            nota = st.text_input("Nueva nota")
            if st.form_submit_button("Guardar") and nota.strip():
                st.session_state["notas_jarvis"].append(nota.strip())
        for n in st.session_state["notas_jarvis"]:
            st.write(f"• {n}")

    # 10. Tareas
    with st.expander("10. ✅ Tareas", expanded=False):
        with st.form("jarvis_tarea_form", clear_on_submit=True):
            tarea = st.text_input("Nueva tarea")
            if st.form_submit_button("Agregar") and tarea.strip():
                st.session_state["tareas_jarvis"].append({"texto": tarea.strip(), "ok": False})
        for i, t in enumerate(st.session_state["tareas_jarvis"]):
            st.session_state["tareas_jarvis"][i]["ok"] = st.checkbox(t["texto"], value=t["ok"], key=f"jt_{i}")

    # 11. Reloj & Zona
    with st.expander("11. 🕒 Reloj Nodo Buin", expanded=False):
        st.write(obtener_hora_buin().strftime("%Y-%m-%d %H:%M:%S %Z"))

    # 12. Traductor Rápido
    with st.expander("12. 🌐 Traductor", expanded=False):
        txt_tr = st.text_area("Texto", height=65, key="jarvis_tr_txt")
        dest_tr = st.selectbox("Destino", ["Inglés", "Portugués", "Español"], key="jarvis_tr_dest")
        if st.button("Traducir", key="jarvis_tr_btn", use_container_width=True) and txt_tr.strip():
            out_tr, _ = consultar_llm_jarvis(f"Traduce al {dest_tr}: {txt_tr.strip()}", [])
            st.write(out_tr)

    # 13. Calculadora
    with st.expander("13. 🧮 Calculadora", expanded=False):
        expr = st.text_input("Expresión (+, -, *, /, .)", value="1000 * 1.19", key="jarvis_calc_expr")
        if re.fullmatch(r"[0-9+\-*/().\s]+", expr or ""):
            try:
                st.metric("Resultado", str(eval(expr, {"__builtins__": {}}, {})))
            except Exception:
                st.caption("Expresión inválida.")

    # 14. Estado de Claves
    with st.expander("14. 🔑 Estado APIs", expanded=False):
        st.write("GROQ_API_KEY:", "OK" if obtener_secreto("GROQ_API_KEY") else "No configurada")
        st.write("OPENAI_API_KEY:", "OK" if obtener_secreto("OPENAI_API_KEY") else "No configurada")
        st.write("GEMINI_API_KEY:", "OK" if obtener_secreto("GEMINI_API_KEY") else "No configurada")
        st.write("Edge TTS:", "Activo (es-CL-LorenzoNeural)")

    # 15. Bitácora
    with st.expander("15. 📜 Bitácora", expanded=False):
        for entry in st.session_state["bitacora_jarvis"][-10:]:
            st.caption(entry)


def main() -> None:
    inicializar_estado()
    aplicar_estilo_stark()

    with st.sidebar:
        st.markdown("### 🔺 Módulos J.A.R.V.I.S")
        if st.button("🧹 Purgar chat", use_container_width=True, key="jarvis_purgar"):
            st.session_state["mensajes"] = [{"rol": "asistente", "motor": "Sistema", "texto": saludo_dinamico()}]
            st.session_state["jarvis_audio_bytes"] = None
            st.rerun()
        render_modulos_jarvis()

    render_banner_stark()

    for msg in st.session_state["mensajes"]:
        rol_ui = "assistant" if msg.get("rol") == "asistente" else "user"
        with st.chat_message(rol_ui):
            if rol_ui == "assistant":
                st.caption(f"J.A.R.V.I.S · {msg.get('motor', 'IA')}")
            st.write(msg.get("texto", ""))

    orden = st.chat_input("Orden para J.A.R.V.I.S...", key="jarvis_chat_input")
    if orden and orden.strip():
        texto_orden = orden.strip()
        st.session_state["mensajes"].append({"rol": "usuario", "motor": "", "texto": texto_orden})
        respuesta, motor = consultar_llm_jarvis(texto_orden, st.session_state["mensajes"][:-1])
        st.session_state["mensajes"].append({"rol": "asistente", "motor": motor, "texto": respuesta})
        hora_txt = obtener_hora_buin().strftime("%H:%M:%S")
        st.session_state["bitacora_jarvis"].append(f"[{hora_txt}] {texto_orden[:60]}")

        if st.session_state.get("voz_auto_jarvis"):
            audio_bytes, estado_voz = sintetizar_voz_jarvis(respuesta)
            st.session_state["jarvis_audio_bytes"] = audio_bytes
            st.session_state["jarvis_audio_estado"] = estado_voz
        st.rerun()


if __name__ == "__main__":
    main()
