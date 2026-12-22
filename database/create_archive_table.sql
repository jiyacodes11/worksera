-- Create archived_employees table
CREATE TABLE IF NOT EXISTS archived_employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    original_employee_id INTEGER NOT NULL,
    user_id TEXT NOT NULL,
    full_name TEXT NOT NULL,
    email TEXT NOT NULL,
    designation TEXT,
    department TEXT,
    job_role_id INTEGER,
    joining_date DATE,
    offboarding_date DATE NOT NULL,
    offboarding_reason TEXT DEFAULT 'Terminated',
    salary REAL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (job_role_id) REFERENCES job_roles(id)
);
-- Create index for faster lookups
CREATE INDEX IF NOT EXISTS idx_archived_email ON archived_employees(email);
CREATE INDEX IF NOT EXISTS idx_archived_original_id ON archived_employees(original_employee_id);