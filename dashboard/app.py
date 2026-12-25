
from pathlib import Path
import json
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"
REPORTS = ROOT / "reports"

st.set_page_config(page_title="Zippto Night Owl | Decision Dashboard", page_icon="🌙", layout="wide")
st.markdown("""
<style>
.block-container {padding-top: 1.4rem; padding-bottom: 2rem;}
/* KPI cards: match the dark dashboard and keep every metric readable. */
[data-testid="stMetric"] {
    background: #1b202b !important;
    border: 1px solid #343b49 !important;
    padding: 14px 16px !important;
    border-radius: 12px !important;
    color: #f8fafc !important;
}
[data-testid="stMetricLabel"] {
    color: #cbd5e1 !important;
    font-weight: 600 !important;
}
[data-testid="stMetricLabel"] p,
[data-testid="stMetricValue"],
[data-testid="stMetricValue"] div {
    color: #f8fafc !important;
}
[data-testid="stMetricDelta"] {
    font-weight: 600 !important;
}
[data-testid="stMetric"] [data-testid="stMetricHelp"] {
    color: #cbd5e1 !important;
}
h1, h2, h3 {letter-spacing: -0.02em;}
.small-muted {color: #667085; font-size: 0.9rem;}
</style>
""", unsafe_allow_html=True)

@st.cache_data
def load_data():
    metrics = json.loads((DATA / "metrics.json").read_text())
    city = pd.read_csv(DATA / "city_net_gmv.csv")
    aov = pd.read_csv(DATA / "aov.csv")
    ontime = pd.read_csv(DATA / "on_time.csv")
    cm = pd.read_csv(DATA / "contribution_margin.csv")
    citycm = pd.read_csv(DATA / "city_night_cm.csv")
    refunds = pd.read_csv(DATA / "refund_rate.csv")
    exp = pd.read_csv(DATA / "experiment_summary.csv")
    answers = pd.read_csv(REPORTS / "answer_table.csv")
    return metrics, city, aov, ontime, cm, citycm, refunds, exp, answers

m, city, aov, ontime, cm, citycm, refunds, exp, answers = load_data()
st.title("🌙 Zippto Night Owl")
st.caption("Decision dashboard · Night delivery launched 28 September 2026 · All monetary values in INR")
st.markdown("A business-first view of demand, service quality, unit economics and the free-delivery experiment.")

audit = m["audit"]
night_cm = float(cm.loc[cm.period.eq("Night"), "cm_per_order"].iloc[0])
day_cm = float(cm.loc[cm.period.eq("Day"), "cm_per_order"].iloc[0])
night_aov = float(aov.loc[aov.period.eq("Night"), "aov"].iloc[0])
day_aov = float(aov.loc[aov.period.eq("Day"), "aov"].iloc[0])
night_ontime = float(ontime.loc[ontime.period.eq("Night"), "on_time_pct"].iloc[0])
day_ontime = float(ontime.loc[ontime.period.eq("Day"), "on_time_pct"].iloc[0])

c1,c2,c3,c4,c5 = st.columns(5)
c1.metric("Clean delivered orders", f'{audit["clean_delivered_orders"]:,}')
c2.metric("Night share", f'{m["night_share_pct"]:.2f}%')
c3.metric("Night contribution / order", f'₹{night_cm:,.2f}', delta=f'₹{night_cm-day_cm:,.2f} vs day', delta_color="inverse")
c4.metric("Night repeat rate", f'{m["night_repeat_rate_pct"]:.2f}%')
c5.metric("Experiment lift", f'{m["experiment"]["relative_lift_pct"]:.2f}%')

tab1,tab2,tab3,tab4,tab5 = st.tabs(["Executive overview","Unit economics","Experiment","Data quality","12 required answers"])

with tab1:
    st.subheader("Where the business is today")
    left,right = st.columns([1.1,1])
    with left:
        fig = px.bar(city.sort_values("net_gmv"), x="net_gmv", y="city_clean", orientation="h",
                     text_auto=".2s", title="Net GMV by city since launch",
                     labels={"net_gmv":"Net GMV (INR)","city_clean":"City"})
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    with right:
        aov_plot = aov.copy()
        fig = px.bar(aov_plot, x="period", y="aov", text_auto=".2f", title="Average order value",
                     labels={"aov":"AOV (INR)","period":"Period"})
        fig.update_layout(height=390, margin=dict(l=10,r=10,t=55,b=10))
        st.plotly_chart(fig, use_container_width=True)
    st.subheader("Night vs day service")
    service = ontime.merge(refunds[["period","refund_rate_pct"]], on="period")
    service.columns = ["Period","Orders","On-time %","Refund rate %"]
    st.dataframe(service.style.format({"On-time %":"{:.2f}%","Refund rate %":"{:.2f}%","Orders":"{:,.0f}"}), use_container_width=True, hide_index=True)
    st.info("Night deliveries are more likely to meet the promised time in this dataset, but night refunds are also higher. Protect service quality while addressing refund drivers.")

