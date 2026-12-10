import pandas as pd
import numpy as np


# Function to load the student performance CSV dataset
def load_dataset(filepath="StudentPerformanceFactors - StudentPerformanceFactors.csv"):
    return pd.read_csv(filepath)


# Function to identify and handle missing values (median for numeric, mode for categorical)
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


# Function to build dataset overview table (dtypes and missing value counts)
def get_dataset_overview(raw_df, clean_df):
    return pd.DataFrame({
        "Column": raw_df.columns,
        "Data Type": raw_df.dtypes.astype(str).values,
        "Missing (Before)": raw_df.isnull().sum().values,
        "Missing (After)": clean_df[raw_df.columns].isnull().sum().values
    })


# Function to compute NumPy statistics for Exam_Score and Hours_Studied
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


# Function to create Study_Efficiency and Performance_Category columns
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


def main():
    print("STUDENT PERFORMANCE NUMPY & PANDAS ANALYSIS")
    
    raw_df = load_dataset()
    print("\n1. First 10 Student Records:")
    print(raw_df.head(10).to_string(index=False))

    print("\n2. Dataset Information:")
    raw_df.info()

    df_clean = clean_missing_values(raw_df)
    print("\n3. Missing Values (Before vs After):")
    print(get_dataset_overview(raw_df, df_clean).to_string(index=False))

    stats = calculate_numpy_stats(df_clean)
    print("\n4. NumPy Statistical Analysis:")
    print(f"Exam_Score -> Mean: {stats['mean_score']} | Median: {stats['median_score']} | Std Dev: {stats['std_score']}")
    print(f"Hours_Studied -> Min: {stats['min_hours']} | Max: {stats['max_hours']}")
    print(f"Students scoring above 80: {stats['count_above_80']}")

    df_final = add_engineered_columns(df_clean)
    print("\n5. Engineered Columns (First 10 Rows):")
    print(df_final[["Hours_Studied", "Exam_Score", "Study_Efficiency", "Performance_Category"]].head(10).to_string(index=False))


if __name__ == "__main__":
    main()
