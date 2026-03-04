import sqlite3
import os
import shutil

DB_PATH = "attendance.db"
UPLOAD_DIR = "static/uploads"

def cleanup():
    # 1. Clear Database Tables
    if os.path.exists(DB_PATH):
        try:
            conn = sqlite3.connect(DB_PATH)
            cursor = conn.cursor()
            
            # Disable foreign keys temporarily to avoid constraint issues during deletion
            cursor.execute("PRAGMA foreign_keys = OFF")
            
            # Get all table names
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")
            tables = [row[0] for row in cursor.fetchall()]
            
            for table in tables:
                print(f"Clearing table: {table}")
                cursor.execute(f"DELETE FROM {table}")
                # Also reset autoincrement counters
                cursor.execute(f"DELETE FROM sqlite_sequence WHERE name='{table}'")
            
            conn.commit()
            conn.close()
            print("Database cleared successfully.")
        except Exception as e:
            print(f"Error clearing database: {e}")
            # If we can't clear it via SQL, we'll try to delete it again
            try:
                os.remove(DB_PATH)
                print("Database file removed.")
            except Exception as e2:
                print(f"Could not remove database file: {e2}")

    # 2. Clear Uploaded Photos
    if os.path.exists(UPLOAD_DIR):
        try:
            shutil.rmtree(UPLOAD_DIR)
            os.makedirs(UPLOAD_DIR)
            print("Uploaded photos cleared successfully.")
        except Exception as e:
            print(f"Error clearing photos: {e}")

if __name__ == "__main__":
    cleanup()
