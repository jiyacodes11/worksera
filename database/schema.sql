-- SQLite Database Schema for WorkPulse 360
-- 1. Admin Table
CREATE TABLE IF NOT EXISTS admin (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    role TEXT DEFAULT 'Super Admin',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- 2. Job Roles Table
CREATE TABLE IF NOT EXISTS job_roles (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT UNIQUE NOT NULL,
    department TEXT NOT NULL,
    description TEXT NOT NULL,
    requirements TEXT,
    salary_range TEXT,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- 3. Role Task Templates Table
CREATE TABLE IF NOT EXISTS role_task_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    job_role_id INTEGER NOT NULL,
    task_title TEXT NOT NULL,
    task_description TEXT NOT NULL,
    priority TEXT NOT NULL,
    days_after_joining INTEGER DEFAULT 1,
    FOREIGN KEY (job_role_id) REFERENCES job_roles(id) ON DELETE CASCADE
);
-- 4. Applicants Table
CREATE TABLE IF NOT EXISTS applicants (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    phone TEXT NOT NULL,
    resume_path TEXT NOT NULL,
    applied_for_role_id INTEGER,
    status TEXT DEFAULT 'Applied',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (applied_for_role_id) REFERENCES job_roles(id)
);
-- 5. Employees Table
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id TEXT UNIQUE NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_hash TEXT NOT NULL,
    designation TEXT NOT NULL,
    department TEXT,
    job_role_id INTEGER,
    joining_date DATE NOT NULL,
    salary DECIMAL(10, 2),
    must_change_password BOOLEAN DEFAULT 0,
    is_active BOOLEAN DEFAULT 1,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_role_id) REFERENCES job_roles(id)
);
-- 6. Projects Table (Moved up to satisfy foreign key in Tasks)
CREATE TABLE IF NOT EXISTS projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    client_name TEXT,
    deadline DATE,
    status TEXT DEFAULT 'Planning',
    revenue_budget DECIMAL(12, 2) DEFAULT 0.00,
    -- Added for Revenue Analytics
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- 7. Tasks Table
CREATE TABLE IF NOT EXISTS tasks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT NOT NULL,
    complexity TEXT,
    -- Added Missing Column
    deadline DATETIME NOT NULL,
    status TEXT DEFAULT 'Pending',
    assigned_to_id INTEGER,
    assigned_by_id INTEGER NOT NULL,
    project_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    -- Added for Efficiency Analytics
    FOREIGN KEY (assigned_to_id) REFERENCES employees(id) ON DELETE
    SET NULL,
        FOREIGN KEY (assigned_by_id) REFERENCES admin(id),
        FOREIGN KEY (project_id) REFERENCES projects(id)
);
-- 8. Leaves Table
CREATE TABLE IF NOT EXISTS leaves (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    leave_type TEXT NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    reason TEXT,
    status TEXT DEFAULT 'Pending',
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
);
-- 9. Probation Table
CREATE TABLE IF NOT EXISTS probation (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER UNIQUE NOT NULL,
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    status TEXT DEFAULT 'Active',
    remarks TEXT,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
);
-- 10. Chatbot Queries
CREATE TABLE IF NOT EXISTS chatbot_tickets (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    query_text TEXT NOT NULL,
    status TEXT DEFAULT 'Open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE
);
-- 11. Enterprise Enquiries
CREATE TABLE IF NOT EXISTS enterprise_enquiries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    company_name TEXT NOT NULL,
    contact_person TEXT NOT NULL,
    job_title TEXT,
    company_size TEXT,
    business_email TEXT NOT NULL,
    phone_number TEXT NOT NULL,
    industry TEXT NOT NULL,
    project_type TEXT NOT NULL,
    budget_range TEXT,
    timeline TEXT,
    requirement_description TEXT NOT NULL,
    current_tech TEXT,
    preferred_meeting TEXT DEFAULT 'Video Call',
    referral_source TEXT,
    nda_required BOOLEAN DEFAULT 0,
    urgent_project BOOLEAN DEFAULT 0,
    status TEXT DEFAULT 'New',
    meeting_date DATETIME,
    meeting_time TEXT,
    meeting_mode TEXT,
    admin_notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
-- 12. Payroll Records Table
CREATE TABLE IF NOT EXISTS payroll_records (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    month TEXT NOT NULL,
    year INTEGER NOT NULL,
    base_salary DECIMAL(10, 2) NOT NULL,
    high_tasks_completed INTEGER DEFAULT 0,
    medium_tasks_completed INTEGER DEFAULT 0,
    low_tasks_completed INTEGER DEFAULT 0,
    performance_score DECIMAL(5, 2) DEFAULT 0,
    bonus_amount DECIMAL(10, 2) DEFAULT 0,
    pf_deduction DECIMAL(10, 2) NOT NULL,
    final_salary DECIMAL(10, 2) NOT NULL,
    is_special_user BOOLEAN DEFAULT 0,
    generated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    UNIQUE(employee_id, month, year)
);
-- 13. Project Members
CREATE TABLE IF NOT EXISTS project_members (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    employee_id INTEGER NOT NULL,
    role_in_project TEXT NOT NULL,
    joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE,
    FOREIGN KEY (employee_id) REFERENCES employees(id) ON DELETE CASCADE,
    UNIQUE(project_id, employee_id)
);
-- 14. Project Logs
CREATE TABLE IF NOT EXISTS project_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    log_type TEXT NOT NULL,
    -- 'Status Update', 'Internal Note', 'Contribution'
    content TEXT NOT NULL,
    created_by_id INTEGER,
    created_by_name TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE CASCADE
);