from database.db_connection import get_db_connection

class EmployeeModel:
    @staticmethod
    def get_by_email(email):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = "SELECT * FROM employees WHERE email = ?"
        cursor.execute(query, (email,))
        data = cursor.fetchone()
        cursor.close()
        conn.close()
        return data

    @staticmethod
    def get_by_id(emp_id):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            SELECT e.*, jr.title as job_role_title
            FROM employees e
            LEFT JOIN job_roles jr ON e.job_role_id = jr.id
            WHERE e.id = ?
        """
        cursor.execute(query, (emp_id,))
        data = cursor.fetchone()
        cursor.close()
        conn.close()
        return data

    @staticmethod
    def create_employee(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO employees (user_id, full_name, email, password_hash, designation, department, job_role_id, joining_date, salary, must_change_password)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        # Default must_change_password to use data or False
        must_change = data.get('must_change_password', False)
        
        vals = (data['user_id'], data['full_name'], data['email'], data['password_hash'], 
                data['designation'], data['department'], data.get('job_role_id'), 
                data['joining_date'], data['salary'], must_change)
        try:
            cursor.execute(query, vals)
            conn.commit()
            emp_id = cursor.lastrowid
            return emp_id
        except Exception as e:
            print(f"Error creating employee: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_employees():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT e.*, jr.title as job_role_title
            FROM employees e
            LEFT JOIN job_roles jr ON e.job_role_id = jr.id
            WHERE e.is_active = 1
            ORDER BY e.created_at DESC
        """
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return results

    @staticmethod
    def get_employees_by_department(department):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT e.*, jr.title as job_role_title
            FROM employees e
            LEFT JOIN job_roles jr ON e.job_role_id = jr.id
            WHERE e.department = ?
            ORDER BY e.full_name
        """
        cursor.execute(query, (department,))
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return results

    @staticmethod
    def update_employee_details(emp_id, full_name, email, password_hash=None):
        conn = get_db_connection()
        if not conn: return False
        try:
            cursor = conn.cursor()
            if password_hash:
                query = "UPDATE employees SET full_name = ?, email = ?, password_hash = ? WHERE id = ?"
                cursor.execute(query, (full_name, email, password_hash, emp_id))
            else:
                query = "UPDATE employees SET full_name = ?, email = ? WHERE id = ?"
                cursor.execute(query, (full_name, email, emp_id))
            
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating employee details: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def update_password(emp_id, password_hash):
        conn = get_db_connection()
        if not conn: return False
        try:
            cursor = conn.cursor()
            # Reset must_change_password to False on update
            query = "UPDATE employees SET password_hash = ?, must_change_password = 0 WHERE id = ?"
            cursor.execute(query, (password_hash, emp_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating password: {e}")
            return False
        finally:
            conn.close()

    @staticmethod
    def terminate_employee(emp_id, reason='Terminated'):
        """Archive an employee (for backward compatibility)"""
        return EmployeeModel.archive_employee(emp_id, reason)
    
    @staticmethod
    def archive_employee(emp_id, reason='Terminated'):
        """
        Archive an employee by moving their data to archived_employees table.
        This preserves payroll records while freeing up the email for re-recruitment.
        """
        from datetime import datetime
        
        conn = get_db_connection()
        if not conn: return False
        
        try:
            cursor = conn.cursor()
            
            # Get employee data
            cursor.execute("""
                SELECT id, user_id, full_name, email, designation, department, 
                       job_role_id, joining_date, salary
                FROM employees WHERE id = ?
            """, (emp_id,))
            emp = cursor.fetchone()
            
            if not emp:
                print(f"Employee {emp_id} not found")
                return False
            
            # Insert into archived_employees
            cursor.execute("""
                INSERT INTO archived_employees 
                (original_employee_id, user_id, full_name, email, designation, 
                 department, job_role_id, joining_date, offboarding_date, 
                 offboarding_reason, salary)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                emp['id'], emp['user_id'], emp['full_name'], emp['email'],
                emp['designation'], emp['department'], emp['job_role_id'],
                emp['joining_date'], datetime.now().strftime('%Y-%m-%d'),
                reason, emp['salary']
            ))
            
            # Delete applicant record if exists (allow re-application)
            cursor.execute("DELETE FROM applicants WHERE email = ?", (emp['email'],))
            
            # Terminate any active probation records
            cursor.execute("""
                UPDATE probation 
                SET status = 'Terminated' 
                WHERE employee_id = ? AND status != 'Terminated'
            """, (emp_id,))
            
            # Unassign all tasks from this employee (remove from assigned tasks section)
            cursor.execute("""
                UPDATE tasks 
                SET assigned_to_id = NULL 
                WHERE assigned_to_id = ?
            """, (emp_id,))
            
            # Delete from employees table (payroll records preserved via foreign key)
            cursor.execute("DELETE FROM employees WHERE id = ?", (emp_id,))
            
            conn.commit()
            print(f"Employee {emp['full_name']} archived successfully")
            return True
            
        except Exception as e:
            print(f"Error archiving employee: {e}")
            conn.rollback()
            return False
        finally:
            conn.close()
    
    @staticmethod
    def get_archived_employees():
        """Get all archived employees"""
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT ae.*, jr.title as job_role_title
            FROM archived_employees ae
            LEFT JOIN job_roles jr ON ae.job_role_id = jr.id
            ORDER BY ae.offboarding_date DESC
        """
        cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return results