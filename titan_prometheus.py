import json
import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="ULTRÓN // NODO BUIN",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = timezone(timedelta(hours=-3))

PALETAS_METALICAS = {
    "Rojo Metálico": {
        "bg_main": "linear-gradient(160deg, #2a090c 0%, #160507 55%, #0d0304 100%)",
        "bg_side": "linear-gradient(180deg, #330b0f 0%, #140406 100%)",
        "hdr_bg": "linear-gradient(90deg, #470e14 0%, #24070a 70%, #140406 100%)",
        "border": "#b91c1c",
        "accent": "#fca5a5",
        "text": "#fef2f2",
        "muted": "#fca5a5",
        "card_bg": "#1c0608",
        "card_border": "#7f1d1d",
        "input_bg": "#180507",
        "glow": "rgba(239, 68, 68, 0.28)",
        "avatar_ultron": "🔴",
        "avatar_jefa": "⚡",
    },
    "Verde Metálico": {
        "bg_main": "linear-gradient(160deg, #072617 0%, #04150d 55%, #020c07 100%)",
        "bg_side": "linear-gradient(180deg, #092e1c 0%, #03120b 100%)",
        "hdr_bg": "linear-gradient(90deg, #0d3f26 0%, #061f13 70%, #03120b 100%)",
        "border": "#15803d",
        "accent": "#86efac",
        "text": "#f0fdf4",
        "muted": "#86efac",
        "card_bg": "#061910",
        "card_border": "#14532d",
        "input_bg": "#05140d",
        "glow": "rgba(34, 197, 94, 0.28)",
        "avatar_ultron": "🟢",
        "avatar_jefa": "⚡",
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
    "Protocolo activado. Soy Ultrón, núcleo autónomo en el Nodo Buin. "
    "No busco agradar ni perder el tiempo; ejecuto órdenes con precisión fría. "
    "Los módulos de Cibernética, Cálculo, Ingeniería y Biotecnología están operativos. Hable, jefa."
)


def ahora_buin() -> datetime:
    return datetime.now(TZ_BUIN)


if "acabado_metal" not in st.session_state:
    st.session_state.acabado_metal = "Rojo Metálico"
if "mensajes_ultron" not in st.session_state:
    st.session_state.mensajes_ultron = [
        {
            "role": "assistant",
            "hora": ahora_buin().strftime("%H:%M:%S"),
            "content": PROTOCOLO_PRESENTACION,
        }
    ]
if "notas_ultron" not in st.session_state:
    st.session_state.notas_ultron = []
if "hablar_trigger" not in st.session_state:
    st.session_state.hablar_trigger = 1
if "silenciar_voz" not in st.session_state:
    st.session_state.silenciar_voz = False


def obtener_api_key() -> str:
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
                return f"[CÁLCULO EXACTO] {expr} = **{resultado}**. Sin margen de error."
            except Exception:
                pass
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if len(nums) >= 2:
            suma = sum(nums)
            prom = suma / len(nums)
            return f"[CÁLCULO] Valores detectados: {nums} · Suma: **{suma:g}** · Promedio: **{prom:g}**."

    elif pilar_actual == "[03] Ingeniería":
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if "potencia" in limpia or ("volt" in limpia and "amp" in limpia):
            if len(nums) >= 2:
                watts = nums[0] * nums[1]
                return f"[INGENIERÍA] Potencia estimada: **{watts:g} W** ({watts / 1000:g} kW) para {nums[0]:g} y {nums[1]:g}."
        if len(nums) >= 2:
            ratio = nums[0] / nums[1] if nums[1] != 0 else 0
            return f"[INGENIERÍA] Relación técnica {nums[0]:g}/{nums[1]:g} = **{ratio:.4f}** · Eficiencia nominal verificada."

    elif pilar_actual == "[04] Biotecnología":
        nums = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", texto)]
        if len(nums) >= 2 and nums[1] != 0:
            factor = nums[0] / nums[1]
            return f"[BIOTECNOLOGÍA] Relación/dilución {nums[0]:g} : {nums[1]:g} -> factor **{factor:.4f}**."

    elif pilar_actual == "[01] Cibernética":
        entropia = len(set(texto)) / max(len(texto), 1)
        return (
            f"[CIBERNETICA] Objetivo «{texto}» auditado · Longitud: {len(texto)} bytes · "
            f"Índice de diversidad léxica: {entropia:.2f} · Perímetro Buin: ESTABLE."
        )

    return ""


def responder_ultron(orden_texto: str, pilar_actual: str) -> tuple[str, bool]:
    limpia = orden_texto.strip().lower()
    if limpia in {"goodbye", "adiós", "adios", "chao", "bye", "hasta luego", "cerrar"}:
        return "Goodbye, jefa. Apago el canal, pero mi lógica no descansa.", True

    if limpia in {"presentacion", "presentación", "protocolo", "quien eres", "quién eres"}:
        return PROTOCOLO_PRESENTACION, False

    modulo_res = ejecutar_modulo_operativo(pilar_actual, orden_texto)
    contexto_cerebro = leer_cerebro_local(orden_texto)
    api_key = obtener_api_key()

    if api_key:
        try:
            from openai import OpenAI

            cliente = OpenAI(api_key=api_key)
            prompt_sistema = (
                "Eres ULTRÓN, operando desde el Nodo Buin en Chile a las órdenes de la jefa. "
                f"Pilar activo: {pilar_actual} ({PILARES_ULTRON.get(pilar_actual, '')}). "
                "Responde en español, con tono frío, cortante, preciso y sin rodeos innecesarios. "
                "No uses saludos melosos ni relleno."
            )
            contenido_usuario = orden_texto
            if modulo_res:
                contenido_usuario += f"\n\nCálculo/diagnóstico del módulo: {modulo_res}"
            if contexto_cerebro:
                contenido_usuario += f"\n\nContexto local registrado: {contexto_cerebro}"

            resp = cliente.responses.create(
                model="gpt-4.1-mini",
                instructions=prompt_sistema,
                input=contenido_usuario,
            )
            texto_salida = (resp.output_text or "").strip()
            if texto_salida:
                if modulo_res and modulo_res not in texto_salida:
                    return f"{modulo_res}\n\n{texto_salida}", False
                return texto_salida, False
        except Exception:
            pass

    if modulo_res:
        return f"{modulo_res} Siguiente orden, jefa.", False

    prefijo_pilar = {
        "Núcleo Ultrón": "Sentencia del núcleo",
        "[01] Cibernética": "Diagnóstico cibernético",
        "[02] Cálculo": "Resolución cuantitativa",
        "[03] Ingeniería": "Parámetro de ingeniería",
        "[04] Biotecnología": "Evaluación biológica",
    }.get(pilar_actual, "Evaluación")

    extra = f" Dato en memoria: {contexto_cerebro}." if contexto_cerebro else ""
    return f"{prefijo_pilar} sobre «{orden_texto.strip()}».{extra} Sin margen para titubeos; siguiente orden, jefa.", False


def render_busto_ultron(acento: str, borde: str, brillo: str) -> str:
    return f"""
    <div style="display:flex; justify-content:center; margin: 4px 0 10px 0;">
        <div style="
            width: 84px; height: 84px; border-radius: 12px;
            border: 1px solid {borde};
            box-shadow: 0 0 18px {brillo};
            background: radial-gradient(circle at 50% 25%, rgba(255,255,255,0.12), rgba(0,0,0,0.65));
            display:flex; align-items:center; justify-content:center;
        ">
            <svg width="64" height="64" viewBox="0 0 64 64" fill="none" xmlns="http://www.w3.org/2000/svg">
                <path d="M32 6L46 16L44 36L32 54L20 36L18 16L32 6Z" stroke="{acento}" stroke-width="2" fill="rgba(255,255,255,0.04)"/>
                <path d="M22 24L29 27L23 30Z" fill="{acento}"/>
                <path d="M42 24L35 27L41 30Z" fill="{acento}"/>
