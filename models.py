import sqlite3
from datetime import datetime
import json

DB_PATH = "attendance_v3.db"

def get_db_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    return conn

def ensure_column(cursor, table, column, col_type):
    cursor.execute(f"PRAGMA table_info({table})")
    columns = [row[1] for row in cursor.fetchall()]
    if column not in columns:
        print(f"Adding column {column} to {table}")
        cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Students Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            reg_no TEXT UNIQUE,
            email TEXT UNIQUE,
            section TEXT,
            department TEXT,
            year TEXT,
            face_embedding TEXT,
            rfid_id TEXT UNIQUE,
            password_hash TEXT,
            photo_path TEXT
        )
    ''')
    ensure_column(cursor, "students", "photo_path", "TEXT")
    
    # Enrollments Table (linking students to multiple sections/subjects)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS enrollments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            section_id INTEGER,
            UNIQUE(student_id, section_id),
            FOREIGN KEY (student_id) REFERENCES students (id),
            FOREIGN KEY (section_id) REFERENCES sections (id)
        )
    ''')
    
    # Faculty Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS faculty (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            email TEXT UNIQUE,
            rfid_id TEXT UNIQUE,
            password_hash TEXT
        )
    ''')
    ensure_column(cursor, "faculty", "rfid_id", "TEXT")
    
    # Departments Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE
        )
    ''')

    # Sections Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sections (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            year TEXT,
            academic_duration TEXT,
            department_id INTEGER,
            faculty_id INTEGER,
            UNIQUE(name, year, department_id, faculty_id),
            FOREIGN KEY (department_id) REFERENCES departments (id),
            FOREIGN KEY (faculty_id) REFERENCES faculty (id)
        )
    ''')
    ensure_column(cursor, "sections", "academic_duration", "TEXT")
    ensure_column(cursor, "sections", "duration_min", "INTEGER DEFAULT 60")
    ensure_column(cursor, "sections", "year", "TEXT")
    ensure_column(cursor, "sections", "faculty_id", "INTEGER")
    ensure_column(cursor, "sections", "section", "TEXT")
    # Assign existing sections to the default faculty if not already set
    cursor.execute("UPDATE sections SET faculty_id = 1 WHERE faculty_id IS NULL")
    
    # Attendance Records Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER,
            section_id INTEGER,
            timestamp DATETIME,
            face_verified BOOLEAN,
            rfid_verified BOOLEAN,
            status TEXT,
            submitted BOOLEAN DEFAULT 0,
            is_manual BOOLEAN DEFAULT 0,
            FOREIGN KEY (student_id) REFERENCES students (id),
            FOREIGN KEY (section_id) REFERENCES sections (id)
        )
    ''')
    ensure_column(cursor, "attendance", "section_id", "INTEGER")
    ensure_column(cursor, "attendance", "submitted", "BOOLEAN DEFAULT 0")
    ensure_column(cursor, "attendance", "is_manual", "BOOLEAN DEFAULT 0")
    ensure_column(cursor, "attendance", "subject_name", "TEXT")
    ensure_column(cursor, "attendance", "session_time", "TEXT")
    
    # Timetable Table (Global level for faculty)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            faculty_id INTEGER,
            section_id INTEGER,
            day_of_week TEXT,
            start_time TEXT,
            end_time TEXT,
            FOREIGN KEY (faculty_id) REFERENCES faculty (id),
            FOREIGN KEY (section_id) REFERENCES sections (id)
        )
    ''')
    
    conn.commit()
    conn.close()
