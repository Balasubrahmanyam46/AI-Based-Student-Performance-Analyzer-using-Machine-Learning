from utils.db_connection import get_connection

def student_login(username, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE username=%s AND password=%s", (username, password))
    student = cursor.fetchone()
    conn.close()
    return student
