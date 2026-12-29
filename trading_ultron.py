from datetime import datetime
import pandas as pd
import streamlit as st


def _init_paper_state(rastrillo_usd: float, aporte_extra_usd: float) -> None:
    if "pt_caja_usd" not in st.session_state:
        st.session_state.pt_caja_usd = round(rastrillo_usd + aporte_extra_usd, 2)
    if "pt_posiciones" not in st.session_state:
        st.session_state.pt_posiciones = {
            "BTC": {"cantidad": 0.0, "costo_usd": 0.0},
            "VOO": {"cantidad": 20.64 / 677.15, "costo_usd": 20.64},
            "AMD": {"cantidad": 6.84 / 120.00, "costo_usd": 6.84},
        }
    if "pt_historial" not in st.session_state:
        st.session_state.pt_historial = []


def render_modulo_trading_visual(
    usd_clp_rate: float = 980.0,
    aporte_extra_clp: float = 20000.0,
    rastrillo_usd: float = 19.34,
) -> None:
    aporte_extra_usd = aporte_extra_clp / max(usd_clp_rate, 1.0)
    total_nuevo_usd = rastrillo_usd + aporte_extra_usd
    _init_paper_state(rastrillo_usd, aporte_extra_usd)

    st.subheader("Radar de Crecimiento y Plataforma Paper Trading (USD & CLP)")

    posiciones_radar = [
        {"Activo": "VOO", "Costo_USD": 20.64 + total_nuevo_usd * 0.41, "Actual_USD": 20.64 + total_nuevo_usd * 0.41},
        {"Activo": "AMD", "Costo_USD": 6.84 + total_nuevo_usd * 0.28, "Actual_USD": 6.84 + total_nuevo_usd * 0.28},
        {"Activo": "BTC (Bot)", "Costo_USD": total_nuevo_usd * 0.31, "Actual_USD": total_nuevo_usd * 0.31},
        {"Activo": "O", "Costo_USD": 12.11, "Actual_USD": 11.77},
        {"Activo": "LLY", "Costo_USD": 8.68, "Actual_USD": 8.20},
        {"Activo": "MU", "Costo_USD": 4.16, "Actual_USD": 3.13},
        {"Activo": "PLTR", "Costo_USD": 3.03, "Actual_USD": 3.00},
    ]

    df_radar = pd.DataFrame(posiciones_radar)
    df_radar["PnL_USD"] = df_radar["Actual_USD"] - df_radar["Costo_USD"]
    df_radar["PnL_Pct"] = (df_radar["PnL_USD"] / df_radar["Costo_USD"].replace(0, 1)) * 100
    df_radar["Actual_CLP"] = df_radar["Actual_USD"] * usd_clp_rate
    df_radar["PnL_CLP"] = df_radar["PnL_USD"] * usd_clp_rate
    df_radar["Estado"] = df_radar["PnL_USD"].apply(
        lambda x: "Creciendo" if x > 0.01 else ("Cayendo" if x < -0.01 else "Estable")
    )

    total_actual_usd = df_radar["Actual_USD"].sum()
    total_pnl_usd = df_radar["PnL_USD"].sum()

    c1, c2, c3 = st.columns(3)
    c1.metric("Cartera Radar (USD)", f"${total_actual_usd:,.2f}", f"{total_pnl_usd:+,.2f}")
    c2.metric("Cartera Radar (CLP)", f"${total_actual_usd * usd_clp_rate:,.0f}", f"{total_pnl_usd * usd_clp_rate:+,.0f} CLP")
    c3.metric("Caja Nueva Asignada", f"${total_nuevo_usd:,.2f} USD", f"~${total_nuevo_usd * usd_clp_rate:,.0f} CLP")

    st.dataframe(
        df_radar[["Activo", "Estado", "Actual_USD", "Actual_CLP", "PnL_USD", "PnL_CLP", "PnL_Pct"]].style.format(
            {
                "Actual_USD": "${:,.2f}",
                "Actual_CLP": "${:,.0f}",
                "PnL_USD": "${:+,.2f}",
                "PnL_CLP": "${:+,.0f}",
                "PnL_Pct": "{:+.2f}%",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )
    st.bar_chart(df_radar.set_index("Activo")["PnL_CLP"])

    st.divider()
    st.subheader("Simulador de Órdenes (Paper Trading)")

    p1, p2, p3 = st.columns(3)
    precio_btc = p1.number_input("Precio BTC (USD)", value=48425.0, step=100.0, key="pt_btc")
    precio_voo = p2.number_input("Precio VOO (USD)", value=677.15, step=1.0, key="pt_voo")
    precio_amd = p3.number_input("Precio AMD (USD)", value=120.00, step=1.0, key="pt_amd")
    precios = {"BTC": precio_btc, "VOO": precio_voo, "AMD": precio_amd}

    col_ord, col_pos = st.columns([1, 2])
    with col_ord:
        activo = st.selectbox("Activo", ["BTC", "VOO", "AMD"], key="pt_activo")
        accion = st.radio("Acción", ["COMPRAR", "VENDER"], horizontal=True, key="pt_accion")
        monto = st.number_input("Monto (USD)", min_value=1.0, max_value=500.0, value=12.19, step=1.0, key="pt_monto")
        fee_pct = st.number_input("Comisión (%)", min_value=0.0, max_value=2.0, value=0.1, step=0.05, key="pt_fee")

        if st.button("Ejecutar orden", type="primary", use_container_width=True, key="pt_exec"):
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
                    st.error("Saldo insuficiente en caja.")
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

    with col_pos:
        st.caption(
            f"Caja disponible: **${st.session_state.pt_caja_usd:,.2f} USD** "
            f"(~${st.session_state.pt_caja_usd * usd_clp_rate:,.0f} CLP)"
        )
        filas = []
        for ticker, data in st.session_state.pt_posiciones.items():
            val_usd = data["cantidad"] * precios[ticker]
            pnl_usd = val_usd - data["costo_usd"]
            filas.append(
                {
                    "Activo": ticker,
                    "Cantidad": round(data["cantidad"], 6),
                    "Valor_USD": val_usd,
                    "Valor_CLP": val_usd * usd_clp_rate,
                    "PnL_USD": pnl_usd,
                }
            )
        st.dataframe(
            pd.DataFrame(filas).style.format(
                {
                    "Valor_USD": "${:,.2f}",
                    "Valor_CLP": "${:,.0f}",
                    "PnL_USD": "${:+,.2f}",
                }
            ),
            use_container_width=True,
            hide_index=True,
        )

    if st.session_state.pt_historial:
        st.dataframe(pd.DataFrame(st.session_state.pt_historial), use_container_width=True, hide_index=True)
