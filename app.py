import streamlit as st
import numpy as np
import pandas as pd
import plotly.express as px


# --- Math Logic ---
# Calculates exact probabilities for combining different oversubscription rates
def poisson_binomial_pmf(probs):
    pmf = np.array([1.0])
    for p in probs:
        pmf_fail = pmf * (1 - p)
        pmf_succ = pmf * p
        # Shift success probabilities and add to failures
        pmf = np.pad(pmf_fail, (0, 1)) + np.pad(pmf_succ, (1, 0))
    return pmf


# --- UI Setup ---
st.set_page_config(page_title="Advanced IPO Simulator", layout="wide", page_icon="📈")
st.title("📈 Advanced IPO Allotment Simulator")
st.markdown("Calculate your exact allotment chances across multiple PAN accounts and different IPOs.")


# --- Tabs ---
tab1, tab2 = st.tabs(["Uniform Strategy (Single IPO)", "Custom Portfolio (Multiple IPOs)"])


with tab1:
    st.header("Single IPO Simulator")
    st.markdown("Best for calculating chances when applying from multiple accounts for one specific IPO.")
    
    col1, col2 = st.columns(2)
    with col1:
         sub_rate = st.number_input("Retail Oversubscription (e.g., 15.5 for 15.5x)", min_value=1.0, value=10.0, step=0.5)
    with col2:
         apps = st.number_input("Number of Applications (Different PANs)", min_value=1, max_value=500, value=10, step=1)
    
    p_success = 1.0 / sub_rate
    probs = [p_success] * int(apps)
    pmf = poisson_binomial_pmf(probs)
    
    prob_zero = pmf[0]
    prob_at_least_one = 1.0 - prob_zero
    
    st.divider()
    c1, c2, c3 = st.columns(3)
    c1.metric("Chance of At Least 1 Lot", f"{prob_at_least_one*100:.2f}%")
    c2.metric("Chance of Zero Lots", f"{prob_zero*100:.2f}%")
    c3.metric("Expected Total Lots", f"{sum(probs):.2f}")
    
    # Chart
    df_pmf = pd.DataFrame({"Exact Lots": range(len(pmf)), "Probability (%)": pmf * 100})
    fig = px.bar(df_pmf, x="Exact Lots", y="Probability (%)", title="Probability Distribution of Lots Won", text_auto='.2f', color_discrete_sequence=["#00CC96"])
    fig.update_layout(xaxis_title="Exact Number of Lots", yaxis_title="Probability (%)")
    st.plotly_chart(fig, use_container_width=True)


with tab2:
    st.header("Custom Pipeline Simulator")
    st.markdown("Type in the box below to add multiple different IPOs. The system will calculate the total probability of your entire pipeline.")
    
    # Interactive Data Table
    if "ipo_data" not in st.session_state:
        st.session_state.ipo_data = [
            {"IPO Name": "IPO Alpha", "Oversubscription (x)": 10.0, "Applications": 2},
            {"IPO Name": "IPO Beta", "Oversubscription (x)": 25.0, "Applications": 5},
            {"IPO Name": "IPO Gamma", "Oversubscription (x)": 4.5, "Applications": 1}
        ]
        
    edited_df = st.data_editor(pd.DataFrame(st.session_state.ipo_data), num_rows="dynamic", use_container_width=True)
    
    if len(edited_df) > 0:
        custom_probs = []
        for index, row in edited_df.iterrows():
            if pd.notna(row["Oversubscription (x)"]) and pd.notna(row["Applications"]) and row["Oversubscription (x)"] > 0:
                 p = min(1.0, 1.0 / float(row["Oversubscription (x)"]))
                 custom_probs.extend([p] * int(max(0, row["Applications"])))
        
        if custom_probs:
            pmf_c = poisson_binomial_pmf(custom_probs)
            prob_zero_c = pmf_c[0]
            prob_at_least_one_c = 1.0 - prob_zero_c
            
            st.divider()
            ca, cb, cc = st.columns(3)
            ca.metric("Chance of At Least 1 Lot", f"{prob_at_least_one_c*100:.2f}%")
            cb.metric("Chance of Zero Lots", f"{prob_zero_c*100:.2f}%")
            cc.metric("Expected Total Lots", f"{sum(custom_probs):.2f}")
            
            df_pmf_c = pd.DataFrame({"Exact Lots": range(len(pmf_c)), "Probability (%)": pmf_c * 100})
            # Limit the X-axis for readability if there are a massive amount of applications
            max_lots = min(len(pmf_c), int(sum(custom_probs)) + 10) 
            df_pmf_c = df_pmf_c.head(max_lots)
            
            fig_c = px.bar(df_pmf_c, x="Exact Lots", y="Probability (%)", title="Custom Pipeline: Probability Distribution", text_auto='.2f', color_discrete_sequence=["#EF553B"])
            st.plotly_chart(fig_c, use_container_width=True)

