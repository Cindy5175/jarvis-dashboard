from trading_ultron import render_modulo_trading_visual

# ... dentro de la sección o pestaña que elijas:
render_modulo_trading_visual(
    usd_clp_rate=980.0,
    aporte_extra_clp=20000.0,
    rastrillo_usd=19.34,
)
# --- BLOQUE PLATAFORMA PAPER TRADING (PEGAR AL FINAL) ---
from datetime import datetime
import pandas as pd
import streamlit as st


def render_plataforma_trading_ultron(
    usd_clp_rate: float = 980.0,
    aporte_extra_clp: float = 20000.0,
    rastrillo_usd: float = 19.34,
) -> None:
    if "pt_caja_usd" not in st.session_state:
        st.session_state.pt_caja_usd = round(rastrillo_usd + (aporte_extra_clp / max(usd_clp_rate, 1.0)), 2)
    if "pt_posiciones" not in st.session_state:
        st.session_state.pt_posiciones = {
            "BTC": {"cantidad": 0.0, "costo_usd": 0.0},
            "VOO": {"cantidad": 20.64 / 677.15, "costo_usd": 20.64},
            "AMD": {"cantidad": 6.84 / 120.00, "costo_usd": 6.84},
        }
    if "pt_historial" not in st.session_state:
        st.session_state.pt_historial = []

    st.divider()
    st.subheader("Plataforma Paper Trading (USD & CLP)")

    c1, c2, c3 = st.columns(3)
    precio_btc = c1.number_input("BTC (USD)", value=48425.0, step=100.0, key="pt_p_btc")
    precio_voo = c2.number_input("VOO (USD)", value=677.15, step=1.0, key="pt_p_voo")
    precio_amd = c3.number_input("AMD (USD)", value=120.00, step=1.0, key="pt_p_amd")
    precios = {"BTC": precio_btc, "VOO": precio_voo, "AMD": precio_amd}

    col_ord, col_res = st.columns([1, 2])
    with col_ord:
        activo = st.selectbox("Activo", ["BTC", "VOO", "AMD"], key="pt_activo")
        accion = st.radio("Acción", ["COMPRAR", "VENDER"], horizontal=True, key="pt_accion")
        monto = st.number_input("Monto (USD)", min_value=1.0, max_value=500.0, value=12.19, step=1.0, key="pt_monto")
        fee_pct = st.number_input("Comisión (%)", min_value=0.0, max_value=2.0, value=0.1, step=0.05, key="pt_fee")

        if st.button("Ejecutar orden", type="primary", use_container_width=True, key="pt_btn_exec"):
            precio_ref = precios[activo]
            fee_usd = monto * (fee_pct / 100.0)
            if accion == "COMPRAR":
                if st.session_state.pt_caja_usd >= monto:
                    neto = monto - fee_usd
                    st.session_state.pt_caja_usd -= monto
                    st.session_state.pt_posiciones[activo]["cantidad"] += neto / precio_ref
                    st.session_state.pt_posiciones[activo]["costo_usd"] += neto
                    st.session_state.pt_historial.insert(
                        0,
                        {
                            "Hora": datetime.now().strftime("%H:%M:%S"),
                            "Tipo": "COMPRA",
                            "Activo": activo,
                            "Monto_USD": round(monto, 2),
                            "Precio_USD": precio_ref,
                        },
                    )
                    st.rerun()
                else:
                    st.error("Sin saldo suficiente en caja.")
            else:
                pos = st.session_state.pt_posiciones[activo]
                valor_pos = pos["cantidad"] * precio_ref
                if valor_pos >= monto and pos["cantidad"] > 0:
                    frac = monto / valor_pos
                    pos["cantidad"] -= pos["cantidad"] * frac
                    pos["costo_usd"] -= pos["costo_usd"] * frac
                    st.session_state.pt_caja_usd += monto - fee_usd
                    st.session_state.pt_historial.insert(
                        0,
                        {
                            "Hora": datetime.now().strftime("%H:%M:%S"),
                            "Tipo": "VENTA",
                            "Activo": activo,
                            "Monto_USD": round(monto, 2),
                            "Precio_USD": precio_ref,
                        },
                    )
                    st.rerun()
                else:
                    st.error("Posición insuficiente para vender.")

    with col_res:
        valor_activos = sum(st.session_state.pt_posiciones[k]["cantidad"] * precios[k] for k in precios)
        costo_activos = sum(st.session_state.pt_posiciones[k]["costo_usd"] for k in precios)
        pnl_usd = valor_activos - costo_activos
        total_usd = st.session_state.pt_caja_usd + valor_activos

        m1, m2, m3 = st.columns(3)
        m1.metric("Total (USD)", f"${total_usd:,.2f}", f"{pnl_usd:+,.2f}")
        m2.metric("Total (CLP)", f"${total_usd * usd_clp_rate:,.0f}", f"{pnl_usd * usd_clp_rate:+,.0f} CLP")
        m3.metric("Caja (USD)", f"${st.session_state.pt_caja_usd:,.2f}")

        filas = []
        for k, d in st.session_state.pt_posiciones.items():
            val = d["cantidad"] * precios[k]
            pnl = val - d["costo_usd"]
            filas.append(
                {
                    "Activo": k,
                    "Estado": "🟢 Sube" if pnl > 0.01 else ("🔴 Baja" if pnl < -0.01 else "⚪ Igual"),
                    "Valor_USD": val,
                    "Valor_CLP": val * usd_clp_rate,
                    "PnL_CLP": pnl * usd_clp_rate,
                }
            )
        df = pd.DataFrame(filas)
        st.dataframe(
            df.style.format({"Valor_USD": "${:,.2f}", "Valor_CLP": "${:,.0f}", "PnL_CLP": "${:+,.0f}"}),
            use_container_width=True,
            hide_index=True,
        )

    if st.session_state.pt_historial:
        st.dataframe(pd.DataFrame(st.session_state.pt_historial), use_container_width=True, hide_index=True)


if __name__ == "__main__":
    render_plataforma_trading_ultron()
