from database.db_connection import get_db_connection

class JobRoleModel:
    @staticmethod
    def get_all_active_roles():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM job_roles WHERE is_active = 1 ORDER BY department, title")
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_by_id(role_id):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM job_roles WHERE id = ?", (role_id,))
        res = cursor.fetchone()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_roles_by_department(department):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM job_roles WHERE department = ? AND is_active = 1 ORDER BY title", (department,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_all_departments():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT department FROM job_roles WHERE is_active = 1 ORDER BY department")
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return [row['department'] for row in res]

    @staticmethod
    def create_role(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO job_roles (title, department, description, requirements, salary_range, is_active)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        try:
            cursor.execute(query, (
                data['title'], data['department'], data['description'], 
                data['requirements'], data['salary_range'], data.get('is_active', 1)
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating job role: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_role(role_id, data):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        query = """
            UPDATE job_roles 
            SET title = ?, department = ?, description = ?, requirements = ?, salary_range = ?, is_active = ?
            WHERE id = ?
        """
        try:
            cursor.execute(query, (
                data['title'], data['department'], data['description'], 
                data['requirements'], data['salary_range'], data.get('is_active', 1), role_id
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating job role: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def deactivate_role(role_id):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE job_roles SET is_active = 0 WHERE id = ?", (role_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deactivating job role: {e}")
            return False
        finally:
            cursor.close()
            conn.close()