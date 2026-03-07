import sqlite3
import traceback

try:
    conn = sqlite3.connect('attendance_v3.db')
    cursor = conn.cursor()
    
    with open('db_dump.txt', 'w') as f:
        cursor.execute('SELECT COUNT(*) FROM students')
        f.write(f"Students count: {cursor.fetchone()[0]}\n")
        
        cursor.execute('SELECT * FROM enrollments')
        f.write(f"Enrollments count: {len(cursor.fetchall())}\n")
        
        cursor.execute('SELECT * FROM timetable')
        tt = cursor.fetchall()
        f.write(f"Timetable entries: {len(tt)}\n")
        f.write(str(tt) + "\n")
except Exception as e:
    with open('db_dump.txt', 'w') as f:
        f.write(traceback.format_exc())
