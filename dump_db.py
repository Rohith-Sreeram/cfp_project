import sqlite3
import json

conn = sqlite3.connect('attendance_v3.db')
cursor = conn.cursor()

output = []

cursor.execute('SELECT id, name, section FROM students')
students = cursor.fetchall()
output.append("Students:")
for s in students: output.append(str(s))

cursor.execute('SELECT * FROM enrollments')
enrollments = cursor.fetchall()
output.append("\nEnrollments:")
for e in enrollments: output.append(str(e))

cursor.execute('SELECT id, name, section FROM sections')
sections = cursor.fetchall()
output.append("\nSections:")
for s in sections: output.append(str(s))

cursor.execute('SELECT start_time, end_time, section_id, day_of_week FROM timetable')
timetable = cursor.fetchall()
output.append("\nTimetable:")
for t in timetable: output.append(str(t))

with open('db_dump.txt', 'w') as f:
    f.write('\n'.join(output))

