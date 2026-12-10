# Viva & Evaluation Guide: Student Performance Analytics and Management System

This document explains everything implemented in the exam project from start to finish, including exact code snippets, all Streamlit dashboard components, and key viva talking points.

---

## 1. Overall Architecture & File Flow

The application is built as a single unified Streamlit app (`ete_app.py`) that imports two user-defined Python modules:
- **`NumpyandPandas.py` (Module 1)**: Loads and cleans the CSV dataset, computes NumPy statistics, and engineers new columns. Can also run standalone in the terminal via `if __name__ == "__main__":`.
- **`ete_app.py` (Main App + Module 2 & 3 GUI)**: Integrates all three modules into one interface using `st.tabs(...)`.
- **`SQLite_Database.py` (Module 3)**: Manages `student_performance.db` with parameterized SQLite queries (`?` placeholders) for seeding, searching, and CRUD operations.
- **`StudentPerformanceFactors - StudentPerformanceFactors.csv`**: Single source dataset (`6,607` rows × `20` columns).

```python
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import NumpyandPandas as m1
import SQLite_Database as m3
```

---

## 2. Step-by-Step Implementation & Code Snippets

### Module 1: Data Loading, Cleaning, NumPy & Feature Engineering (`NumpyandPandas.py`)

#### 1.1 Loading the Dataset & Inspecting Structure
- Reads `StudentPerformanceFactors - StudentPerformanceFactors.csv` using `pd.read_csv()`.
- Displays the first 10 records (`raw_df.head(10)`) and dataset metadata (`raw_df.info()`).

```python
def load_dataset(filepath="StudentPerformanceFactors - StudentPerformanceFactors.csv"):
    return pd.read_csv(filepath)
```

#### 1.2 Identifying & Handling Missing Values
- **Audit**: `Teacher_Quality` had `78` nulls, `Parental_Education_Level` had `90` nulls, and `Distance_from_Home` had `67` nulls.
- **Strategy**:
  - Numerical columns (`select_dtypes(include=["number"])`) → imputed with **median** (robust to outliers).
  - Categorical columns (`select_dtypes(include=["object"])`) → imputed with **mode** (`mode()[0]`, most frequent category).

```python
def clean_missing_values(df):
    df_clean = df.copy()
    num_cols = df_clean.select_dtypes(include=["number"]).columns
    cat_cols = df_clean.select_dtypes(include=["object"]).columns

    for col in num_cols:
        if df_clean[col].isnull().sum() > 0:
            df_clean[col] = df_clean[col].fillna(df_clean[col].median())

    for col in cat_cols:
        if df_clean[col].isnull().sum() > 0:
            df_clean[col] = df_clean[col].fillna(df_clean[col].mode()[0])

    return df_clean
```

#### 1.3 NumPy Statistical Calculations
- Extracts `Exam_Score` and `Hours_Studied` as NumPy arrays via `.to_numpy()`.
- Results on the dataset:
  - `Exam_Score` → Mean: `67.24`, Median: `67.0`, Std Dev: `3.89`
  - `Hours_Studied` → Min: `1`, Max: `44`
  - Students scoring above `80`: `43`

```python
def calculate_numpy_stats(df_clean):
    exam_scores = df_clean["Exam_Score"].to_numpy()
    hours_studied = df_clean["Hours_Studied"].to_numpy()

    return {
        "mean_score": round(float(np.mean(exam_scores)), 2),
        "median_score": round(float(np.median(exam_scores)), 2),
        "std_score": round(float(np.std(exam_scores)), 2),
        "min_hours": int(np.min(hours_studied)),
        "max_hours": int(np.max(hours_studied)),
        "count_above_80": int(np.sum(exam_scores > 80))
    }
```

#### 1.4 Feature Engineering (`Study_Efficiency` & `Performance_Category`)
- `Study_Efficiency`: Ratio of `Exam_Score / Hours_Studied` using `np.where` to guard against division by zero.
- `Performance_Category`: Vectorized classification using `np.select`:
  - `Excellent`: `Exam_Score >= 80`
  - `Good`: `60 <= Exam_Score < 80`
  - `Needs Improvement`: `Exam_Score < 60`

```python
def add_engineered_columns(df_clean):
    df_out = df_clean.copy()

    df_out["Study_Efficiency"] = np.where(
        df_out["Hours_Studied"] != 0,
        (df_out["Exam_Score"] / df_out["Hours_Studied"]).round(2),
        0
    )

    conditions = [
        df_out["Exam_Score"] >= 80,
        (df_out["Exam_Score"] >= 60) & (df_out["Exam_Score"] < 80),
        df_out["Exam_Score"] < 60
    ]
    choices = ["Excellent", "Good", "Needs Improvement"]
    df_out["Performance_Category"] = np.select(conditions, choices, default="Needs Improvement")

    return df_out
```

