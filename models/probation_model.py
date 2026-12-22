from database.db_connection import get_db_connection

class ProbationModel:
    @staticmethod
    def create_probation(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO probation (employee_id, start_date, end_date, status)
            VALUES (?, ?, ?, ?)
        """
        try:
            cursor.execute(query, (data['employee_id'], data['start_date'], data['end_date'], data['status']))
            conn.commit()
            return cursor.lastrowid
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_probation():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT p.*, e.full_name, e.designation, e.department
            FROM probation p
            JOIN employees e ON p.employee_id = e.id
            WHERE e.is_active = 1 AND p.status != 'Terminated'
            ORDER BY p.end_date ASC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def update_status(probation_id, status, remarks=None):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        query = "UPDATE probation SET status = ?"
        params = [status]
        if remarks:
            query += ", remarks = ?"
            params.append(remarks)
        query += " WHERE id = ?"
        params.append(probation_id)
        
        cursor.execute(query, tuple(params))
        conn.commit()
        cursor.close()
        conn.close()
        return True
