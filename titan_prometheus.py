import os
import requests
import streamlit as st

st.set_page_config(page_title="Prueba NVIDIA", layout="centered")

# Pon aquí tu clave "nvapi-..." si quieres probar directo, o déjalo "" para usar st.secrets / entorno
CLAVE_DIRECTA = ""
MODELO_DEFECTO = "meta/llama-3.1-70b-instruct"
URL_NVIDIA = "https://integrate.api.nvidia.com/v1/chat/completions"


def obtener_secreto(clave: str, defecto: str = "") -> str:
    if clave == "NVIDIA_API_KEY" and CLAVE_DIRECTA.strip():
        return CLAVE_DIRECTA.strip()
    try:
        if hasattr(st, "secrets") and clave in st.secrets:
            val = st.secrets[clave]
            if val is not None and str(val).strip():
                return str(val).strip()
    except Exception:
        pass
    val_env = os.environ.get(clave)
    if val_env is not None and str(val_env).strip():
        return str(val_env).strip()
    return defecto


def consultar_nvidia(system_prompt: str, historial: list, orden: str, temperatura: float = 0.3) -> tuple[str | None, str]:
    api_key = obtener_secreto("NVIDIA_API_KEY")
    if not api_key:
        return None, "Falta NVIDIA_API_KEY (ponla en CLAVE_DIRECTA o en Secrets)"

    modelo = obtener_secreto("NVIDIA_MODEL", MODELO_DEFECTO)
    mensajes = [{"role": "system", "content": str(system_prompt or "Eres un asistente útil y directo.")}]

    for item in (historial or [])[-14:]:
        if isinstance(item, dict):
            rol_raw = str(item.get("rol") or item.get("role") or "user").strip().lower()
            rol_api = "assistant" if rol_raw in ("asistente", "assistant") else "user"
            texto = str(item.get("texto") or item.get("content") or "").strip()
        else:
            rol_api = "user"
            texto = str(item or "").strip()
        if texto:
            mensajes.append({"role": rol_api, "content": texto})

    orden_limpia = str(orden or "").strip()
    if not orden_limpia:
        return None, "La consulta está vacía"
    mensajes.append({"role": "user", "content": orden_limpia})

    try:
        resp = requests.post(
            URL_NVIDIA,
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": modelo,
                "messages": mensajes,
                "temperature": float(temperatura),
            },
            timeout=25,
        )
        if resp.status_code == 200:
            data = resp.json() if resp.text else {}
            choices = data.get("choices") if isinstance(data, dict) else []
            if choices and isinstance(choices[0], dict):
                msg = choices[0].get("message") or {}
                contenido = str(msg.get("content") or "").strip()
                if contenido:
                    return contenido, ""
            return None, f"Respuesta vacía desde NVIDIA ({modelo})"
        return None, f"NVIDIA HTTP {resp.status_code} ({modelo}): {resp.text[:220]}"
    except Exception as exc:
        return None, f"Error de conexión con NVIDIA ({modelo}): {exc}"


def responder_ia(system_prompt: str, historial: list, orden: str, temperatura: float = 0.3) -> tuple[str, str]:
    respuesta, detalle = consultar_nvidia(system_prompt, historial, orden, temperatura)
    if respuesta:
        return respuesta, "NVIDIA"
    return f"No se pudo completar con NVIDIA.\nDetalle: {detalle}", "Sin enlace"


# --- Interfaz mínima funcional ---
st.title("Núcleo NVIDIA")

if "historial" not in st.session_state:
    st.session_state.historial = []

for msg in st.session_state.historial:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

pregunta = st.chat_input("Escribe tu consulta...")
if pregunta:
    st.session_state.historial.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    texto_respuesta, estado = responder_ia(
        system_prompt="Responde de forma clara y directa en español.",
        historial=st.session_state.historial[:-1],
        orden=pregunta,
        temperatura=0.3,
    )

    if estado == "NVIDIA":
        st.session_state.historial.append({"role": "assistant", "content": texto_respuesta})
        with st.chat_message("assistant"):
            st.markdown(texto_respuesta)
    else:
        st.error(texto_respuesta)