#### 1.5 Dual-Mode Execution (`if __name__ == "__main__":`)
- Allows `NumpyandPandas.py` to be **imported** into `ete_app.py` without running console prints, while still running standalone in the terminal via `python NumpyandPandas.py`.

---

### Module 2: Data Exploration & Visualization (`ete_app.py` — Tab 2)

#### 2.1 Interactive Sidebar Filters
- Four `st.sidebar.multiselect` widgets filter `df_clean` dynamically across `Gender`, `Parental_Involvement`, `Access_to_Resources`, and `Motivation_Level`.

```python
gender_opts = sorted(df_clean["Gender"].unique())
selected_gender = st.sidebar.multiselect("Select Gender:", options=gender_opts, default=gender_opts)

parent_opts = sorted(df_clean["Parental_Involvement"].unique())
selected_parent = st.sidebar.multiselect("Parental Involvement:", options=parent_opts, default=parent_opts)

resource_opts = sorted(df_clean["Access_to_Resources"].unique())
selected_resources = st.sidebar.multiselect("Access to Resources:", options=resource_opts, default=resource_opts)

motivation_opts = sorted(df_clean["Motivation_Level"].unique())
selected_motivation = st.sidebar.multiselect("Motivation Level:", options=motivation_opts, default=motivation_opts)

filtered_df = df_clean[
    (df_clean["Gender"].isin(selected_gender)) &
    (df_clean["Parental_Involvement"].isin(selected_parent)) &
    (df_clean["Access_to_Resources"].isin(selected_resources)) &
    (df_clean["Motivation_Level"].isin(selected_motivation))
]
```

#### 2.2 Overall Student Statistics (KPI Cards)
- Uses `st.columns(4)` and `.metric(...)` to show Filtered Students, Average Exam Score, Average Attendance, and Average Study Hours.

```python
k1, k2, k3, k4 = st.columns(4)
k1.metric("Filtered Students", len(filtered_df))
k2.metric("Average Exam Score", f"{filtered_df['Exam_Score'].mean():.2f}")
k3.metric("Average Attendance", f"{filtered_df['Attendance'].mean():.2f}%")
k4.metric("Average Study Hours", f"{filtered_df['Hours_Studied'].mean():.2f} hrs")
```

#### 2.3 Matplotlib Visualizations (2×2 Grid)
1. **Bar Chart** (`ax1.bar`): Average `Exam_Score` by `Gender`, with value labels placed above each bar.
2. **Pie Chart** (`ax2.pie`): Distribution of `Performance_Category`. Uses a side `ax2.legend(...)` with counts and percentages instead of inline slice labels so small adjacent slices (`Needs Improvement` ~1.0%, `Excellent` ~0.7%) never overlap.
3. **Histogram** (`ax3.hist`): Frequency distribution of `Exam_Score` (`bins=20`).
4. **Scatter Plot** (`ax4.scatter`): Relationship between `Hours_Studied` and `Exam_Score`.

```python
# Pie Chart with clean side legend (prevents label overlap)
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
```

#### 2.4 Comparative Summary Table & CSV Download
- Groups by `Parental_Involvement` using `.agg(Student_Count="count", Avg_Exam_Score="mean", Min_Score="min", Max_Score="max")`.
- Exports `filtered_df` via `st.download_button`.

```python
parent_summary = (
    filtered_df.groupby("Parental_Involvement")["Exam_Score"]
    .agg(Student_Count="count", Avg_Exam_Score="mean", Min_Score="min", Max_Score="max")
    .reset_index()
)
parent_summary["Avg_Exam_Score"] = parent_summary["Avg_Exam_Score"].round(2)
st.dataframe(parent_summary, use_container_width=True)

csv_data = filtered_df.to_csv(index=False).encode("utf-8")
st.download_button(
    label="Download Filtered Records as CSV",
    data=csv_data,
    file_name="filtered_student_records.csv",
    mime="text/csv"
)
```

---

### Module 3: SQLite Database Programming & GUI (`SQLite_Database.py` & `ete_app.py` — Tab 3)

#### 3.1 Database Schema & CSV Seeding (`init_db`)
- Creates `student_performance.db` with a `student` table.
- Uses `student_id INTEGER PRIMARY KEY AUTOINCREMENT` to generate a unique ID for each CSV row and newly added student.
- Checks `SELECT COUNT(*) FROM student` before seeding with `cur.executemany(...)` so Streamlit reruns do not duplicate the `6,607` initial rows.

```python
cur.execute("""
    CREATE TABLE IF NOT EXISTS student (
        student_id INTEGER PRIMARY KEY AUTOINCREMENT,
        gender TEXT,
        age INTEGER,
        hours_studied INTEGER,
        attendance INTEGER,
        parental_involvement TEXT,
        access_to_resources TEXT,
        motivation_level TEXT,
        exam_score INTEGER
    )
""")
```

