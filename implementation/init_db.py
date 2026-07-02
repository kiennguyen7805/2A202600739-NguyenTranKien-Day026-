import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(__file__), "lab.db")

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS students (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    cohort TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL
);

CREATE TABLE IF NOT EXISTS courses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    code TEXT UNIQUE NOT NULL,
    credits INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS enrollments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL,
    course_id INTEGER NOT NULL,
    grade TEXT,
    score REAL,
    FOREIGN KEY(student_id) REFERENCES students(id),
    FOREIGN KEY(course_id) REFERENCES courses(id)
);
"""

SEED_SQL = """
-- Seed students
INSERT OR IGNORE INTO students (id, name, cohort, email) VALUES 
(1, 'Alice Smith', 'A1', 'alice@example.com'),
(2, 'Bob Johnson', 'A1', 'bob@example.com'),
(3, 'Charlie Brown', 'B2', 'charlie@example.com'),
(4, 'David Miller', 'B2', 'david@example.com'),
(5, 'Eva Davis', 'A1', 'eva@example.com');

-- Seed courses
INSERT OR IGNORE INTO courses (id, title, code, credits) VALUES 
(1, 'Introduction to Computer Science', 'CS101', 4),
(2, 'Database Management Systems', 'CS202', 3),
(3, 'Software Engineering', 'CS303', 4);

-- Seed enrollments
INSERT OR IGNORE INTO enrollments (id, student_id, course_id, grade, score) VALUES 
(1, 1, 1, 'A', 95.0),
(2, 1, 2, 'B', 85.5),
(3, 2, 1, 'B', 88.0),
(4, 3, 2, 'A', 92.0),
(5, 4, 3, 'C', 72.0),
(6, 5, 1, 'A', 98.0),
(7, 5, 3, 'B', 89.0);
"""

def create_database():
    """Initializes the database schema and seed data."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.cursor()
        cursor.executescript(SCHEMA_SQL)
        cursor.executescript(SEED_SQL)
        conn.commit()
        print(f"Database successfully initialized at: {DB_PATH}")
        return DB_PATH
    finally:
        conn.close()

if __name__ == "__main__":
    create_database()
