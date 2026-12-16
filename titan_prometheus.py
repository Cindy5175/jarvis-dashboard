import os
import requests
import streamlit as st


def obtener_secreto(clave: str, defecto: str = "") -> str:
    try:
        if hasattr(st, "secrets") and clave in st.secrets:
            valor = st.secrets[clave]
            if valor is not None:
                return str(valor).strip()
    except Exception:
        pass
    valor_env = os.environ.get(clave)
    if valor_env is not None:
        return str(valor_env).strip()
    return defecto


def consultar_nvidia(system_prompt: str, historial: list, orden: str, temperatura: float) -> tuple[str | None, str]:
    api_key = obtener_secreto("NVIDIA_API_KEY")
    if not api_key:
        return None, "NVIDIA: falta NVIDIA_API_KEY"

    modelo = obtener_secreto("NVIDIA_MODEL", "meta/llama-3.1-70b-instruct")
    mensajes = [{"role": "system", "content": str(system_prompt or "")}]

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
    mensajes.append({"role": "user", "content": orden_limpia})

    try:
        resp = requests.post(
            "https://integrate.api.nvidia.com/v1/chat/completions",
            headers={
                "Authorization": f"Bearer {api_key}",
                "Content-Type": "application/json",
            },
            json={
                "model": modelo,
                "messages": mensajes,
                "temperature": float(temperatura),
            },
            timeout=20,
        )
        if resp.status_code == 200:
            data = resp.json() if resp.text else {}
            choices = data.get("choices") if isinstance(data, dict) else []
            contenido = ""
            if choices and isinstance(choices[0], dict):
                mensaje = choices[0].get("message") or {}
                contenido = str(mensaje.get("content") or "").strip()
            if contenido:
                return contenido, ""
            return None, f"NVIDIA ({modelo}): respuesta vacía"
        return None, f"NVIDIA HTTP {resp.status_code} ({modelo}): {resp.text[:180]}"
    except Exception as exc:
        return None, f"NVIDIA error ({modelo}): {exc}"


def responder_ia(system_prompt: str, historial: list, orden: str, temperatura: float) -> tuple[str, str]:
    respuesta, detalle_nvidia = consultar_nvidia(system_prompt, historial, orden, temperatura)
    if respuesta:
        return respuesta, "NVIDIA"

    aviso = detalle_nvidia or "Ningún motor devolvió respuesta"
    return (
        f"Recibí tu consulta «{orden}», pero no se pudo completar con NVIDIA.\n"
        f"Diagnóstico: `{aviso}`"
    ), "Sin enlace"
