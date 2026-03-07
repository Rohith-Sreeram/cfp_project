import sqlite3

try:
    conn = sqlite3.connect('attendance_v3.db')
    cursor = conn.cursor()
    
    faculty_id = 1
    query = '''
        SELECT DISTINCT st.id, st.name
        FROM students st
        JOIN enrollments e ON st.id = e.student_id
        JOIN sections s ON e.section_id = s.id
        WHERE s.faculty_id = ?
    '''
    cursor.execute(query, (faculty_id,))
    print("Base Students:", cursor.fetchall())
    
    query2 = '''
        SELECT DISTINCT st.id, st.name, st.reg_no, st.email, st.section, st.department, st.year, st.rfid_id, st.photo_path, st.face_embedding,
               (SELECT COUNT(DISTINCT date(timestamp)) FROM attendance WHERE section_id = s.id AND submitted = 1) as total_days,
               (SELECT COUNT(DISTINCT date(timestamp)) FROM attendance WHERE student_id = st.id AND section_id = s.id AND submitted = 1) as attended_days
        FROM students st
        JOIN enrollments e ON st.id = e.student_id
        JOIN sections s ON e.section_id = s.id
        WHERE s.faculty_id = ?
    '''
    cursor.execute(query2, (faculty_id,))
    print("Full Query Students:", cursor.fetchall())
except Exception as e:
    import traceback
    traceback.print_exc()
