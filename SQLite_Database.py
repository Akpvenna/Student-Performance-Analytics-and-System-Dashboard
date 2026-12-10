import sqlite3
import pandas as pd

DB_NAME = "student_performance.db"


# Function to create a connection to the SQLite database
def get_connection(db_name=DB_NAME):
    return sqlite3.connect(db_name)


# Function to create the student table and seed records from CSV if empty
def init_db(df_clean, db_name=DB_NAME):
    conn = get_connection(db_name)
    cur = conn.cursor()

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

    cur.execute("SELECT COUNT(*) FROM student")
    row_count = cur.fetchone()[0]

    if row_count == 0:
        records = []
        for _, row in df_clean.iterrows():
            records.append((
                str(row["Gender"]),
                18,
                int(row["Hours_Studied"]),
                int(row["Attendance"]),
                str(row["Parental_Involvement"]),
                str(row["Access_to_Resources"]),
                str(row["Motivation_Level"]),
                int(row["Exam_Score"])
            ))

        cur.executemany(
            """
            INSERT INTO student (
                gender, age, hours_studied, attendance,
                parental_involvement, access_to_resources, motivation_level, exam_score
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            records
        )
        conn.commit()

    conn.close()


# CREATE: Insert a new student record using parameterized SQL
def insert_student(gender, age, hours_studied, attendance, exam_score, db_name=DB_NAME):
    conn = get_connection(db_name)
    cur = conn.cursor()
    query = """
        INSERT INTO student (
            gender, age, hours_studied, attendance,
            parental_involvement, access_to_resources, motivation_level, exam_score
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """
    cur.execute(query, (gender, int(age), int(hours_studied), int(attendance), "Medium", "Medium", "Medium", int(exam_score)))
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id


# READ: Retrieve all student records from SQLite
def fetch_all_students(db_name=DB_NAME):
    conn = get_connection(db_name)
    cur = conn.cursor()
    cur.execute("SELECT * FROM student ORDER BY student_id DESC")
    rows = cur.fetchall()
    cols = [desc[0] for desc in cur.description]
    conn.close()
    return pd.DataFrame(rows, columns=cols)


# SEARCH: Retrieve a single student record by Student ID
def search_student_by_id(student_id, db_name=DB_NAME):
    conn = get_connection(db_name)
    cur = conn.cursor()
    cur.execute("SELECT * FROM student WHERE student_id = ?", (int(student_id),))
    rows = cur.fetchall()
    cols = [desc[0] for desc in cur.description]
    conn.close()
    return pd.DataFrame(rows, columns=cols)


# UPDATE: Modify student details using Student ID
def update_student(student_id, gender, age, hours_studied, attendance, exam_score, db_name=DB_NAME):
    conn = get_connection(db_name)
    cur = conn.cursor()
    query = """
        UPDATE student
        SET gender = ?, age = ?, hours_studied = ?, attendance = ?, exam_score = ?
        WHERE student_id = ?
    """
    cur.execute(query, (gender, int(age), int(hours_studied), int(attendance), int(exam_score), int(student_id)))
    conn.commit()
    updated = cur.rowcount > 0
    conn.close()
    return updated


# DELETE: Delete a student record using Student ID
def delete_student(student_id, db_name=DB_NAME):
    conn = get_connection(db_name)
    cur = conn.cursor()
    cur.execute("DELETE FROM student WHERE student_id = ?", (int(student_id),))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted
