from database.db_connection import get_db_connection

class ChatbotModel:
    @staticmethod
    def create_ticket(emp_id, query_text):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = "INSERT INTO chatbot_tickets (employee_id, query_text) VALUES (?, ?)"
        cursor.execute(query, (emp_id, query_text))
        conn.commit()
        last_id = cursor.lastrowid
        cursor.close()
        conn.close()
        return last_id

    @staticmethod
    def get_all_tickets():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT c.*, e.full_name 
            FROM chatbot_tickets c
            JOIN employees e ON c.employee_id = e.id
            ORDER BY c.created_at DESC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def resolve_ticket(ticket_id):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        cursor.execute("UPDATE chatbot_tickets SET status = 'Resolved' WHERE id = ?", (ticket_id,))
        conn.commit()
        cursor.close()
        conn.close()
        return True
