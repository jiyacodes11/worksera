from database.db_connection import get_db_connection

class LeaveModel:
    @staticmethod
    def apply_leave(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO leaves (employee_id, leave_type, start_date, end_date, reason)
            VALUES (?, ?, ?, ?, ?)
        """
        vals = (data['employee_id'], data['leave_type'], data['start_date'], data['end_date'], data['reason'])
        try:
            cursor.execute(query, vals)
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_employee_leaves(emp_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM leaves WHERE employee_id = ? ORDER BY applied_at DESC", (emp_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_all_leaves():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT l.*, e.full_name 
            FROM leaves l 
            JOIN employees e ON l.employee_id = e.id 
            ORDER BY l.applied_at DESC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def update_status(leave_id, status):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        cursor.execute("UPDATE leaves SET status = ? WHERE id = ?", (status, leave_id))
        conn.commit()
        cursor.close()
        conn.close()
        return True
