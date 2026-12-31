"""Editorial-style executive dashboard for Online Retail II Analytics."""

from pathlib import Path
import sys
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

PROJECT_ROOT = Path(__file__).resolve().parent.parent
MART_OUTPUT_PATH = PROJECT_ROOT / "data" / "processed" / "retail_mart.parquet"
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.analysis import (
    get_country_cancellation_impact,
    get_executive_kpis,
    get_monthly_revenue_trend,
    get_pareto_customers,
    get_pareto_products,
    get_rfm_summary,
    get_top_cancelled_products,
)


st.set_page_config(
    page_title="Online Retail II · Pareto, Cancelaciones y RFM",
    page_icon="🧾",
    layout="wide",
    initial_sidebar_state="collapsed",
)

EDITORIAL_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:opsz,wght@6..72,600;6..72,700&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif;
    color: #1A1D1A;
}

.stApp {
    background-color: #F7F6F2;
}

#MainMenu, footer, header[data-testid="stHeader"], [data-testid="stSidebarCollapsedControl"] {
    visibility: hidden;
    display: none;
}

.block-container {
    padding-top: 2.2rem;
    padding-bottom: 2.5rem;
    max-width: 1240px;
}

.eyebrow {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.74rem;
    letter-spacing: 0.12em;
    text-transform: uppercase;
    color: #5C615B;
    margin-bottom: 0.4rem;
}

.hero-title {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 2.65rem;
    font-weight: 700;
    line-height: 1.08;
    letter-spacing: -0.02em;
    color: #121512;
    margin: 0 0 0.6rem 0;
}

.hero-subtitle {
    font-size: 1rem;
    color: #4A4E49;
    max-width: 72ch;
    line-height: 1.5;
    margin-bottom: 1.4rem;
}

.kpi-card {
    background: #FFFFFF;
    border: 1px solid #E5E2DC;
    border-top: 2.5px solid #1A1D1A;
    border-radius: 10px;
    padding: 1.1rem 1.2rem;
    height: 100%;
}

.kpi-card.alert-top {
    border-top-color: #B4430B;
}

.kpi-card.green-top {
    border-top-color: #0E4B38;
}

.kpi-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.72rem;
    font-weight: 500;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #6B706A;
    margin-bottom: 0.4rem;
}

.kpi-value {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.95rem;
    font-weight: 700;
    line-height: 1.1;
    color: #121512;
    margin-bottom: 0.35rem;
}

.kpi-delta {
    font-size: 0.82rem;
    color: #5C615B;
}

.section-header {
    font-family: 'Newsreader', Georgia, serif;
    font-size: 1.55rem;
    font-weight: 700;
    color: #121512;
    margin-top: 1.6rem;
    margin-bottom: 0.25rem;
}

.section-caption {
    font-size: 0.92rem;
    color: #5C615B;
    margin-bottom: 1rem;
}

.insight-box {
    background: #FFFFFF;
    border: 1px solid #E5E2DC;
    border-left: 3.5px solid #0E4B38;
    border-radius: 8px;
    padding: 1rem 1.2rem;
    margin-bottom: 0.8rem;
}

.insight-box.alert {
    border-left-color: #B4430B;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 0.5rem;
    border-bottom: 1px solid #E5E2DC;
    margin-top: 1.4rem;
    margin-bottom: 0.8rem;
}

.stTabs [data-baseweb="tab"] {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.78rem;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: #5C615B;
    padding: 0.6rem 1rem;
    background: transparent;
}

.stTabs [aria-selected="true"] {
    color: #0E4B38 !important;
    border-bottom: 2.5px solid #0E4B38 !important;
    font-weight: 600;
}

.case-card {
    background: #FFFFFF;
    border: 1px solid #E5E2DC;
    border-left: 3.5px solid #0E4B38;
    border-radius: 8px;
    padding: 0.95rem 1.2rem;
    margin-bottom: 0.75rem;
}

