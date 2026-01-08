from utils.db_connection import get_connection

def authenticate(username, password):
    conn = get_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM teachers WHERE username=%s AND password=%s", (username, password))
    user = cursor.fetchone()
    conn.close()
    return user
