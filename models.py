import os
import psycopg2
from psycopg2.extras import RealDictCursor

# Connect string: can be set by the server environment variables (e.g. Heroku, Render)
DATABASE_URL = os.environ.get("DATABASE_URL", "postgresql://postgres:password@localhost:5432/attendance")

class PGWrapper:
    def __init__(self, conn):
        self._conn = conn

    def cursor(self):
        return PGCursor(self._conn.cursor(cursor_factory=RealDictCursor))

    def commit(self):
        self._conn.commit()

    def close(self):
        self._conn.close()

class PGCursor:
    def __init__(self, cursor):
        self._cursor = cursor
        self.lastrowid = None

    def execute(self, query, params=None):
        # Translate SQLite ? placeholders to Psycopg2 %s
        query = query.replace('?', '%s')
        
        # Translate SQLite INSERT OR IGNORE
        if "INSERT OR IGNORE INTO" in query:
            query = query.replace("INSERT OR IGNORE INTO", "INSERT INTO")
            query += " ON CONFLICT DO NOTHING"
            
        # SQLite's date() needs to be translated slightly in one explicit query, 
        # but the postgres cast function `DATE(timestamp)` works natively!

        # Attempt to grab lastrowid seamlessly
        is_insert = query.strip().upper().startswith("INSERT")
        if is_insert and "RETURNING id" not in query:
            query += " RETURNING id"

        try:
            if params:
                self._cursor.execute(query, params)
            else:
                self._cursor.execute(query)

            if is_insert:
                row = self._cursor.fetchone()
                if row and 'id' in row:
                    self.lastrowid = row['id']

        except psycopg2.ProgrammingError as e:
            # If the insert did nothing (e.g. ON CONFLICT DO NOTHING), there's no result to fetch
            if "no results to fetch" in str(e):
                pass
            else:
                raise e

    def fetchone(self):
        try:
            return self._cursor.fetchone()
        except psycopg2.ProgrammingError:
            return None

    def fetchall(self):
        try:
            return self._cursor.fetchall()
        except psycopg2.ProgrammingError:
            return []

def get_db_connection():
    conn = psycopg2.connect(DATABASE_URL)
    return PGWrapper(conn)

def ensure_column(cursor, table, column, col_type):
    cursor._cursor.execute(f"""
        SELECT column_name 
        FROM information_schema.columns 
        WHERE table_name='{table}' and column_name='{column}'
    """)
    if not cursor._cursor.fetchone():
        print(f"Adding column {column} to {table}")
        cursor._cursor.execute(f"ALTER TABLE {table} ADD COLUMN {column} {col_type}")

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()

    # Students Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS students (
            id SERIAL PRIMARY KEY,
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

    # Faculty Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS faculty (
            id SERIAL PRIMARY KEY,
            name TEXT,
            email TEXT UNIQUE,
            rfid_id TEXT UNIQUE,
            password_hash TEXT
        )
    ''')

    # Departments Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS departments (
            id SERIAL PRIMARY KEY,
            name TEXT UNIQUE
        )
    ''')

    # Sections Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS sections (
            id SERIAL PRIMARY KEY,
            name TEXT,
            year TEXT,
            academic_duration TEXT,
            department_id INTEGER REFERENCES departments(id) ON DELETE CASCADE,
            faculty_id INTEGER REFERENCES faculty(id) ON DELETE CASCADE,
            duration_min INTEGER DEFAULT 60,
            section TEXT,
            UNIQUE(name, year, department_id, faculty_id)
        )
    ''')

    # Enrollments Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS enrollments (
            id SERIAL PRIMARY KEY,
            student_id INTEGER REFERENCES students(id) ON DELETE CASCADE,
            section_id INTEGER REFERENCES sections(id) ON DELETE CASCADE,
            UNIQUE(student_id, section_id)
        )
    ''')

    # Attendance Records Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS attendance (
            id SERIAL PRIMARY KEY,
            student_id INTEGER REFERENCES students(id) ON DELETE CASCADE,
            section_id INTEGER REFERENCES sections(id) ON DELETE CASCADE,
            timestamp TIMESTAMP,
            face_verified BOOLEAN,
            rfid_verified BOOLEAN,
            status TEXT,
            submitted BOOLEAN DEFAULT FALSE,
            is_manual BOOLEAN DEFAULT FALSE,
            subject_name TEXT,
            session_time TEXT
        )
    ''')

    # Timetable Table
    cursor._cursor.execute('''
        CREATE TABLE IF NOT EXISTS timetable (
            id SERIAL PRIMARY KEY,
            faculty_id INTEGER REFERENCES faculty(id) ON DELETE CASCADE,
            section_id INTEGER REFERENCES sections(id) ON DELETE CASCADE,
            day_of_week TEXT,
            start_time TEXT,
            end_time TEXT
        )
    ''')

    # Assign existing sections to default faculty
    try:
        cursor._cursor.execute("UPDATE sections SET faculty_id = 1 WHERE faculty_id IS NULL")
    except:
        pass

    conn.commit()
    conn.close()
