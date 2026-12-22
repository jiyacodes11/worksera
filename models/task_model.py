from database.db_connection import get_db_connection

class TaskModel:
    @staticmethod
    def create_task(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO tasks (title, description, complexity, deadline, assigned_to_id, assigned_by_id)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        vals = (data['title'], data['description'], data['complexity'], data['deadline'], data['assigned_to_id'], data['assigned_by_id'])
        try:
            cursor.execute(query, vals)
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error task: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_tasks_for_employee(emp_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        # Smart Priority Sort Logic can be applied in Service or SQL ORDER BY
        query = """
            SELECT t.*, a.username as assigned_by_name 
            FROM tasks t 
            JOIN admin a ON t.assigned_by_id = a.id
            WHERE t.assigned_to_id = ?
            ORDER BY t.created_at DESC
        """
        cursor.execute(query, (emp_id,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def update_status(task_id, status):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE tasks SET status = ? WHERE id = ?", (status, task_id))
            conn.commit()
            return True
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_tasks():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        query = """
            SELECT t.*, e.full_name as assigned_to_name 
            FROM tasks t
            JOIN employees e ON t.assigned_to_id = e.id
            ORDER BY t.created_at DESC
        """
        cursor.execute(query)
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_employee_performance(emp_id):
        conn = get_db_connection()
        if not conn: return {'total': 0, 'completed': 0, 'pending': 0, 'rate': 0}
        cursor = conn.cursor()
        
        # Total tasks - ensuring int result
        cursor.execute("SELECT COUNT(*) as cnt FROM tasks WHERE assigned_to_id = ?", (emp_id,))
        total_res = cursor.fetchone()
        total = total_res['cnt'] if total_res else 0
        
        # Completed tasks
        cursor.execute("SELECT COUNT(*) as cnt FROM tasks WHERE assigned_to_id = ? AND status = 'Completed'", (emp_id,))
        completed_res = cursor.fetchone()
        completed = completed_res['cnt'] if completed_res else 0
        
        cursor.close()
        conn.close()
        
        pending = total - completed
        rate = round((completed / total * 100), 1) if total > 0 else 0
        
        return {
            'total': total,
            'completed': completed,
            'pending': pending,
            'rate': rate
        }

    @staticmethod
    def get_project_stats(project_id):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        
        # Get all members of the project first
        cursor.execute("""
            SELECT e.id, e.full_name, e.designation, pm.role_in_project
            FROM project_members pm
            JOIN employees e ON pm.employee_id = e.id
            WHERE pm.project_id = ?
        """, (project_id,))
        members = cursor.fetchall()
        
        stats = []
        for mem in members:
            # Count TASKS assigned (keep for reference)
            cursor.execute("SELECT COUNT(*) as cnt FROM tasks WHERE assigned_to_id = ? AND project_id = ?", (mem['id'], project_id))
            total_tasks = cursor.fetchone()['cnt']
            
            # Count CONTRIBUTIONS (Logs) - New Metric
            cursor.execute("""
                SELECT COUNT(*) as cnt 
                FROM project_logs 
                WHERE project_id = ? AND created_by_id = ? AND log_type = 'Contribution'
            """, (project_id, mem['id']))
            contributions = cursor.fetchone()['cnt']
            
            # Efficiency/Rate logic might need adjustment if based on contributions
            # For now, let's just pass raw counts. 
            # If user wants a "Rate", it might be vs expected? 
            # Let's just treat 'efficiency' as placeholder or remove it.
            # But the table expects it. Let's just use Task Completion Rate for the table column
            # and use Contributions for the GRAPH.
            
            cursor.execute("""
                SELECT COUNT(*) as cnt FROM tasks WHERE assigned_to_id = ? AND project_id = ? AND status = 'Completed'
            """, (mem['id'], project_id))
            completed_tasks = cursor.fetchone()['cnt']
            
            rate = round((completed_tasks / total_tasks * 100), 1) if total_tasks > 0 else 0
            
            stats.append({
                'id': mem['id'],
                'full_name': mem['full_name'],
                'role': mem['role_in_project'],
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks, # Keep this for table
                'contributions': contributions,     # New field for Graph
                'efficiency': rate
            })
            
        cursor.close()
        conn.close()
        
        # Sort by contribution count (highest first)
        stats.sort(key=lambda x: x['contributions'], reverse=True)
        
        return stats
