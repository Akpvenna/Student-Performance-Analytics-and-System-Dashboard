import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import NumpyandPandas as m1
import SQLite_Database as m3

# PAGE CONFIGURATION & LAYOUT
st.set_page_config(page_title="Student Performance Analytics and Management System", layout="wide")
st.markdown(
    "<h1 style='font-size: 2.8rem; margin-bottom: 0;'>Student Performance Analytics and Management System</h1>",
    unsafe_allow_html=True
)
st.caption("StudentPerformanceFactors.csv")


# DATASET LOADING & PREPROCESSING (VIA MODULE 1)
try:
    raw_df = m1.load_dataset("StudentPerformanceFactors - StudentPerformanceFactors.csv")
    df_clean = m1.clean_missing_values(raw_df)
    df_clean = m1.add_engineered_columns(df_clean)
except FileNotFoundError:
    st.error("Dataset 'StudentPerformanceFactors.csv' not found.")
    st.stop()


# MODULE NAVIGATION TABS
tab_mod1, tab_mod2, tab_mod3 = st.tabs([
    "NumPy & Pandas Analysis",
    "Data Exploration & Visualization",
    "Database Programming & Management"
])


# MODULE 1: NUMPY & PANDAS ANALYSIS
with tab_mod1:
    st.header("Data Loading, Cleaning & NumPy Statistics")

    # 1. First 10 Student Records
    st.subheader("1. First 10 Student Records")
    st.dataframe(raw_df.head(10), use_container_width=True)

    # 2. Dataset Information & Missing Values
    col_info1, col_info2 = st.columns(2)
    with col_info1:
        st.subheader("2. Dataset Overview")
        st.write(f"**Rows:** {raw_df.shape[0]} | **Columns:** {raw_df.shape[1]}")
        dtype_df = m1.get_dataset_overview(raw_df, df_clean)
        st.dataframe(dtype_df, use_container_width=True)

    with col_info2:
        st.subheader("3. NumPy Statistical Summary")
        stats = m1.calculate_numpy_stats(df_clean)

        m1_col, m2_col, m3_col = st.columns(3)
        m1_col.metric("Mean Exam Score", f"{stats['mean_score']:.2f}")
        m2_col.metric("Median Exam Score", f"{stats['median_score']:.2f}")
        m3_col.metric("Std Dev Exam Score", f"{stats['std_score']:.2f}")

        m4_col, m5_col, m6_col = st.columns(3)
        m4_col.metric("Min Hours Studied", f"{stats['min_hours']} hrs")
        m5_col.metric("Max Hours Studied", f"{stats['max_hours']} hrs")
        m6_col.metric("Students Scoring > 80", stats["count_above_80"])

    # 3. Engineered Columns
    st.subheader("4. Engineered Features (Study_Efficiency & Performance_Category)")
    st.dataframe(
        df_clean[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10),
        use_container_width=True
    )


