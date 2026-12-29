import streamlit as st
import pandas as pd


def render_modulo_trading_visual(
    usd_clp_rate: float = 980.0,
    aporte_extra_clp: float = 20000.0,
    rastrillo_usd: float = 19.34,
):
    st.subheader("💰 Radar de Crecimiento: USD & CLP")

    aporte_extra_usd = aporte_extra_clp / max(usd_clp_rate, 1.0)
    total_nuevo_usd = rastrillo_usd + aporte_extra_usd

    # Posiciones base tras rastrillo + nuevo reparto (41% VOO / 28% AMD / 31% BTC)
    posiciones = [
        {"Activo": "VOO", "Costo_USD": 20.64 + total_nuevo_usd * 0.41, "Actual_USD": 20.64 + total_nuevo_usd * 0.41},
        {"Activo": "AMD", "Costo_USD": 6.84 + total_nuevo_usd * 0.28, "Actual_USD": 6.84 + total_nuevo_usd * 0.28},
        {"Activo": "BTC (Bot)", "Costo_USD": total_nuevo_usd * 0.31, "Actual_USD": total_nuevo_usd * 0.31},
        {"Activo": "O", "Costo_USD": 12.11, "Actual_USD": 11.77},
        {"Activo": "LLY", "Costo_USD": 8.68, "Actual_USD": 8.20},
        {"Activo": "MU", "Costo_USD": 4.16, "Actual_USD": 3.13},
        {"Activo": "PLTR", "Costo_USD": 3.03, "Actual_USD": 3.00},
    ]

    df = pd.DataFrame(posiciones)
    df["PnL_USD"] = df["Actual_USD"] - df["Costo_USD"]
    df["PnL_Pct"] = (df["PnL_USD"] / df["Costo_USD"].replace(0, 1)) * 100
    df["Actual_CLP"] = df["Actual_USD"] * usd_clp_rate
    df["PnL_CLP"] = df["PnL_USD"] * usd_clp_rate
    df["Estado"] = df["PnL_USD"].apply(
        lambda x: "🟢 Creciendo" if x > 0.01 else ("🔴 Cayendo" if x < -0.01 else "⚪ Estable")
    )

    total_costo_usd = df["Costo_USD"].sum()
    total_actual_usd = df["Actual_USD"].sum()
    pnl_total_usd = total_actual_usd - total_costo_usd
    pnl_total_pct = (pnl_total_usd / max(total_costo_usd, 1)) * 100

    c1, c2, c3 = st.columns(3)
    c1.metric(
        "Cartera Total (USD)",
        f"${total_actual_usd:,.2f}",
        f"{pnl_total_usd:+,.2f} ({pnl_total_pct:+.2f}%)",
    )
    c2.metric(
        "Cartera Total (CLP)",
        f"${total_actual_usd * usd_clp_rate:,.0f}",
        f"{pnl_total_usd * usd_clp_rate:+,.0f} CLP",
    )
    c3.metric(
        "Capital Nuevo Asignado",
        f"${total_nuevo_usd:,.2f} USD",
        f"~${total_nuevo_usd * usd_clp_rate:,.0f} CLP",
    )

    st.dataframe(
        df[["Activo", "Estado", "Actual_USD", "Actual_CLP", "PnL_USD", "PnL_CLP", "PnL_Pct"]].style.format({
            "Actual_USD": "${:,.2f}",
            "Actual_CLP": "${:,.0f}",
            "PnL_USD": "${:+,.2f}",
            "PnL_CLP": "${:+,.0f}",
            "PnL_Pct": "{:+.2f}%",
        }),
        use_container_width=True,
        hide_index=True,
    )

    st.bar_chart(df.set_index("Activo")["PnL_CLP"])
