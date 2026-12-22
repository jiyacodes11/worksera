-- Add to schema.sql after enterprise_enquiries table

-- 11. Payroll Records Table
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
