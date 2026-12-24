import sqlite3
import os
from config import Config

# Helper to dictionary rows
def dict_factory(cursor, row):
    fields = [column[0] for column in cursor.description]
    return {key: value for key, value in zip(fields, row)}

def get_db_connection():
    """Creates and returns a connection to the SQLite database."""
    try:
        # Check if dir exists
        db_path = Config.SQLITE_DB_PATH
        if not os.path.exists(os.path.dirname(db_path)):
            os.makedirs(os.path.dirname(db_path))
            
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.row_factory = dict_factory  # Use dictionary rows to match previous MySQL usage
        return conn
    except Exception as e:
        print(f"Error connecting to SQLite: {e}")
        return None

def ensure_db_initialized():
    """Initializes the SQLite database only if it does not exist or lacks core tables."""
    db_path = Config.SQLITE_DB_PATH
    if not os.path.exists(db_path):
        init_db()
        return

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admin'")
            if not cursor.fetchone():
                cursor.close()
                conn.close()
                init_db()
                return
            cursor.close()
        finally:
            conn.close()

def init_db():
    """Initializes the database using schema.sql."""
    db_dir = os.path.dirname(os.path.abspath(__file__))
    conn = get_db_connection()
    if conn:
        try:
            with open(os.path.join(db_dir, 'schema.sql'), 'r') as f:
                cursor = conn.cursor()
                # SQLite executescript handles multiple statements
                cursor.executescript(f.read())

            archive_sql_path = os.path.join(db_dir, 'create_archive_table.sql')
            if os.path.exists(archive_sql_path):
                with open(archive_sql_path, 'r') as f:
                    cursor.executescript(f.read())
            
            # seed if empty
            cursor.execute("SELECT count(*) as cnt FROM admin")
            if cursor.fetchone()['cnt'] == 0:
                print("Seeding data...")
                # Insert manually adapted seed data for SQLite
                # Seed Admin, HR Manager, and Project Manager accounts
                try:
                    from werkzeug.security import generate_password_hash
                except ImportError:
                    generate_password_hash = None

                admin_accounts = [
                    ('admin', 'admin@worksera.com', 'admin123', 'Super Admin'),
                    ('HR Manager', 'hrmanager@worksera.com', 'hr123', 'HR Manager'),
                    ('Project Manager', 'pmanager@worksera.com', 'pm123', 'Project Manager'),
                ]
                for username, email, raw_pw, role in admin_accounts:
                    pw_hash = (
                        generate_password_hash(raw_pw)
                        if generate_password_hash
                        else "pbkdf2:sha256:600000$dummy$hash"
                    )
                    cursor.execute("""
                        INSERT INTO admin (username, email, password_hash, role) 
                        VALUES (?, ?, ?, ?)
                    """, (username, email, pw_hash, role))

                # Seed job roles and task templates
                print("Seeding job roles and task templates...")
                with open(os.path.join(db_dir, 'seed_job_roles.sql'), 'r') as f:
                    cursor.executescript(f.read())

                print("Seeding Employees (Alice, John, Jane) and Tasks...")
                
                # We need a valid hash for "User@123". Since we can't easily rely on imports in this standalone script without
                # complex path setup, we will assume the app context or just insert a known hash if possible.
                # However, to facilitate immediate login, we will use a placeholder and the user can reset, 
                employees = [
                    ('EMP001', 'Alice Johnson', 'alice@worksera.com', 'Alice@123', 'Software Engineer', 'Engineering', 1, '2023-01-15', 75000.00),
                    ('EMP002', 'John Doe', 'john.doe@example.com', 'John@123', 'Junior Developer', 'Engineering', 1, '2023-06-01', 50000.00),
                    ('EMP003', 'Jane Smith', 'jane.smith@example.com', 'Jane@123', 'HR Executive', 'Human Resources', 9, '2023-05-20', 60000.00)
                ]

                from werkzeug.security import generate_password_hash

                for emp in employees:
                    # Generate hash for specific password
                    try:
                        pw_hash = generate_password_hash(emp[3])
                    except:
                        pw_hash = "pbkdf2:sha256:600000$dummy$hash"

                    cursor.execute("""
                        INSERT INTO employees (user_id, full_name, email, password_hash, designation, department, job_role_id, joining_date, salary)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (emp[0], emp[1], emp[2], pw_hash, emp[4], emp[5], emp[6], emp[7], emp[8]))

                # Generate Task History (Last 30 Days) for Analytics
                import random
                from datetime import datetime, timedelta

                # IDs are 1, 2, 3 based on insertion order
                emp_ids = [1, 2, 3] 
                statuses = ['Pending', 'In Progress', 'Completed']
                priorities = ['High', 'Medium', 'Low']
                titles = ['Fix Logic', 'Update UI', 'Write Reports', 'Client Meeting', 'Code Review', 'Database Optimization', 'Write Tests', 'Design Schema', 'Deploy App', 'Fix Bug #102']
                
                today = datetime.now()
                
                for emp_id in emp_ids:
                    # Key requirement: "Alice john and jane are our existing employees, so provide me their graphs and some data of 1 month atleast"
                    # We generate ~30 tasks per employee
                    for _ in range(30):
                        days_ago = random.randint(0, 30)
                        task_created = today - timedelta(days=days_ago)
                        deadline = task_created + timedelta(days=random.randint(1, 5))
                        
                        # Random status but biased: Older tasks more likely completed
                        if days_ago > 5:
                            status = random.choices(['Completed', 'In Progress', 'Pending'], weights=[70, 20, 10])[0]
                        else:
                            status = random.choices(['Pending', 'In Progress', 'Completed'], weights=[60, 30, 10])[0]

                        cursor.execute("""
                            INSERT INTO tasks (title, description, priority, deadline, status, assigned_to_id, assigned_by_id, created_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            random.choice(titles),
                            "Seeded task for analytics.",
                            random.choice(priorities),
                            deadline.strftime('%Y-%m-%d'),
                            status,
                            emp_id,
                            1, # Admin
                            task_created.strftime('%Y-%m-%d %H:%M:%S')
                        ))
                
                # Applicants (John and Jane are now employees, keeping them in applicants table as 'Hired' or 'Selected' reference if needed, 
                # but technically they are employees now. User asked to "remove all sql data except admin and two john and jane".
                # I will re-insert them as applicants too for consistency with recruitment flow history if checked.)
                cursor.execute("""
                    INSERT INTO applicants (full_name, email, phone, resume_path, applied_for_role_id, status) VALUES 
                    ('John Doe', 'john.doe@example.com', '1234567890', 'uploads/resumes/john_doe.pdf', 1, 'Hired'),
                    ('Jane Smith', 'jane.smith@example.com', '0987654321', 'uploads/resumes/jane_smith.pdf', 9, 'Hired')
                """)
                
            conn.commit()
            print("Database initialized successfully (SQLite).")
            
        except Exception as e:
            print(f"Error initializing DB: {e}")
        finally:
            conn.close()

if __name__ == '__main__':
    init_db()
