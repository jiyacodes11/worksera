from database.db_connection import get_db_connection

class AdminModel:
    @staticmethod
    def get_by_email(email):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = "SELECT * FROM admin WHERE email = ?"
        cursor.execute(query, (email,))
        admin = cursor.fetchone()
        cursor.close()
        conn.close()
        return admin

    @staticmethod
    def get_by_id(admin_id):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = "SELECT * FROM admin WHERE id = ?"
        cursor.execute(query, (admin_id,))
        admin = cursor.fetchone()
        cursor.close()
        conn.close()
        return admin