.case-num {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.76rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    color: #0E4B38;
}
</style>
"""

st.markdown(EDITORIAL_CSS, unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load_dashboard_data() -> dict:
    """Load all pre-aggregated analytical datasets."""
    return {
        "kpis": get_executive_kpis(MART_OUTPUT_PATH),
        "pareto_customers": get_pareto_customers(MART_OUTPUT_PATH),
        "pareto_products": get_pareto_products(MART_OUTPUT_PATH),
        "monthly": get_monthly_revenue_trend(MART_OUTPUT_PATH),
        "countries": get_country_cancellation_impact(MART_OUTPUT_PATH),
        "cancelled_products": get_top_cancelled_products(MART_OUTPUT_PATH, top_n=10),
        "rfm_summary": get_rfm_summary(MART_OUTPUT_PATH),
    }


def format_gbp(value: float) -> str:
    """Format monetary values in GBP."""
    if value >= 1_000_000:
        return f"£{value / 1_000_000:.2f}M"
    if value >= 1_000:
        return f"£{value / 1_000:.1f}k"
    return f"£{value:,.0f}"


if not MART_OUTPUT_PATH.exists():
    st.error("No se encontró `data/processed/retail_mart.parquet`. Ejecuta `python -m src.build_mart`.")
    st.stop()

data = load_dashboard_data()
kpis = data["kpis"]
pareto_c = data["pareto_customers"]
pareto_p = data["pareto_products"]
monthly = data["monthly"]
countries = data["countries"]
cancelled_products = data["cancelled_products"]
rfm_summary = data["rfm_summary"]

top_c_pct = pareto_c["is_top_80"].mean() * 100
top_p_pct = pareto_p["is_top_80"].mean() * 100

# Hero header
st.markdown('<div class="eyebrow">UCI ONLINE RETAIL II · DUCKDB + STREAMLIT · 2009–2011</div>', unsafe_allow_html=True)
st.markdown('<h1 class="hero-title">Concentración de Ventas, Cancelaciones y Clientes</h1>', unsafe_allow_html=True)
st.markdown(
    '<p class="hero-subtitle">'
    'Análisis comercial sobre <strong>1,027,015</strong> registros limpios de venta y devolución (2009–2011, ya sin duplicados ni errores). '
    'Respondemos qué porcentaje de clientes y productos genera el 80% de los ingresos netos, '
    'cuánto dinero se pierde por cancelaciones y qué grupos de clientes conviene priorizar según su comportamiento de compra (RFM).'
    '</p>',
    unsafe_allow_html=True,
)

# KPI Row
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.markdown(
        f"""
        <div class="kpi-card green-top">
            <div class="kpi-label">Ingresos Netos</div>
            <div class="kpi-value">{format_gbp(kpis['net_revenue'])}</div>
            <div class="kpi-delta">Bruto: {format_gbp(kpis['gross_revenue'])} ({kpis['sales_invoices']:,} facturas)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c2:
    st.markdown(
        f"""
        <div class="kpi-card alert-top">
            <div class="kpi-label">Pérdida por Cancelaciones</div>
            <div class="kpi-value">{format_gbp(kpis['cancelled_revenue'])}</div>
            <div class="kpi-delta">{kpis['cancellation_rate_pct']:.2f}% del bruto ({kpis['cancelled_invoices']:,} notas C)</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c3:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">80% Ingresos · Clientes</div>
            <div class="kpi-value">{top_c_pct:.1f}%</div>
            <div class="kpi-delta">{int(pareto_c['is_top_80'].sum()):,} de {len(pareto_c):,} clientes con ID</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
with c4:
    st.markdown(
        f"""
        <div class="kpi-card">
            <div class="kpi-label">80% Ingresos · Productos</div>
            <div class="kpi-value">{top_p_pct:.1f}%</div>
            <div class="kpi-delta">{int(pareto_p['is_top_80'].sum()):,} de {len(pareto_p):,} productos activos</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

tab_pareto, tab_cancel, tab_rfm, tab_insights = st.tabs(
    ["Concentración 80/20", "Cancelaciones", "Grupos de Clientes (RFM)", "Conclusiones"]
)

with tab_pareto:
    st.markdown('<div class="section-header">Concentración 80/20 (Pareto) en Clientes y Productos</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Qué porcentaje de clientes y de productos explica el 80% de los ingresos netos del negocio.</div>',
        unsafe_allow_html=True,
    )

    col_p1, col_p2 = st.columns(2)

    with col_p1:
        fig_pc = go.Figure()
        fig_pc.add_trace(
            go.Scatter(
                x=pareto_c["cum_customers_pct"],
                y=pareto_c["cum_revenue_pct"],
                mode="lines",
                name="Clientes",
                line=dict(color="#0E4B38", width=3),
                fill="tozeroy",
                fillcolor="rgba(14, 75, 56, 0.08)",
            )
        )
        fig_pc.add_hline(y=80, line_dash="dot", line_color="#B4430B", annotation_text="80% ingresos")
        fig_pc.add_vline(
            x=top_c_pct,
            line_dash="dot",
            line_color="#B4430B",
            annotation_text=f"{top_c_pct:.1f}% clientes",
        )
        fig_pc.update_layout(
            title="Curva Pareto · Clientes",
            xaxis_title="% acumulado de clientes",
            yaxis_title="% acumulado de ingresos netos",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=45, b=20),
            height=380,
        )
        st.plotly_chart(fig_pc, width="stretch")

    with col_p2:
        fig_pp = go.Figure()
        fig_pp.add_trace(
            go.Scatter(
                x=pareto_p["cum_products_pct"],
                y=pareto_p["cum_revenue_pct"],
                mode="lines",
                name="Productos",
                line=dict(color="#1A1D1A", width=3),
                fill="tozeroy",
                fillcolor="rgba(26, 29, 26, 0.07)",
            )
        )
        fig_pp.add_hline(y=80, line_dash="dot", line_color="#B4430B", annotation_text="80% ingresos")
        fig_pp.add_vline(
            x=top_p_pct,
            line_dash="dot",
            line_color="#B4430B",
            annotation_text=f"{top_p_pct:.1f}% SKUs",
        )
        fig_pp.update_layout(
            title="Curva Pareto · Productos (SKUs)",
            xaxis_title="% acumulado de SKUs",
            yaxis_title="% acumulado de ingresos netos",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=45, b=20),
            height=380,
        )
        st.plotly_chart(fig_pp, width="stretch")

