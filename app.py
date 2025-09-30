import numpy as np
import pandas as pd
import streamlit as st
from pathlib import Path
from statsmodels.stats.proportion import proportions_ztest
from scipy.stats import beta

st.set_page_config(page_title="A/B Test — Recommender", layout="wide")


DATA_DIR = Path(__file__).parent / "Notebook Teste A_B" / "datasets"

EVENTS_CSV       = DATA_DIR / "final_ab_events_upd_us.csv"
NEW_USERS_CSV    = DATA_DIR / "final_ab_new_users_upd_us.csv"
PARTICIPANTS_CSV = DATA_DIR / "final_ab_participants_upd_us.csv"


TEST_NAME   = "recommender_system_test"
DATE_START  = pd.Timestamp("2020-12-07")
DATE_STOP   = pd.Timestamp("2020-12-21")   
EVENTS_END  = pd.Timestamp("2021-01-01")   
REGION_FILT = "EU"                        
FUNNEL_STEPS = ["product_page", "product_cart", "purchase"]

@st.cache_data(show_spinner=True)
def load_and_prepare():
 
    events = pd.read_csv(EVENTS_CSV)
    users  = pd.read_csv(NEW_USERS_CSV)
    parts  = pd.read_csv(PARTICIPANTS_CSV)

 
    events["event_dt"]  = pd.to_datetime(events["event_dt"])
    users["first_date"] = pd.to_datetime(users["first_date"])

    
    parts = parts.query("ab_test == @TEST_NAME")[["user_id", "group"]]

    dup = parts.groupby("user_id")["group"].nunique()
    keep_users = dup[dup == 1].index
    parts = parts[parts["user_id"].isin(keep_users)]

    eligible = users.query("region == @REGION_FILT and @DATE_START <= first_date <= @DATE_STOP")[
        ["user_id", "first_date"]
    ]

    parts = parts.merge(eligible, on="user_id", how="inner")


    ev = events.merge(parts[["user_id", "group", "first_date"]], on="user_id", how="inner")
    ev = ev.query("event_name in @FUNNEL_STEPS and event_dt <= @EVENTS_END")

   
    ev = ev[ev["event_dt"] <= ev["first_date"] + pd.Timedelta(days=14)]

    
    participants = parts.groupby("group")["user_id"].nunique().rename("participants")

    ev["date"] = ev["event_dt"].dt.normalize()
    daily = ev.groupby(["date", "group"]).size().rename("n_events").reset_index()

    def uniq(df, step):
        return df.query("event_name == @step").groupby("group")["user_id"].nunique()

    u_page     = uniq(ev, "product_page")
    u_cart     = uniq(ev, "product_cart")
    u_purchase = uniq(ev, "purchase")

    funnel = pd.DataFrame({
        "participants": participants,
        "product_page": u_page,
        "product_cart": u_cart,
        "purchase":     u_purchase,
    }).fillna(0).astype(int)

    funnel["rate_page_over_participants"]     = funnel["product_page"] / funnel["participants"]
    funnel["rate_cart_over_participants"]     = funnel["product_cart"] / funnel["participants"]
    funnel["rate_purchase_over_participants"] = funnel["purchase"]     / funnel["participants"]

    funnel = funnel.reset_index()  
    return daily, funnel, parts, ev



st.title("Projeto Final Teste A/B")


try:
    daily, funnel, parts, ev = load_and_prepare()
except FileNotFoundError as e:
    st.error(f"Arquivo não encontrado: {e}\n\nAjuste DATA_DIR no topo do app.py.")
    st.stop()

col1, col2, col3 = st.columns(3)
nA = int(parts.loc[parts["group"]=="A","user_id"].nunique())
nB = int(parts.loc[parts["group"]=="B","user_id"].nunique())
col1.metric("Participantes A", nA)
col2.metric("Participantes B", nB)
col3.metric("Eventos (período)", int(ev.shape[0]))

st.divider()

st.subheader("Eventos por dia (A vs B)")
pivot = daily.pivot(index="date", columns="group", values="n_events").fillna(0)
st.line_chart(pivot, height=260)

st.divider()

st.subheader("Funil por grupo")
cols_show = [
    "participants", "product_page", "product_cart", "purchase",
    "rate_page_over_participants", "rate_cart_over_participants", "rate_purchase_over_participants"
]
st.dataframe(funnel[["group"] + cols_show].set_index("group"))

st.divider()

st.subheader("Z-test de proporções")
stage = st.selectbox("Etapa", FUNNEL_STEPS, index=0)

succA = int(funnel.loc[funnel["group"]=="A", stage].iloc[0])
succB = int(funnel.loc[funnel["group"]=="B", stage].iloc[0])
totA  = int(funnel.loc[funnel["group"]=="A", "participants"].iloc[0])
totB  = int(funnel.loc[funnel["group"]=="B", "participants"].iloc[0])

z, p = proportions_ztest([succA, succB], [totA, totB])
st.write(f"**A:** {succA}/{totA}  ({succA/totA:.1%})  |  **B:** {succB}/{totB}  ({succB/totB:.1%})")
st.write(f"**z = {z:.3f},  p = {p:.4f}**  →  {'Diferença significativa' if p < 0.05 else 'Sem diferença significativa'}")

st.caption("Base do teste: participantes do experimento; eventos únicos por usuário dentro de 14 dias do cadastro.")

st.divider()

st.subheader("Análise Bayesiana (Beta-Binomial)")
alpha0, beta0 = 1, 1 
postA = (alpha0 + succA, beta0 + totA - succA)
postB = (alpha0 + succB, beta0 + totB - succB)

samples = 50_000
sa = np.random.beta(*postA, size=samples)
sb = np.random.beta(*postB, size=samples)
prob_A_gt_B = float((sa > sb).mean())
st.write(f"**P(A > B) = {prob_A_gt_B:.1%}**")

st.divider()


st.subheader("Downloads")
csv_daily  = daily.to_csv(index=False).encode()
csv_funnel = funnel.to_csv(index=False).encode()
st.download_button("Baixar série diária (CSV)",  csv_daily,  file_name="daily_events_by_group.csv")
st.download_button("Baixar funil (CSV)",         csv_funnel, file_name="funnel_ab_participants.csv")

st.caption("© Projeto Final — Streamlit app")