# MODULE 2: DATA EXPLORATION & VISUALIZATION
with tab_mod2:
    st.header("Data Exploration and Visualization")

    # --- SIDEBAR FILTERS ---
    st.sidebar.title("Dashboard Controls")
    st.sidebar.divider()

    gender_opts = sorted(df_clean["Gender"].unique())
    selected_gender_opt = st.sidebar.radio(
        "Gender:",
        options=["All"] + gender_opts,
        horizontal=True
    )
    selected_gender = gender_opts if selected_gender_opt == "All" else [selected_gender_opt]

    with st.sidebar.expander("Student Environment Filters", expanded=True):
        level_order = ["Low", "Medium", "High"]

        selected_parent = st.segmented_control(
            "Parental Involvement:",
            options=level_order,
            default=level_order,
            selection_mode="multi"
        )

        selected_resources = st.multiselect(
            "Access to Resources:",
            options=level_order,
            default=level_order
        )

        motivation_choice = st.selectbox(
            "Motivation Level:",
            options=["All"] + level_order
        )
        selected_motivation = level_order if motivation_choice == "All" else [motivation_choice]

    # Apply filters
    filtered_df = df_clean[
        (df_clean["Gender"].isin(selected_gender)) &
        (df_clean["Parental_Involvement"].isin(selected_parent)) &
        (df_clean["Access_to_Resources"].isin(selected_resources)) &
        (df_clean["Motivation_Level"].isin(selected_motivation))
    ]

    st.sidebar.divider()
    st.sidebar.metric("Active Filtered Records", f"{len(filtered_df)} / {len(df_clean)}")

    # --- 1. OVERALL STUDENT STATISTICS ---
    st.subheader("1. Overall Student Statistics")
    if not filtered_df.empty:
        k1, k2, k3, k4 = st.columns(4)
        k1.metric("Filtered Students", len(filtered_df))
        k2.metric("Average Exam Score", f"{filtered_df['Exam_Score'].mean():.2f}")
        k3.metric("Average Attendance", f"{filtered_df['Attendance'].mean():.2f}%")
        k4.metric("Average Study Hours", f"{filtered_df['Hours_Studied'].mean():.2f} hrs")
    else:
        st.warning("No records match the selected filters.")

    # --- 2. VISUALIZATIONS (MATPLOTLIB) ---
    if not filtered_df.empty:
        st.subheader("2. Visualizations")

        col_v1, col_v2 = st.columns(2)

        # Bar Chart: Average exam score based on gender
        with col_v1:
            st.markdown("**Bar Chart: Average Exam Score by Gender**")
            gender_avg = filtered_df.groupby("Gender")["Exam_Score"].mean()
            fig1, ax1 = plt.subplots(figsize=(6, 4))
            bars = ax1.bar(gender_avg.index, gender_avg.values, color=["#4A90E2", "#F5A623"], edgecolor="black")
            for bar in bars:
                h = bar.get_height()
                ax1.text(bar.get_x() + bar.get_width() / 2, h + 0.5, f"{h:.2f}", ha="center", va="bottom", fontweight="bold")
            ax1.set_title("Average Exam Score by Gender")
            ax1.set_xlabel("Gender")
            ax1.set_ylabel("Average Exam Score")
            ax1.set_ylim(0, max(gender_avg.values) + 10)
            ax1.grid(axis="y", linestyle="--", alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig1)
            plt.close(fig1)

        # Pie Chart: Distribution of student examination scores
        with col_v2:
            st.markdown("**Pie Chart: Distribution of Student Examination Scores**")
            cat_counts = filtered_df["Performance_Category"].value_counts()
            total_cat = cat_counts.sum()
            fig2, ax2 = plt.subplots(figsize=(6, 4))
            wedges, _ = ax2.pie(
                cat_counts.values,
                startangle=140,
                colors=["#50E3C2", "#4A90E2", "#E74C3C"],
                wedgeprops={"edgecolor": "white", "linewidth": 1.2}
            )
            legend_labels = [
                f"{name}: {val} ({val / total_cat * 100:.1f}%)"
                for name, val in zip(cat_counts.index, cat_counts.values)
            ]
            ax2.legend(wedges, legend_labels, title="Category", loc="center left", bbox_to_anchor=(0.95, 0.5))
            ax2.set_title("Distribution of Exam Score Categories")
            plt.tight_layout()
            st.pyplot(fig2)
            plt.close(fig2)

        col_v3, col_v4 = st.columns(2)

        # Histogram: Distribution of student examination scores
        with col_v3:
            st.markdown("**Histogram: Distribution of Student Examination Scores**")
            fig3, ax3 = plt.subplots(figsize=(6, 4))
            ax3.hist(filtered_df["Exam_Score"], bins=20, color="purple", edgecolor="black", alpha=0.75)
            ax3.set_title("Histogram of Exam Scores")
            ax3.set_xlabel("Exam Score")
            ax3.set_ylabel("Number of Students")
            ax3.grid(axis="y", linestyle="--", alpha=0.6)
            plt.tight_layout()
            st.pyplot(fig3)
            plt.close(fig3)

        # Scatter Plot: Relationship between hours studied and exam scores
        with col_v4:
            st.markdown("**Scatter Plot: Hours Studied vs Exam Score**")
            fig4, ax4 = plt.subplots(figsize=(6, 4))
            ax4.scatter(filtered_df["Hours_Studied"], filtered_df["Exam_Score"], color="#2E86C1", alpha=0.6, edgecolor="white")
            ax4.set_title("Hours Studied vs Exam Score")
            ax4.set_xlabel("Hours Studied")
            ax4.set_ylabel("Exam Score")
            ax4.grid(True, linestyle="--", alpha=0.5)
            plt.tight_layout()
            st.pyplot(fig4)
            plt.close(fig4)

        # --- 3. COMPARATIVE SUMMARY TABLE ---
        st.subheader("3. Comparative Summary: Average Exam Score by Parental Involvement")
        parent_summary = (
            filtered_df.groupby("Parental_Involvement")["Exam_Score"]
            .agg(Student_Count="count", Avg_Exam_Score="mean", Min_Score="min", Max_Score="max")
            .reset_index()
        )
        parent_summary["Avg_Exam_Score"] = parent_summary["Avg_Exam_Score"].round(2)
        st.dataframe(parent_summary, use_container_width=True)

        # --- 4. DOWNLOAD FILTERED RECORDS ---
        st.subheader("4. Download Filtered Student Records")
        csv_data = filtered_df.to_csv(index=False).encode("utf-8")
        st.download_button(
            label="Download Filtered Records as CSV",
            data=csv_data,
            file_name="filtered_student_records.csv",
            mime="text/csv"
        )


