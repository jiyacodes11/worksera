from database.db_connection import get_db_connection
from datetime import datetime, timedelta

class RoleTaskTemplateModel:
    @staticmethod
    def get_templates_by_role(job_role_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT rtt.*, jr.title as role_title 
            FROM role_task_templates rtt
            JOIN job_roles jr ON rtt.job_role_id = jr.id
            WHERE rtt.job_role_id = ?
            ORDER BY rtt.days_after_joining, rtt.priority DESC
        """
        cursor.execute(query, (job_role_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_templates_by_department(department):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT rtt.*, jr.title as role_title 
            FROM role_task_templates rtt
            JOIN job_roles jr ON rtt.job_role_id = jr.id
            WHERE jr.department = ?
            ORDER BY rtt.task_title
        """
        cursor.execute(query, (department,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def create_template(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining)
            VALUES (?, ?, ?, ?, ?)
        """
        try:
            cursor.execute(query, (
                data['job_role_id'], data['task_title'], data['task_description'], 
                data['priority'], data.get('days_after_joining', 1)
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating task template: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def update_template(template_id, data):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        query = """
            UPDATE role_task_templates 
            SET task_title = ?, task_description = ?, priority = ?, days_after_joining = ?
            WHERE id = ?
        """
        try:
            cursor.execute(query, (
                data['task_title'], data['task_description'], 
                data['priority'], data.get('days_after_joining', 1), template_id
            ))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating task template: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def delete_template(template_id):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("DELETE FROM role_task_templates WHERE id = ?", (template_id,))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error deleting task template: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def generate_tasks_for_employee(employee_id, job_role_id, joining_date, assigned_by_id):
        """Generate tasks for a new employee based on their role templates"""
        from models.task_model import TaskModel
        
        templates = RoleTaskTemplateModel.get_templates_by_role(job_role_id)
        created_tasks = []
        
        # Convert joining_date string to datetime if needed
        if isinstance(joining_date, str):
            joining_date = datetime.strptime(joining_date, '%Y-%m-%d').date()
        
        for template in templates:
            # Calculate deadline based on days_after_joining
            deadline = joining_date + timedelta(days=template['days_after_joining'])
            deadline_str = deadline.strftime('%Y-%m-%d 17:00:00')  # Set deadline to 5 PM
            
            task_data = {
                'title': template['task_title'],
                'description': template['task_description'],
                'priority': template['priority'],
                'complexity': 'Medium', # Default complexity to prevent KeyError
                'deadline': deadline_str,
                'assigned_to_id': employee_id,
                'assigned_by_id': assigned_by_id
            }
            
            task_id = TaskModel.create_task(task_data)
            if task_id:
                created_tasks.append(task_id)
        
        return created_tasks

    @staticmethod
    def get_all_templates():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT rtt.*, jr.title as role_title, jr.department 
            FROM role_task_templates rtt
            JOIN job_roles jr ON rtt.job_role_id = jr.id
            ORDER BY jr.department, jr.title, rtt.days_after_joining
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res