with tab_cancel:
    st.markdown('<div class="section-header">Impacto de Cancelaciones por Mes, País y Producto</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Dónde se concentra la pérdida de £1.46M en facturas anuladas (prefijo C).</div>',
        unsafe_allow_html=True,
    )

    col_c1, col_c2 = st.columns([1.2, 1])

    with col_c1:
        fig_m = go.Figure()
        fig_m.add_trace(
            go.Bar(
                x=monthly["invoice_month"],
                y=monthly["net_revenue"],
                name="Ingreso Neto (£)",
                marker_color="#0E4B38",
            )
        )
        fig_m.add_trace(
            go.Bar(
                x=monthly["invoice_month"],
                y=monthly["cancelled_revenue"],
                name="Cancelado (£)",
                marker_color="#B4430B",
            )
        )
        fig_m.update_layout(
            title="Evolución Mensual: Ingreso Neto vs. Cancelado",
            barmode="stack",
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
            margin=dict(l=20, r=20, t=55, b=20),
            height=370,
        )
        st.plotly_chart(fig_m, width="stretch")

    with col_c2:
        top_cancel_display = cancelled_products.copy()
        top_cancel_display["label"] = top_cancel_display["stock_code"] + " · " + top_cancel_display["description"].str.slice(0, 26)
        fig_cp = px.bar(
            top_cancel_display.sort_values("cancelled_revenue", ascending=True),
            x="cancelled_revenue",
            y="label",
            orientation="h",
            color="cancellation_rate_pct",
            color_continuous_scale=["#E7B89E", "#B4430B"],
            labels={"cancelled_revenue": "Monto Cancelado (£)", "label": "", "cancellation_rate_pct": "% Cancelado"},
            title="Top 10 Productos por Monto Cancelado",
        )
        fig_cp.update_traces(
            hovertemplate="<b>%{y}</b><br>Monto Cancelado: £%{x:,.2f}<br>% Cancelado: %{marker.color:.2f}%<extra></extra>"
        )
        fig_cp.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            margin=dict(l=20, r=20, t=45, b=20),
            height=370,
        )
        st.plotly_chart(fig_cp, width="stretch")

    country_es = {
        "United Kingdom": "Reino Unido",
        "EIRE": "Irlanda",
        "Netherlands": "Países Bajos",
        "Germany": "Alemania",
        "France": "Francia",
        "Australia": "Australia",
        "Switzerland": "Suiza",
        "Spain": "España",
        "Sweden": "Suecia",
        "Denmark": "Dinamarca",
        "Belgium": "Bélgica",
        "Norway": "Noruega",
        "Portugal": "Portugal",
        "Italy": "Italia",
        "Channel Islands": "Islas del Canal",
        "Finland": "Finlandia",
        "Japan": "Japón",
        "Cyprus": "Chipre",
        "Austria": "Austria",
        "Poland": "Polonia",
        "Unspecified": "Sin especificar",
    }
    countries_display = countries.copy()
    countries_display["country"] = countries_display["country"].replace(country_es)

    with st.expander("Ver desglose por país (mercados con ≥ £20k brutos)"):
        st.dataframe(
            countries_display.rename(
                columns={
                    "country": "País",
                    "customers_count": "Clientes",
                    "sales_invoices": "Facturas",
                    "gross_revenue": "Ingreso Bruto (£)",
                    "cancelled_revenue": "Cancelado (£)",
                    "net_revenue": "Ingreso Neto (£)",
                    "cancellation_rate_pct": "% Cancelado",
                }
            ).style.format(
                {
                    "Clientes": "{:,}",
                    "Facturas": "{:,}",
                    "Ingreso Bruto (£)": "£{:,.2f}",
                    "Cancelado (£)": "£{:,.2f}",
                    "Ingreso Neto (£)": "£{:,.2f}",
                    "% Cancelado": "{:.2f}%",
                }
            ),
            width="stretch",
            hide_index=True,
        )