#### 3.2 Parameterized CRUD & Search Operations
All SQL queries use `?` placeholders to prevent SQL injection and type errors:
- **Create (`insert_student`)**: `INSERT INTO student (...) VALUES (?, ?, ?, ?, ?, ?, ?, ?)` → returns `cur.lastrowid`.
- **Read (`fetch_all_students`)**: `SELECT * FROM student ORDER BY student_id DESC` → returns a Pandas DataFrame.
- **Search (`search_student_by_id`)**: `SELECT * FROM student WHERE student_id = ?`.
- **Update (`update_student`)**: `UPDATE student SET gender = ?, age = ?, hours_studied = ?, attendance = ?, exam_score = ? WHERE student_id = ?`.
- **Delete (`delete_student`)**: `DELETE FROM student WHERE student_id = ?`.

#### 3.3 Streamlit GUI Forms (Create, Update, Delete, Search, Read)
- **Search**: `st.number_input` + `st.button("Search Student")` displays the matching row in `st.dataframe`.
- **CRUD Forms**: Three `st.columns(3)` columns containing `st.form("create_student_form")`, `st.form("update_student_form")`, and `st.form("delete_student_form")` with `st.form_submit_button`.
- **Live Table**: Calls `m3.fetch_all_students()` at the bottom of Tab 3 so every Create, Update, or Delete immediately reflects in the displayed table.

---

## 3. Complete Dashboard Component Inventory (`ete_app.py`)

| Section | Streamlit Component | Purpose |
| :--- | :--- | :--- |
| **Page Setup** | `st.set_page_config`, `st.title`, `st.caption` | Sets wide layout and official app title |
| **Navigation** | `st.tabs` (`tab_mod1`, `tab_mod2`, `tab_mod3`) | Integrates all 3 modules into one unified app |
| **Module 1** | `st.dataframe`, `st.columns(2)`, `st.columns(3)`, `st.metric` | Displays first 10 rows, dtype/null audit, NumPy KPIs, engineered columns |
| **Module 2 Sidebar** | `st.sidebar.title`, `st.sidebar.multiselect` (×4) | Filters dataset by Gender, Parental Involvement, Resources, Motivation |
| **Module 2 KPIs** | `st.columns(4)`, `st.metric` | Displays Filtered Count, Avg Exam Score, Avg Attendance, Avg Study Hours |
| **Module 2 Charts** | `st.columns(2)` (×2), `st.pyplot` (×4) | Renders Bar, Pie, Histogram, and Scatter plots |
| **Module 2 Table & Export** | `st.dataframe`, `st.download_button` | Shows Parental Involvement summary and downloads filtered CSV |
| **Module 3 Search** | `st.number_input`, `st.button`, `st.dataframe` | Searches `student_performance.db` by `student_id` |
| **Module 3 CRUD** | `st.columns(3)`, `st.form`, `st.selectbox`, `st.number_input`, `st.form_submit_button` | Create, Update, and Delete student records in SQLite |
| **Module 3 Read** | `st.write`, `st.dataframe` | Displays total count and updated records from SQLite (latest first) |
| **Feedback Alerts** | `st.success`, `st.warning`, `st.error` | Shows validation, search, and CRUD status messages |

---

## 4. Quick Viva Questions & Answers

1. **Why did you use `median` for numerical and `mode` for categorical missing values?**
   - `median` is unaffected by extreme outliers, and `mode` preserves the most common category for text columns (`Teacher_Quality`, `Parental_Education_Level`, `Distance_from_Home`).
2. **Why did you use `np.where` and `np.select` instead of Python `for` loops?**
   - They are vectorized NumPy operations, making column creation much faster and cleaner on 6,607 rows.
3. **Why can't `.ipynb` files be imported directly?**
   - `.ipynb` files are JSON notebooks, not `.py` modules. Extracting Module 1 into `NumpyandPandas.py` allows clean `import NumpyandPandas as m1` in `ete_app.py`.
4. **How did you generate unique Student IDs and avoid duplicate CSV rows on Streamlit reruns?**
   - Used `student_id INTEGER PRIMARY KEY AUTOINCREMENT` in SQLite, and checked `SELECT COUNT(*) FROM student` in `init_db()` so CSV seeding only runs when the table is empty.
5. **Why use parameterized SQL queries (`?`) instead of f-strings?**
   - Parameterized queries prevent SQL injection and safely handle data types when binding user inputs from Streamlit forms.
6. **How did you fix the overlapping labels in the Pie Chart?**
   - Moved slice labels and percentages out of `ax2.pie(...)` into a side `ax2.legend(...)` with `bbox_to_anchor=(0.95, 0.5)`.
