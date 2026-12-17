from datetime import datetime
import os
from zoneinfo import ZoneInfo
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="U.L.T.R.O.N IA — Nodo Buin",
    page_icon="🔴",
    layout="wide",
    initial_sidebar_state="expanded",
)

TZ_BUIN = ZoneInfo("America/Santiago")
CLAVE_DEFECTO = "lajefa"

MODOS_IA = [
    "Análisis & Estrategia",
    "Monitoreo de Red & Alertas",
    "Asistente Personal",
    "Modo Silencioso",
]

TEMAS_COLOR = {
    "Rojo / Oscuro (Ultron)": {
        "accent": "#ef4444",
        "accent_soft": "#f87171",
        "banner_bg": "linear-gradient(90deg,#231115 0%,#141821 58%,#111924 100%)",
        "banner_border": "#472028",
    },
    "Verde Esmeralda": {
        "accent": "#10b981",
        "accent_soft": "#34d399",
        "banner_bg": "linear-gradient(90deg,#09221a 0%,#141821 58%,#101d24 100%)",
        "banner_border": "#144b39",
    },
    "Violeta / Ciber": {
        "accent": "#8b5cf6",
        "accent_soft": "#c4b5fd",
        "banner_bg": "linear-gradient(90deg,#1c1230 0%,#141821 58%,#111827 100%)",
        "banner_border": "#3b2669",
    },
}


def secreto(nombre: str, defecto: str = "") -> str:
    try:
        if nombre in st.secrets and st.secrets[nombre] is not None:
            return str(st.secrets[nombre]).strip().strip('"').strip("'")
    except Exception:
        pass
    return str(os.getenv(nombre, defecto) or "").strip().strip('"').strip("'")


def hora_buin() -> datetime:
    try:
        return datetime.now(TZ_BUIN)
    except Exception:
        return datetime.now()


