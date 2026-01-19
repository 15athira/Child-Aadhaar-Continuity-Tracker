import streamlit as st
import pandas as pd

# --------------------------------------------------
# Page configuration
# --------------------------------------------------
st.set_page_config(
    page_title="Child Aadhaar Continuity Tracker – Kerala",
    layout="wide"
)

st.title("🧒 Child Aadhaar Continuity Tracker – Kerala Pilot")

# --------------------------------------------------
# Load CSVs
# --------------------------------------------------
@st.cache_data
def load_csv(path):
    return pd.read_csv(path)

current_df = load_csv("kerala_current_status.csv")

simulation_files = {
    "80% Compliance": "kerala_simulation_80.csv",
    "60% Compliance": "kerala_simulation_60.csv",
    "40% Compliance": "kerala_simulation_40.csv",
}

# --------------------------------------------------
# Risk color styling (UPDATED API)
# --------------------------------------------------
def risk_style(val):
    if val == "High Risk":
        return "background-color:#b71c1c;color:white;font-weight:bold"
    elif val == "Medium Risk":
        return "background-color:#f9a825;color:black;font-weight:bold"
    else:
        return "background-color:#2e7d32;color:white;font-weight:bold"

# --------------------------------------------------
# Sidebar controls
# --------------------------------------------------
st.sidebar.header("Dashboard Controls")

view_mode = st.sidebar.radio(
    "Select View",
    ["Current Status", "Simulation"]
)

# ==================================================
# FUNCTION: DISTRICT CHECKBOX FILTER
# ==================================================
def district_checkbox_filter(df, key_prefix):
    st.markdown("### Filter by District")

    all_districts = sorted(df["District"].unique())

    select_all = st.checkbox(
        "Select All Districts",
        value=True,
        key=f"{key_prefix}_all"
    )

    selected = []

    if select_all:
        selected = all_districts
    else:
        for d in all_districts:
            if st.checkbox(d, value=True, key=f"{key_prefix}_{d}"):
                selected.append(d)

    return df[df["District"].isin(selected)]

# ==================================================
# FUNCTION: UIDAI RECOMMENDATIONS
# ==================================================
def uidai_recommendations(df):
    high = (df["Risk_Level"] == "High Risk").sum()
    medium = (df["Risk_Level"] == "Medium Risk").sum()

    st.subheader("🏛️ UIDAI Recommended Actions")

    if high > 0:
        st.error(
            "🔴 **Immediate Intervention Required**\n\n"
            "- Deploy **mobile biometric update vans** to high-risk districts\n"
            "- Conduct **school-based Aadhaar biometric camps**\n"
            "- Prioritize districts for **Aadhaar authentication monitoring**\n"
            "- Coordinate with **Education & Health departments**"
        )

    elif medium > 0:
        st.warning(
            "🟡 **Preventive Action Recommended**\n\n"
            "- Schedule **periodic biometric update drives**\n"
            "- Send **SMS/School notifications** to parents\n"
            "- Monitor districts monthly for risk escalation"
        )

    else:
        st.success(
            "🟢 **No Immediate Action Required**\n\n"
            "- Maintain routine monitoring\n"
            "- Continue awareness programs\n"
            "- Re-evaluate with next data update"
        )

# ==================================================
# CURRENT STATUS VIEW
# ==================================================
if view_mode == "Current Status":

    st.subheader("📊 Current Aadhaar Continuity Status (Kerala)")

    filtered_df = district_checkbox_filter(current_df, "current")

    # KPI cards
    col1, col2, col3 = st.columns(3)
    col1.metric("High Risk Districts", (filtered_df["Risk_Level"] == "High Risk").sum())
    col2.metric("Medium Risk Districts", (filtered_df["Risk_Level"] == "Medium Risk").sum())
    col3.metric("Low Risk Districts", (filtered_df["Risk_Level"] == "Low Risk").sum())

    # Styled table
    st.dataframe(
        filtered_df.style.map(risk_style, subset=["Risk_Level"]),
        width="stretch"
    )

    if filtered_df["Gap_Percentage"].sum() == 0:
        st.success("✅ All selected districts show **0% biometric continuity gap**.")

    # Coverage chart
    st.subheader("Children Enrolled vs Biometric Updates")

    coverage_df = filtered_df.set_index("District")[
        ["Children_Enrolled", "Effective_Biometric_Updates"]
    ]

    st.bar_chart(coverage_df)

    # UIDAI recommendation
    uidai_recommendations(filtered_df)

# ==================================================
# SIMULATION VIEW
# ==================================================
else:
    st.subheader("🧪 Biometric Compliance Stress Simulation")

    scenario = st.selectbox(
        "Select Compliance Scenario",
        list(simulation_files.keys())
    )

    sim_df = load_csv(simulation_files[scenario])

    filtered_df = district_checkbox_filter(sim_df, "sim")

    # KPI cards
    col1, col2, col3 = st.columns(3)
    col1.metric("High Risk Districts", (filtered_df["Risk_Level"] == "High Risk").sum())
    col2.metric("Medium Risk Districts", (filtered_df["Risk_Level"] == "Medium Risk").sum())
    col3.metric("Low Risk Districts", (filtered_df["Risk_Level"] == "Low Risk").sum())

    # Styled table
    st.dataframe(
        filtered_df.style.map(risk_style, subset=["Risk_Level"]),
        width="stretch"
    )

    # Gap chart
    st.subheader("Gap Percentage by District (Simulated)")
    st.bar_chart(
        filtered_df.set_index("District")[["Gap_Percentage"]]
    )

    # UIDAI recommendation
    uidai_recommendations(filtered_df)

# --------------------------------------------------
# Footer
# --------------------------------------------------
st.markdown("---")
st.caption(
    "UIDAI Data Hackathon 2026 | Kerala Pilot | Child Aadhaar Continuity Tracker"
)