# MODULE 3: DATABASE PROGRAMMING & GUI
with tab_mod3:
    st.header("Student Records Management (SQLite)")

    # Initialize SQLite database and seed CSV data on first run
    m3.init_db(df_clean)

    # --- 1. SEARCH BY STUDENT ID ---
    st.subheader("1. Search Student by ID")
    search_id = st.number_input("Enter Student ID to Search:", min_value=1, step=1, key="search_id")
    if st.button("Search Student"):
        search_res = m3.search_student_by_id(search_id)
        if not search_res.empty:
            st.success(f"Record found for Student ID: {search_id}")
            st.dataframe(search_res, use_container_width=True)
        else:
            st.warning(f"No student found with Student ID: {search_id}")

    st.markdown("---")

    # 2. CRUD OPERATIONS (CREATE, UPDATE, DELETE)
    col_c, col_u, col_d = st.columns(3)

    # CREATE
    with col_c:
        st.subheader("2. Add Student (Create)")
        with st.form("create_student_form"):
            new_gender = st.selectbox("Gender", ["Male", "Female"])
            new_age = st.number_input("Age", min_value=10, max_value=100, value=18)
            new_hours = st.number_input("Hours Studied", min_value=0, max_value=100, value=20)
            new_att = st.number_input("Attendance (%)", min_value=0, max_value=100, value=85)
            new_score = st.number_input("Exam Score", min_value=0, max_value=100, value=75)
            create_btn = st.form_submit_button("Add Student")

            if create_btn:
                created_id = m3.insert_student(new_gender, new_age, new_hours, new_att, new_score)
                st.success(f"Student added successfully with Student ID: {created_id}")

    # UPDATE
    with col_u:
        st.subheader("3. Update Student (Update)")
        with st.form("update_student_form"):
            upd_id = st.number_input("Student ID to Update", min_value=1, step=1)
            upd_gender = st.selectbox("New Gender", ["Male", "Female"])
            upd_age = st.number_input("New Age", min_value=10, max_value=100, value=19)
            upd_hours = st.number_input("New Hours Studied", min_value=0, max_value=100, value=25)
            upd_att = st.number_input("New Attendance (%)", min_value=0, max_value=100, value=90)
            upd_score = st.number_input("New Exam Score", min_value=0, max_value=100, value=80)
            update_btn = st.form_submit_button("Update Student")

            if update_btn:
                if m3.update_student(upd_id, upd_gender, upd_age, upd_hours, upd_att, upd_score):
                    st.success(f"Student ID {upd_id} updated successfully!")
                else:
                    st.error(f"Student ID {upd_id} not found.")

    # DELETE
    with col_d:
        st.subheader("4. Delete Student (Delete)")
        with st.form("delete_student_form"):
            del_id = st.number_input("Student ID to Delete", min_value=1, step=1)
            delete_btn = st.form_submit_button("Delete Student")

            if delete_btn:
                if m3.delete_student(del_id):
                    st.success(f"Student ID {del_id} deleted successfully!")
                else:
                    st.error(f"Student ID {del_id} not found.")

    st.markdown("---")

    # 3. READ / DISPLAY UPDATED STUDENT RECORDS
    st.subheader("5. Student Records in SQLite Database (Latest First)")
    db_df = m3.fetch_all_students()
    st.write(f"**Total Records in Database:** {len(db_df)}")
    st.dataframe(db_df, use_container_width=True)
