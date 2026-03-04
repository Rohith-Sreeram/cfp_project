import sqlite3

from models import DB_PATH
try:
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Check sections table
    cursor.execute("PRAGMA table_info(sections)")
    columns = [row[1] for row in cursor.fetchall()]
    print(f"Sections columns: {columns}")
    
    if 'year' not in columns:
        print("Adding 'year' column to sections table...")
        cursor.execute("ALTER TABLE sections ADD COLUMN year TEXT")
        conn.commit()
    
    if 'faculty_id' not in columns:
        print("Adding 'faculty_id' column to sections table...")
        cursor.execute("ALTER TABLE sections ADD COLUMN faculty_id INTEGER")
        # Assign existing sections to the first faculty (usually Admin)
        cursor.execute("UPDATE sections SET faculty_id = 1 WHERE faculty_id IS NULL")
        conn.commit()
        print("Column added and existing records updated.")
    else:
        print("'faculty_id' column already exists.")
        
    # Check attendance table for section_id
    cursor.execute("PRAGMA table_info(attendance)")
    columns = [row[1] for row in cursor.fetchall()]
    print(f"Attendance columns: {columns}")
    
    if 'section_id' not in columns:
        print("Adding 'section_id' column to attendance table...")
        cursor.execute("ALTER TABLE attendance ADD COLUMN section_id INTEGER")
        conn.commit()
        print("Column added successfully.")
    else:
        print("'section_id' column already exists.")

    conn.close()
except Exception as e:
    print(f"Error: {e}")
