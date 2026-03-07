import sqlite3
import json

conn = sqlite3.connect('attendance_v3.db')
cursor = conn.cursor()

cursor.execute('SELECT COUNT(*) FROM students')
print("Total students:", cursor.fetchone()[0])

cursor.execute('SELECT COUNT(*) FROM enrollments')
print("Total enrollments:", cursor.fetchone()[0])

# check sections based on current timetable
now_day = "Wednesday"
now_time = "19:00"

cursor.execute('''
    SELECT t.section_id, s.name as subject_name, s.section as section_code
    FROM timetable t
    JOIN sections s ON t.section_id = s.id
''')
print("Active sections from timetable:")
for row in cursor.fetchall():
    print(dict(zip(['section_id', 'subject_name', 'section_code'], row)))

# Get students in section 1 (assuming it's 1)
cursor.execute('''
    SELECT st.name, st.reg_no
    FROM students st
    JOIN enrollments e ON st.id = e.student_id
    JOIN sections s ON e.section_id = s.id
''')
print("\nStudents in enrollments:")
for row in cursor.fetchall():
    print(row)