def aplicar_estilo(tema_nombre: str) -> None:
    paleta = TEMAS_COLOR.get(tema_nombre, TEMAS_COLOR["Rojo / Oscuro (Ultron)"])
    acento = paleta["accent"]
    banner_bg = paleta["banner_bg"]
    banner_border = paleta["banner_border"]

    css = (
        "<style>"
        ".stApp{background-color:#0b0e14;color:#e2e8f0;}"
        "div[data-testid='stSidebar']{background-color:#11151d;border-right:1px solid #262e3d;}"
        f".banner-box{{background:{banner_bg};border:1px solid {banner_border};border-left:4px solid {acento};border-radius:10px;padding:12px 16px;margin-bottom:12px;}}"
        f".kpi-card{{background-color:#131720;border:1px solid #262e3d;border-top:3px solid {acento};border-radius:9px;padding:10px 12px;margin-bottom:10px;}}"
        ".kpi-title{font-size:0.74rem;color:#94a3b8;font-weight:600;margin-bottom:4px;}"
        ".kpi-val{font-size:1.08rem;font-weight:800;color:#f8fafc;line-height:1.2;}"
        ".kpi-val-pos{font-size:1.08rem;font-weight:800;color:#34d399;line-height:1.2;}"
        ".kpi-sub{font-size:0.72rem;color:#94a3b8;font-weight:600;margin-top:3px;}"
        ".card-panel{background-color:#131720;border:1px solid #262e3d;border-radius:10px;padding:12px 14px;margin-bottom:10px;}"
        ".badge-ok{display:inline-block;background-color:#064e3b;color:#34d399;border:1px solid #10b981;border-radius:6px;padding:2px 8px;font-size:0.7rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".badge-warn{display:inline-block;background-color:#451a03;color:#fbbf24;border:1px solid #d97706;border-radius:6px;padding:2px 8px;font-size:0.7rem;font-weight:700;margin-right:4px;margin-bottom:4px;}"
        ".mod-a{background-color:#0a221b;border:1px solid #134e3a;border-left:3px solid #10b981;border-radius:8px;padding:9px 11px;margin-bottom:8px;}"
        ".mod-b{background-color:#19152e;border:1px solid #382e69;border-left:3px solid #8b5cf6;border-radius:8px;padding:9px 11px;margin-bottom:8px;}"
        ".stButton>button{border-radius:7px;font-weight:700;}"
        "</style>"
    )
    st.markdown(css, unsafe_allow_html=True)


def init_state() -> None:
    defaults = {
        "acceso_ok": False,
        "nucleo_activo": False,
        "bloqueo_seguridad": False,
        "modo_demo": False,
        "tema_color": "Rojo / Oscuro (Ultron)",
        "modo_ia": MODOS_IA[0],
        "sensibilidad": 50,
        "logs_ia": [],
        "notas_rapidas": "",
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v


def render_acceso() -> None:
    clave = secreto("ACCESO_CLAVE") or secreto("ULTRON_PASS") or CLAVE_DEFECTO
    st.title("🔴 U.L.T.R.O.N IA — Nodo Buin")
    st.subheader("U.L.T.R.O.N IA · Control de Acceso")
    with st.form("form_acceso_ultron", clear_on_submit=True):
        ingresada = st.text_input("Clave de acceso", type="password")
        if st.form_submit_button("Activar terminal"):
            if ingresada == clave:
                st.session_state.acceso_ok = True
                st.rerun()
            else:
                st.error("Clave incorrecta.")


def obtener_datos() -> dict:
    activo = st.session_state.nucleo_activo and not st.session_state.bloqueo_seguridad
    if st.session_state.modo_demo:
        horas = ["08:00", "10:00", "12:00", "14:00", "16:00", "18:00", "20:00", "22:30"]
        df = pd.DataFrame({"Carga Cognitiva (%)": [18, 24, 31, 27, 42, 36, 29, 22]}, index=horas)
        df.index.name = "Hora"
        return {
            "tareas": 14,
            "precision": 98.4,
            "modulos": 4,
            "ms": 120,
            "serie": df,
            "logs": [
                {"Hora": "22:30:10", "Módulo": "U.L.T.R.O.N IA · NÚCLEO", "Acción": "DIAGNÓSTICO", "Detalle": "Integridad verificada", "Estado": "DEMO"},
                {"Hora": "21:15:04", "Módulo": "U.L.T.R.O.N IA · MEMORIA", "Acción": "ÍNDICE", "Detalle": "Contexto local listo", "Estado": "DEMO"},
                {"Hora": "19:40:22", "Módulo": "U.L.T.R.O.N IA · FILTROS", "Acción": "BLOQUEO", "Detalle": "Ruido externo descartado", "Estado": "DEMO"},
            ],
            "m1_sub": "U.L.T.R.O.N IA · Núcleo Principal",
            "m1_txt": "Operativo · Sin tarjeta gráfica dedicada",
            "m1_pie": "Vista previa (DEMO)",
            "m2_sub": "U.L.T.R.O.N IA · Escudo de Filtros",
            "m2_txt": "Autogestión activa · $0 comprometidos",
            "m2_pie": "Vista previa (DEMO)",
            "subprocesos": ["Núcleo IA", "Memoria", "Filtros", "Bitácora"],
        }

    df_cero = pd.DataFrame({"Carga Cognitiva (%)": [0, 0]}, index=["00:00", "Ahora"])
    df_cero.index.name = "Hora"
    return {
        "tareas": len(st.session_state.logs_ia),
        "precision": 0.0,
        "modulos": 1 if activo else 0,
        "ms": 0,
        "serie": df_cero,
        "logs": st.session_state.logs_ia,
        "m1_sub": "U.L.T.R.O.N IA · Núcleo Principal",
        "m1_txt": "En espera · Sin actividad externa",
        "m1_pie": "Listo para recibir instrucciones",
        "m2_sub": "U.L.T.R.O.N IA · Escudo de Filtros",
        "m2_txt": "Control local activo · $0 comprometidos",
        "m2_pie": "Protección sin pagos externos",
        "subprocesos": ["Núcleo IA", "Memoria", "Filtros", "Bitácora"],
    }


def procesar_comando(cmd: str) -> None:
    txt = (cmd or "").strip()
    if not txt:
        return
    if st.session_state.bloqueo_seguridad:
        st.warning("Bloqueo de seguridad activo. Libéralo en la barra lateral.")
        return
    ahora_str = hora_buin().strftime("%H:%M:%S")
    modulo = "U.L.T.R.O.N IA · MEMORIA" if any(w in txt.upper() for w in ("MEMORIA", "NOTA", "GUARD")) else "U.L.T.R.O.N IA · NÚCLEO"
    st.session_state.logs_ia.insert(
        0,
        {
            "Hora": ahora_str,
            "Módulo": modulo,
            "Acción": "COMANDO",
            "Detalle": txt[:80],
            "Estado": "REGISTRADO",
        },
    )


def render_sidebar(datos: dict) -> None:
    activo = st.session_state.nucleo_activo and not st.session_state.bloqueo_seguridad
    with st.sidebar:
        st.markdown("### 🔴 U.L.T.R.O.N IA — CONTROL")
        st.caption("U.L.T.R.O.N IA · NODO LOCAL · BUIN, CHILE")
        st.divider()

        st.markdown("#### 🔌 U.L.T.R.O.N IA · ESTADO DEL SISTEMA")
        n_cls = "badge-ok" if activo else "badge-warn"
        n_txt = "ACTIVO" if activo else "STANDBY"
        st.markdown(f'<span class="badge-ok">ONLINE</span><span class="{n_cls}">NÚCLEO: {n_txt}</span>', unsafe_allow_html=True)
        modo_txt = "Vista Demo Visual" if st.session_state.modo_demo else "Modo Limpio (0)"
        st.caption(f"Respuesta: {datos['ms']}ms · {modo_txt}")
        st.divider()

        st.markdown("#### ⚙️ U.L.T.R.O.N IA · PARÁMETROS")
        st.session_state.modo_demo = st.toggle("👁️ Vista Demo Visual", value=st.session_state.modo_demo)
        opciones_tema = list(TEMAS_COLOR.keys())
        st.session_state.tema_color = st.selectbox(
            "🎨 Tema / Colores",
            opciones_tema,
            index=opciones_tema.index(st.session_state.tema_color) if st.session_state.tema_color in opciones_tema else 0,
        )
        if st.session_state.bloqueo_seguridad:
            st.session_state.nucleo_activo = False
            st.toggle("NÚCLEO U.L.T.R.O.N IA", value=False, disabled=True)
        else:
            st.session_state.nucleo_activo = st.toggle("NÚCLEO U.L.T.R.O.N IA", value=st.session_state.nucleo_activo)
        st.session_state.modo_ia = st.selectbox("Modo de Operación", MODOS_IA, index=MODOS_IA.index(st.session_state.modo_ia))
        st.session_state.sensibilidad = st.slider("Nivel de Detalle (%)", 0, 100, int(st.session_state.sensibilidad), 5)
        st.divider()

        if not st.session_state.bloqueo_seguridad:
            if st.button("🛑 BLOQUEO DE SEGURIDAD", type="primary", use_container_width=True):
                st.session_state.bloqueo_seguridad = True
                st.session_state.nucleo_activo = False
                st.rerun()
        else:
            st.error("BLOQUEO DE SEGURIDAD ACTIVO")
            if st.button("🟢 REACTIVAR NÚCLEO", use_container_width=True):
                st.session_state.bloqueo_seguridad = False
                st.rerun()


def main() -> None:
    try:
        init_state()
        aplicar_estilo(st.session_state.get("tema_color", "Rojo / Oscuro (Ultron)"))
        if not st.session_state.acceso_ok:
            render_acceso()
            return

        datos = obtener_datos()
        render_sidebar(datos)
        acento = TEMAS_COLOR.get(st.session_state.tema_color, TEMAS_COLOR["Rojo / Oscuro (Ultron)"])["accent"]
        activo = st.session_state.nucleo_activo and not st.session_state.bloqueo_seguridad
        estado_txt = "ACTIVO" if activo else "STANDBY"
        estado_badge = "badge-ok" if activo else "badge-warn"
        demo_badge = '<span class="badge-warn" style="margin-left:6px;vertical-align:middle;">DEMO VISUAL</span>' if st.session_state.modo_demo else ""

        st.markdown(
            f'<div class="banner-box">'
            f'<div style="font-size:1.16rem;font-weight:800;color:#f8fafc;">'
            f'<span style="color:{acento};">🔴</span> U.L.T.R.O.N IA — NODO BUIN'
            f'<span class="{estado_badge}" style="margin-left:8px;vertical-align:middle;">NÚCLEO {estado_txt}</span>{demo_badge}'
            f'</div>'
            f'<div style="font-size:0.78rem;color:#cbd5e1;margin-top:4px;">'
            f'U.L.T.R.O.N IA · Centro de Control Independiente · Sin Tarjeta Gráfica Requerida · Buin, Chile'
            f'</div></div>',
            unsafe_allow_html=True,
        )

        m1, m2, m3, m4 = st.columns(4)
        with m1:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">U.L.T.R.O.N IA · Módulos</div>'
                f'<div class="kpi-val">{datos["modulos"]}</div>'
                f'<div class="kpi-sub">Arquitectura Ligera</div></div>',
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">U.L.T.R.O.N IA · Comandos</div>'
                f'<div class="kpi-val-pos">{datos["tareas"]}</div>'
                f'<div class="kpi-sub">Sesión Actual</div></div>',
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">U.L.T.R.O.N IA · Precisión</div>'
                f'<div class="kpi-val" style="color:#38bdf8;">{datos["precision"]:.1f}%</div>'
                f'<div class="kpi-sub">Modo: {st.session_state.modo_ia}</div></div>',
                unsafe_allow_html=True,
            )
        with m4:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-title">U.L.T.R.O.N IA · Detalle</div>'
                f'<div class="kpi-val" style="color:#a78bfa;">{st.session_state.sensibilidad}%</div>'
                f'<div class="kpi-sub">{"Simulado" if st.session_state.modo_demo else "Sin carga externa"}</div></div>',
                unsafe_allow_html=True,
            )

        col_izq, col_der = st.columns([1.85, 1.05])
        with col_izq:
            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### 📈 U.L.T.R.O.N IA · TELEMETRÍA DEL NÚCLEO")
            st.line_chart(datos["serie"]["Carga Cognitiva (%)"], height=255)
            st.caption(f"U.L.T.R.O.N IA · Modo: {st.session_state.modo_ia} · Detalle: {st.session_state.sensibilidad}% · Estado: {estado_txt}")
            st.markdown("</div>", unsafe_allow_html=True)

        with col_der:
            st.markdown('<div class="card-panel">', unsafe_allow_html=True)
            st.markdown("#### ⚡ U.L.T.R.O.N IA · SUBSISTEMAS")
            st.markdown(
                f'<div class="mod-a"><div style="font-size:0.74rem;color:#34d399;font-weight:700;">{datos["m1_sub"]}</div>'
                f'<div style="font-size:0.86rem;color:#f8fafc;font-weight:700;">{datos["m1_txt"]}</div>'
                f'<div style="font-size:0.7rem;color:#a7f3d0;">{datos["m1_pie"]}</div></div>'
                f'<div class="mod-b"><div style="font-size:0.74rem;color:#c4b5fd;font-weight:700;">{datos["m2_sub"]}</div>'
                f'<div style="font-size:0.86rem;color:#f8fafc;font-weight:700;">{datos["m2_txt"]}</div>'
                f'<div style="font-size:0.7rem;color:#ddd6fe;">{datos["m2_pie"]}</div></div>',
                unsafe_allow_html=True,
            )
            st.markdown("**U.L.T.R.O.N IA · Subprocesos**")
            df_sub = pd.DataFrame(
                {
                    "Subproceso": datos["subprocesos"],
                    "Estado": ["Listo" if activo else "Espera" for _ in datos["subprocesos"]],
                }
            )
            st.dataframe(df_sub, hide_index=True, use_container_width=True, height=145)
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card-panel">', unsafe_allow_html=True)
        st.markdown("#### 🧩 U.L.T.R.O.N IA · MÓDULOS OPERATIVOS")
        with st.expander("U.L.T.R.O.N IA · Módulo de Diagnóstico y Reglas"):
            st.write("Reglas activas: sin pagos adelantados, sin terceros no verificados y control local desde Buin.")
        with st.expander("U.L.T.R.O.N IA · Módulo de Memoria y Notas"):
            st.session_state.notas_rapidas = st.text_area(
                "Notas rápidas de U.L.T.R.O.N IA",
                value=st.session_state.notas_rapidas,
                height=90,
            )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="card-panel">', unsafe_allow_html=True)
        st.markdown("#### 📋 U.L.T.R.O.N IA · BITÁCORA DE COMANDOS")
        if datos["logs"]:
            st.dataframe(pd.DataFrame(datos["logs"]), hide_index=True, use_container_width=True, height=180)
        else:
            st.caption("Sin comandos registrados todavía.")
        st.markdown("</div>", unsafe_allow_html=True)

        orden_cmd = st.chat_input('U.L.T.R.O.N IA · Consola: "Escribe una instrucción o nota..."')
        if orden_cmd:
            procesar_comando(orden_cmd)
            st.rerun()

    except Exception as exc:
        st.exception(exc)


if __name__ == "__main__":
    main()