with tab_rfm:
    st.markdown('<div class="section-header">Segmentación de Clientes (RFM)</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Agrupamos a los clientes identificados en puntajes del 1 al 5 según tres criterios de compra:</div>',
        unsafe_allow_html=True,
    )
    rfm_d1, rfm_d2, rfm_d3 = st.columns(3)
    with rfm_d1:
        st.markdown(
            """
            <div class="insight-box">
                <strong>R · Recencia</strong><br>
                ¿Hace cuántos días fue su última compra? (Menor cantidad de días = mayor puntaje).
            </div>
            """,
            unsafe_allow_html=True,
        )
    with rfm_d2:
        st.markdown(
            """
            <div class="insight-box">
                <strong>F · Frecuencia</strong><br>
                ¿Cuántas facturas distintas ha comprado en el período analizado?
            </div>
            """,
            unsafe_allow_html=True,
        )
    with rfm_d3:
        st.markdown(
            """
            <div class="insight-box">
                <strong>M · Valor Monetario</strong><br>
                ¿Cuánto dinero ha gastado en total en productos del catálogo?
            </div>
            """,
            unsafe_allow_html=True,
        )

    segment_es = {
        "Champions": "Campeones",
        "Loyal Customers": "Clientes Leales",
        "Potential Loyalists": "Leales Potenciales",
        "New Customers": "Clientes Nuevos",
        "Need Attention": "Requieren Atención",
        "At Risk": "En Riesgo",
        "Cant Lose Them": "No Podemos Perderlos",
        "Hibernating": "Hibernando",
    }
    rfm_display = rfm_summary.copy()
    rfm_display["segment"] = rfm_display["segment"].replace(segment_es)

    col_r1, col_r2 = st.columns([1.1, 1])

    with col_r1:
        fig_rfm = px.bar(
            rfm_display.sort_values("revenue_pct", ascending=True),
            x="revenue_pct",
            y="segment",
            orientation="h",
            text="revenue_pct",
            color="segment",
            color_discrete_map={
                "Campeones": "#0E4B38",
                "Clientes Leales": "#2D6A56",
                "Leales Potenciales": "#5E8B7B",
                "Clientes Nuevos": "#8FB3A5",
                "Requieren Atención": "#C49A6C",
                "En Riesgo": "#C86432",
                "No Podemos Perderlos": "#B4430B",
                "Hibernando": "#9A9E98",
            },
            labels={"revenue_pct": "% del Ingreso", "segment": ""},
            title="Participación de Ingresos por Segmento RFM",
        )
        fig_rfm.update_traces(texttemplate="%{text:.1f}%", textposition="outside", showlegend=False)
        fig_rfm.update_layout(
            plot_bgcolor="#FFFFFF",
            paper_bgcolor="#FFFFFF",
            xaxis_range=[0, 82],
            margin=dict(l=20, r=40, t=45, b=20),
            height=370,
        )
        st.plotly_chart(fig_rfm, width="stretch")

    with col_r2:
        st.dataframe(
            rfm_display[
                [
                    "segment",
                    "customers_count",
                    "customers_pct",
                    "revenue_pct",
                    "median_recency",
                    "median_frequency",
                    "median_monetary",
                ]
            ].rename(
                columns={
                    "segment": "Segmento",
                    "customers_count": "Clientes",
                    "customers_pct": "% Clientes",
                    "revenue_pct": "% Ingreso",
                    "median_recency": "Recencia Med. (d)",
                    "median_frequency": "Frecuencia Med.",
                    "median_monetary": "Gasto Med. (£)",
                }
            ).style.format(
                {
                    "Clientes": "{:,}",
                    "% Clientes": "{:.1f}%",
                    "% Ingreso": "{:.1f}%",
                    "Recencia Med. (d)": "{:.0f}",
                    "Frecuencia Med.": "{:.0f}",
                    "Gasto Med. (£)": "£{:,.0f}",
                }
            ),
            width="stretch",
            hide_index=True,
            height=370,
        )

