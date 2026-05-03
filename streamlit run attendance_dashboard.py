import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt

st.set_page_config(page_title="Attendance Dashboard", layout="wide")

# Load data
df = pd.read_excel("In Class Attendance Monitoring Data.xlsx", header=None)
df.columns = ["First Name", "Surname", "Date", "KLA", "Year", "Period", "CT"]
df["Date"] = pd.to_datetime(df["Date"], errors="coerce")
df["Student"] = df["First Name"] + " " + df["Surname"]

# Sidebar navigation
page = st.sidebar.radio(
    "📌 Navigation",
    ["Overview Dashboard", "Student Analytics", "Teacher Analytics", "Heatmaps", "Raw Data"]
)

# Sidebar filters
st.sidebar.header("Filters")

selected_kla = st.sidebar.multiselect("KLA", sorted(df["KLA"].unique()), df["KLA"].unique())
selected_year = st.sidebar.multiselect("Year", sorted(df["Year"].unique()), df["Year"].unique())
selected_ct = st.sidebar.multiselect("Teacher (CT)", sorted(df["CT"].unique()), df["CT"].unique())
selected_dates = st.sidebar.date_input("Date Range", [df["Date"].min(), df["Date"].max()])

# Apply filters
filtered = df[
    (df["KLA"].isin(selected_kla)) &
    (df["Year"].isin(selected_year)) &
    (df["CT"].isin(selected_ct)) &
    (df["Date"].between(pd.to_datetime(selected_dates[0]), pd.to_datetime(selected_dates[1])))
]

# Student search
search_name = st.sidebar.text_input("🔍 Search Student")
if search_name:
    filtered = filtered[filtered["Student"].str.contains(search_name, case=False, na=False)]

# Export button
st.sidebar.download_button(
    label="⬇️ Download Filtered Data",
    data=filtered.to_csv(index=False),
    file_name="filtered_attendance.csv",
    mime="text/csv"
)

# -------------------------
# PAGE 1: OVERVIEW DASHBOARD
# -------------------------
if page == "Overview Dashboard":
    st.title("📊 Attendance Overview Dashboard")

    col1, col2 = st.columns(2)
    with col1:
        st.subheader("KLA Distribution")
        fig, ax = plt.subplots()
        filtered["KLA"].value_counts().plot(kind="bar", ax=ax)
        st.pyplot(fig)

    with col2:
        st.subheader("Year Distribution")
        fig, ax = plt.subplots()
        filtered["Year"].value_counts().plot(kind="bar", ax=ax)
        st.pyplot(fig)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("Period Distribution")
        fig, ax = plt.subplots()
        filtered["Period"].value_counts().plot(kind="bar", ax=ax)
        st.pyplot(fig)

    with col4:
        st.subheader("Teacher Distribution")
        fig, ax = plt.subplots()
        filtered["CT"].value_counts().plot(kind="bar", ax=ax)
        st.pyplot(fig)

    st.subheader("📈 Attendance Trend Over Time")
    trend = filtered.groupby("Date").size()
    fig, ax = plt.subplots()
    trend.plot(ax=ax)
    st.pyplot(fig)

# -------------------------
# PAGE 2: STUDENT ANALYTICS
# -------------------------
elif page == "Student Analytics":
    st.title("🧑‍🎓 Student Analytics")

    student_summary = filtered.groupby("Student").agg(
        total_records=("Student", "count"),
        unique_klas=("KLA", "nunique"),
        unique_days=("Date", "nunique"),
        most_common_kla=("KLA", lambda x: x.mode()[0] if not x.mode().empty else None),
        most_common_period=("Period", lambda x: x.mode()[0] if not x.mode().empty else None)
    )

    st.subheader("Student Summary Table")
    st.dataframe(student_summary)

    st.subheader("🏆 Top 10 Students by Attendance")
    st.dataframe(student_summary.sort_values("total_records", ascending=False).head(10))

# -------------------------
# PAGE 3: TEACHER ANALYTICS
# -------------------------
elif page == "Teacher Analytics":
    st.title("🧑‍🏫 Teacher Analytics")

    teacher_summary = filtered.groupby("CT").agg(
        total_records=("CT", "count"),
        unique_klas=("KLA", "nunique"),
        unique_years=("Year", "nunique")
    )

    st.subheader("Teacher Summary Table")
    st.dataframe(teacher_summary)

    st.subheader("🏆 Top 10 Teachers by Attendance Load")
    st.dataframe(teacher_summary.sort_values("total_records", ascending=False).head(10))

# -------------------------
# PAGE 4: HEATMAPS
# -------------------------
elif page == "Heatmaps":
    st.title("🌡️ Heatmaps")

    st.subheader("KLA × Year")
    pivot = pd.pivot_table(filtered, index="KLA", columns="Year", aggfunc="size", fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(pivot, annot=True, cmap="Blues", ax=ax)
    st.pyplot(fig)

    st.subheader("KLA × Period")
    pivot2 = pd.pivot_table(filtered, index="KLA", columns="Period", aggfunc="size", fill_value=0)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(pivot2, annot=True, cmap="Greens", ax=ax)
    st.pyplot(fig)

# -------------------------
# PAGE 5: RAW DATA
# -------------------------
elif page == "Raw Data":
    st.title("📄 Raw Filtered Data")
    st.dataframe(filtered)
