from database.db_connection import get_db_connection

class ApplicantModel:
    @staticmethod
    def create_applicant(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO applicants (full_name, email, phone, resume_path, applied_for_role_id)
            VALUES (?, ?, ?, ?, ?)
        """
        try:
            cursor.execute(query, (
                data['full_name'], data['email'], data['phone'], 
                data['resume_path'], data.get('applied_for_role_id')
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            error_msg = str(e)
            print(f"Error creating applicant: {error_msg}")
            # Check if it's a duplicate email error
            if 'UNIQUE constraint failed' in error_msg and 'email' in error_msg:
                return 'DUPLICATE_EMAIL'
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_applicants():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT a.*, jr.title as applied_role, jr.department as applied_department
            FROM applicants a
            LEFT JOIN job_roles jr ON a.applied_for_role_id = jr.id
            ORDER BY a.applied_at DESC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_pending_applicants():
        """Get only applicants with status 'Applied' (not yet processed)"""
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT a.*, jr.title as applied_role, jr.department as applied_department
            FROM applicants a
            LEFT JOIN job_roles jr ON a.applied_for_role_id = jr.id
            WHERE a.status = 'Applied'
            ORDER BY a.applied_at DESC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_by_id(app_id):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            SELECT a.*, jr.title as applied_role, jr.department as applied_department
            FROM applicants a
            LEFT JOIN job_roles jr ON a.applied_for_role_id = jr.id
            WHERE a.id = ?
        """
        cursor.execute(query, (app_id,))
        res = cursor.fetchone()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def update_status(app_id, status):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE applicants SET status = ? WHERE id = ?", (status, app_id))
            conn.commit()
            return True
        except Exception as e:
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_applicants_by_role(role_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT a.*, jr.title as applied_role, jr.department as applied_department
            FROM applicants a
            JOIN job_roles jr ON a.applied_for_role_id = jr.id
            WHERE a.applied_for_role_id = ?
            ORDER BY a.applied_at DESC
        """
        cursor.execute(query, (role_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res
