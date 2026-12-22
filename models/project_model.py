from database.db_connection import get_db_connection
from datetime import datetime

class ProjectModel:
    @staticmethod
    def create_project(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO projects (title, description, client_name, deadline, status)
            VALUES (?, ?, ?, ?, ?)
        """
        try:
            cursor.execute(query, (
                data['title'], data['description'], data['client_name'], 
                data['deadline'], data.get('status', 'Planning')
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating project: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_projects_for_admin():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        # Get basic details + member count
        query = """
            SELECT p.*, COUNT(pm.id) as member_count 
            FROM projects p
            LEFT JOIN project_members pm ON p.id = pm.project_id
            GROUP BY p.id
            ORDER BY p.deadline ASC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_project_by_id(project_id):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM projects WHERE id = ?", (project_id,))
        res = cursor.fetchone()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def add_member(project_id, employee_id, role):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO project_members (project_id, employee_id, role_in_project)
                VALUES (?, ?, ?)
            """, (project_id, employee_id, role))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding member: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_members(project_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT pm.*, e.full_name, e.email, e.designation 
            FROM project_members pm
            JOIN employees e ON pm.employee_id = e.id
            WHERE pm.project_id = ?
        """
        cursor.execute(query, (project_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def add_log(data):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO project_logs (project_id, log_type, content, created_by_id, created_by_name)
                VALUES (?, ?, ?, ?, ?)
            """, (data['project_id'], data['log_type'], data['content'], 
                  data['created_by_id'], data['created_by_name']))
            
            # If log type is 'Status Update', also update project status
            if data['log_type'] == 'Status Update':
                # Extract status from content if possible or passed separately?
                # For now assume the route handles the main status update separately
                pass 
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error adding log: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_logs(project_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT * FROM project_logs 
            WHERE project_id = ? 
            ORDER BY created_at DESC
        """
        cursor.execute(query, (project_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def update_status(project_id, new_status):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE projects SET status = ? WHERE id = ?", (new_status, project_id))
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_projects_by_employee(emp_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT p.*, pm.role_in_project 
            FROM projects p
            JOIN project_members pm ON p.id = pm.project_id
            WHERE pm.employee_id = ?
            ORDER BY p.deadline ASC
        """
        cursor.execute(query, (emp_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res
