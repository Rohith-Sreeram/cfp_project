import sqlite3
import os

DB_PATH = "attendance.db"

def wipe_tables():
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Disable constraints
        cursor.execute("PRAGMA foreign_keys = OFF")
        
        # List of tables to wipe
        tables = ['faculty', 'students', 'sections', 'enrollments', 'attendance']
        
        for table in tables:
            try:
                cursor.execute(f"DELETE FROM {table}")
                cursor.execute(f"DELETE FROM sqlite_sequence WHERE name='{table}'")
                print(f"Wiped table: {table}")
            except sqlite3.OperationalError as e:
                print(f"Could not wipe {table}: {e}")
        
        conn.commit()
        conn.close()
        print("WIPE_SUCCESS_COMPLETED")
    except Exception as e:
        print(f"CRITICAL_ERROR: {e}")

if __name__ == "__main__":
    wipe_tables()