with tab2:
    st.subheader("Contribution margin after full night-store cost")
    fig = px.bar(cm, x="period", y="cm_per_order", color="period", text_auto=".2f",
                 title="Contribution margin per order",
                 labels={"cm_per_order":"Contribution margin / order (INR)","period":"Period"})
    fig.add_hline(y=0, line_dash="dash", line_color="gray")
    fig.update_layout(showlegend=False, height=360)
    st.plotly_chart(fig, use_container_width=True)
    st.metric("Night store fixed cost included", f'₹{audit["total_night_store_fixed_cost_inr"]:,.0f}',
              help=f'{audit["night_enabled_stores"]} enabled stores × {audit["calendar_nights_in_scope"]} calendar nights × ₹2,300. Includes zero-order store-nights.')
    st.subheader("Night contribution margin by city")
    fig = px.bar(citycm.sort_values("cm_per_order"), x="cm_per_order", y="city_clean", orientation="h",
                 text_auto=".2f", title="City-level night contribution margin per order",
                 labels={"cm_per_order":"CM / night order (INR)","city_clean":"City"})
    fig.add_vline(x=0, line_dash="dash", line_color="gray")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(citycm.rename(columns={"city_clean":"City","orders":"Night orders","variable_cm":"Variable contribution","fixed_cost":"Allocated fixed cost","cm_per_order":"CM / night order"}).style.format({"Variable contribution":"₹{:,.0f}","Allocated fixed cost":"₹{:,.0f}","CM / night order":"₹{:,.2f}"}), use_container_width=True, hide_index=True)
    st.warning("Night delivery is contribution-negative after store-night fixed costs. Hyderabad and Gurugram are the weakest cities; expansion should be gated by city/store-level economics.")

with tab3:
    st.subheader("Free-delivery experiment — intention-to-treat")
    e = m["experiment"]
    x1,x2,x3 = st.columns(3)
    x1.metric("Free delivery", f'{e["free_delivery_mean_orders_per_user"]:.4f}', "night orders / assigned user")
    x2.metric("Control", f'{e["control_mean_orders_per_user"]:.4f}', "night orders / assigned user")
    x3.metric("Relative lift", f'{e["relative_lift_pct"]:.2f}%', f'p = {e["welch_p_value"]:.2g}')
    st.write(f'Absolute difference: **{e["absolute_difference_orders_per_user"]:.4f}** night orders per assigned user. Approximate 95% CI: **[{e["approx_95ci_difference_low"]:.4f}, {e["approx_95ci_difference_high"]:.4f}]**.')
    st.write(f'Pre-period balance p-values — orders/user: {e["pre_period_balance"]["pre_orders"]["welch_p_value"]:.3f}; GMV/user: {e["pre_period_balance"]["pre_gmv"]["welch_p_value"]:.3f}.')
    st.write(f'Sample-ratio mismatch p-value: {e["sample_ratio_mismatch_chi2_p_value"]:.3f}.')
    group = pd.DataFrame(e["post_period_group_outcomes"])
    st.dataframe(group.style.format({"gmv":"₹{:,.0f}","discounts":"₹{:,.0f}","delivery_fees":"₹{:,.0f}","variable_cm":"₹{:,.0f}","variable_cm_per_assigned_user":"₹{:.2f}"}), use_container_width=True, hide_index=True)
    st.warning("The order lift is statistically significant, but free-delivery users generated lower observed variable contribution per assigned user. Do not scale the offer on order lift alone; evaluate incremental profit and set margin guardrails.")

with tab4:
    st.subheader("Cleaning and integrity checks")
    audit_df = pd.DataFrame([{"Check":k.replace("_"," ").title(),"Result":v} for k,v in audit.items()])
    st.dataframe(audit_df, use_container_width=True, hide_index=True)
    st.caption("Raw source rows are preserved in data/raw. Clean delivered orders and linked refunds are separate reproducible outputs.")

with tab5:
    st.subheader("Official 12-question answer table")
    st.dataframe(answers, use_container_width=True, hide_index=True)
    st.download_button("Download answer table (CSV)", answers.to_csv(index=False).encode("utf-8"),
                       file_name="zippto_night_owl_answers.csv", mime="text/csv")

st.divider()
st.caption("Method: all timestamps analysed in IST; night = 00:00–03:59; launch window starts 28 Sep 2026. See the notebook and reports for detailed definitions, assumptions and reproducibility.")
