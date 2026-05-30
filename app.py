# Import libraries
import streamlit as st
import pandas as pd
import altair as alt

# Set the page title, icon, and layout
st.set_page_config(
    page_title="Patient Medication Adherence Explorer",
    page_icon="💊",
    layout="wide"
)

# 
@st.cache_data
def load_data():
    return pd.read_csv("patient_adherence_dataset.csv")

df = load_data()

st.title("💊 Patient Medication Adherence Explorer")

st.write(
    """
    This app explores a patient adherence dataset containing demographic, medication,
    healthcare-access, and health-status variables. The goal is to help users identify
    how adherence patterns change across patient groups and numeric ranges.
    """
)

# Preview of the dataset
st.header("1. Dataset Preview")
st.dataframe(df, use_container_width=True)

# Interactive Date Exploration
st.header("2. Interactive Data Exploration")
st.write("Use the controls below to filter the dataset and compare adherence across groups.")

col1, col2, col3 = st.columns(3)

# Sort the dataset by the medication types (selectbox)
with col1:
    medication_options = ["All"] + sorted(df["Medication_Type"].dropna().unique().tolist())
    selected_medication = st.selectbox(
        "Filter by medication type",
        medication_options,
        help="Choose one medication category, or select All to view the full dataset."
    )

# Filter by age range (slider)
with col2:
    age_min, age_max = int(df["Age"].min()), int(df["Age"].max())
    selected_age_range = st.slider(
        "Filter by age range",
        min_value=age_min,
        max_value=age_max,
        value=(age_min, age_max),
        help="Only patients within this age range will be included."
    )

# Decide whether to display only adherent patients (checkbox)
with col3:
    show_only_adherent = st.checkbox(
        "Show only adherent patients",
        help="When checked, the table and charts only include patients marked as adherent."
    )

# Make a copy of the dataset as filtered_df to apply the results
filtered_df = df.copy()

# When specific medications (not all) are selected, the result will be stored to filtered_df
if selected_medication != "All":
    filtered_df = filtered_df[filtered_df["Medication_Type"] == selected_medication]

# Store the age slider result to filtered_df
filtered_df = filtered_df[
    (filtered_df["Age"] >= selected_age_range[0]) &
    (filtered_df["Age"] <= selected_age_range[1])
]

# Store the adherence checkboxed result to filtered_df
if show_only_adherent:
    filtered_df = filtered_df[filtered_df["Adherence"] == 1]

# Display the filtered dataset with number of filtered rows
st.subheader("Filtered Dataset")
st.write(f"Showing **{len(filtered_df):,}** of **{len(df):,}** rows.")
st.dataframe(filtered_df, use_container_width=True)

# Summary statistics and visual insights
st.header("3. Summary Statistics and Visual Insights")

# Error message if number of the rows = 0
if len(filtered_df) == 0:
    st.warning("No rows match the current filters. Try expanding the age range or changing the medication filter.")

# Calculate the adherence rate, mean age, and insurance coverage rate
else:
    metric_col1, metric_col2, metric_col3 = st.columns(3)

    adherence_rate = filtered_df["Adherence"].mean() * 100
    avg_age = filtered_df["Age"].mean()
    coverage_rate = filtered_df["Insurance_Coverage"].mean() *100

    metric_col1.metric("Adherence Rate", f"{adherence_rate:.1f}%")
    metric_col2.metric("Average Age", f"{avg_age:.1f}")
    metric_col3.metric("Insurance Coverage Rate", f"{coverage_rate:.1f} mg")

# Display adherence rate by med type
    st.subheader("Adherence Rate by Medication Type")
    med_summary = (
        filtered_df.groupby("Medication_Type", as_index=False)["Adherence"]
        .mean()
        .rename(columns={"Adherence": "Adherence_Rate"})
    )
    med_summary["Adherence_Rate"] = med_summary["Adherence_Rate"] * 100

# Draw a bar chart of the med adherence rate, by medication type
    medication_chart = (
        alt.Chart(med_summary)
        .mark_bar()
        .encode(
            x=alt.X("Medication_Type:N", title="Medication Type"),
            y=alt.Y("Adherence_Rate:Q", title="Adherence Rate (%)"),
            tooltip=["Medication_Type", alt.Tooltip("Adherence_Rate:Q", format=".1f")]
        )
        .properties(height=350)
    )
    st.altair_chart(medication_chart, use_container_width=True)

# Draw a bar chart of age distribution
    st.subheader("Age Distribution")
    age_chart = (
        alt.Chart(filtered_df)
        .mark_bar()
        .encode(
            x=alt.X("Age:Q", bin=alt.Bin(maxbins=25), title="Age"),
            y=alt.Y("count():Q", title="Number of Patients"),
            tooltip=["count()"]
        )
        .properties(height=350)
    )
    st.altair_chart(age_chart, use_container_width=True)

# Display the summary of the filtered table
    with st.expander("Show numeric summary table"):
        st.write(filtered_df.describe())

# Key insights from the app
st.header("4. Key Insight")
st.write(
    """
    The filters make it easier to compare adherence rates across medication types,
    age groups, and adherence status. After filtering, the summary metrics and charts automatically
    update so users can quickly understand the selected patient group.
    """
)