with tab_insights:
    sections = [
        ("1. Contexto", "Online Retail II recoge dos años de transacciones de una distribuidora online británica con clientes mayoristas y minoristas en más de 40 países."),
        ("2. Pregunta de negocio", "¿Qué porcentaje de clientes y productos concentra el 80% de los ingresos netos, cuánto dinero se pierde por cancelaciones y cómo priorizar la cartera con RFM?"),
        ("3. Datos", "1,027,015 registros limpios de venta y devolución (2009–2011) consolidados desde el libro Excel de UCI, deduplicados en DuckDB y validados con pytest."),
        ("4. Análisis", "Se eliminaron 34,335 duplicados del solapamiento entre hojas, se separaron productos de catálogo de cargos operativos (POST, DOT, AMAZONFEE) y se calcularon curvas Pareto 80/20, tasa de cancelación y puntajes RFM por quintiles."),
        ("5. Hallazgos", "(1) El 23.7% de los clientes y el 22.1% de los productos concentran el 80% del ingreso neto. (2) Se pierden £1.46M (7.15% del bruto) en cancelaciones, con £245.9k concentrados en solo 2 productos. (3) Los Campeones (22.8%) aportan el 68.7% del ingreso, mientras 1,495 clientes En Riesgo / No Podemos Perderlos (£2.06M) llevan >330 días sin comprar."),
        ("6. Recomendación", "Proteger el 68.7% de la facturación con condiciones mayoristas y reposición prioritaria para los 1,332 clientes Campeones; lanzar una campaña de reactivación con incentivos por volumen para los 267 clientes de alto valor inactivos (No Podemos Perderlos, £1.00M históricos); e incorporar validación previa en pedidos de volumen inusual para frenar cancelaciones masivas."),
        ("7. Aprendizajes", "Sin eliminar el solapamiento entre hojas del Excel ni separar cargos administrativos (POST, DOT, AMAZONFEE) de productos reales, el catálogo y las métricas Pareto se distorsionan por completo."),
    ]
    for title, body in sections:
        st.markdown(
            f"""
            <div class="case-card">
                <div class="case-num">{title}</div>
                <div style="margin-top:0.35rem; color:#2D312C; line-height:1.5;">{body}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

st.markdown(
    '<div style="margin-top:1.5rem; padding-top:0.8rem; border-top:1px solid #E5E2DC; '
    'display:flex; justify-content:space-between; font-family:JetBrains Mono, monospace; '
    'font-size:0.74rem; color:#6B706A;">'
    '<span>Fuente: Online Retail II (UCI ML Repository) · Datos reales 2009–2011</span>'
    '<span>Pipeline: DuckDB + pandas + pytest · 1,027,015 registros sanitizados</span>'
    "</div>",
    unsafe_allow_html=True,
)
