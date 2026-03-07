import sqlite3
import json
conn = sqlite3.connect('attendance_v3.db')
cursor = conn.cursor()
cursor.execute('SELECT s.id, s.name, (SELECT COUNT(*) FROM enrollments WHERE section_id=s.id) as enrolled FROM sections s')
print("Sections:")
for r in cursor.fetchall():
    print(r)

cursor.execute('SELECT id, name FROM students')
print("Students:")
for r in cursor.fetchall():
    print(r)
