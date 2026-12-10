# Student Performance Analytics and Management System

An integrated interactive **Streamlit** application built using **NumPy**, **Pandas**, **Matplotlib**, and **SQLite** to analyze student academic performance, explore factors influencing examination scores, and manage student records via CRUD database operations.

---

## Tech Stack
- **Python 3**
- **NumPy** – Statistical calculations and vectorized feature engineering
- **Pandas** – Data loading, missing value handling, grouping, and filtering
- **Matplotlib** – Interactive data visualizations (Bar, Pie, Histogram, Scatter)
- **SQLite (`sqlite3`)** – Local relational database (`student_performance.db`) with parameterized SQL queries
- **Streamlit** – Unified multi-tab web dashboard and CRUD GUI

---

## Project Structure
```text
├── ete_app.py                                                # Main integrated Streamlit application
├── NumpyandPandas.py                                         # Module 1: Data cleaning, NumPy stats & feature engineering
├── SQLite_Database.py                                        # Module 3: SQLite schema, CSV seeding & CRUD operations
├── StudentPerformanceFactors - StudentPerformanceFactors.csv # Source dataset
├── requirements.txt                                          # Python dependencies for deployment
└── README.md                                                 # Project documentation
```

---

## Application Modules

### Module 1: NumPy & Pandas Analysis (`NumpyandPandas.py`)
- Loads the CSV dataset and displays the first 10 student records and dataset info.
- Identifies and imputes missing values (median for numerical columns, mode for categorical columns).
- Computes NumPy statistics:
  - Mean, median, and standard deviation of `Exam_Score`
  - Minimum and maximum of `Hours_Studied`
  - Count of students scoring above 80
- Engineers new columns:
  - `Study_Efficiency` (`Exam_Score / Hours_Studied`)
  - `Performance_Category` (`Excellent`, `Good`, `Needs Improvement`)

### Module 2: Data Exploration & Visualization (`ete_app.py`)
- Displays overall KPIs: Filtered Students, Average Exam Score, Average Attendance, and Average Study Hours.
- Sidebar filters for **Gender**, **Parental Involvement**, **Access to Resources**, and **Motivation Level**.
- Matplotlib visualizations:
  - **Bar Chart**: Average Exam Score by Gender
  - **Pie Chart**: Distribution of Exam Score Categories
  - **Histogram**: Distribution of Exam Scores
  - **Scatter Plot**: Hours Studied vs Exam Score
- Comparative summary table of average exam scores by Parental Involvement.
- CSV export button to download filtered student records.

### Module 3: Database Programming & GUI (`SQLite_Database.py`)
- Creates `student_performance.db` with a `student` table (`student_id` auto-incremented primary key) and seeds records from the CSV file.
- Parameterized SQLite CRUD operations via Streamlit GUI:
  - **Create**: Add a new student record (`gender`, `age`, `hours_studied`, `attendance`, `exam_score`)
  - **Read**: Display student records retrieved from SQLite
  - **Update**: Modify student details by `Student ID`
  - **Delete**: Remove a student record by `Student ID`
  - **Search**: Retrieve student details by `Student ID`

---

## How to Run Locally

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run Module 1 standalone (optional):**
   ```bash
   python NumpyandPandas.py
   ```

3. **Launch the Streamlit application:**
   ```bash
   streamlit run ete_app.py
   ```

---

## Deployment
Deploy on **Streamlit Community Cloud** by connecting this GitHub repository and setting the main file path to `ete_app.py`.
