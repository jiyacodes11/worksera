-- Migration script to update tasks table for offboarding support
-- This script modifies the tasks table to allow NULL assigned_to_id
-- and changes the foreign key constraint from CASCADE to SET NULL
-- Note: SQLite doesn't support ALTER TABLE for modifying constraints
-- So we need to recreate the table
BEGIN TRANSACTION;
-- Step 1: Create a new tasks table with updated schema
CREATE TABLE IF NOT EXISTS tasks_new (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    description TEXT,
    priority TEXT NOT NULL,
    complexity TEXT,
    deadline DATETIME NOT NULL,
    status TEXT DEFAULT 'Pending',
    assigned_to_id INTEGER,
    -- Changed from NOT NULL to allow NULL
    assigned_by_id INTEGER NOT NULL,
    project_id INTEGER,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP,
    FOREIGN KEY (assigned_to_id) REFERENCES employees(id) ON DELETE
    SET NULL,
        -- Changed from CASCADE
        FOREIGN KEY (assigned_by_id) REFERENCES admin(id),
        FOREIGN KEY (project_id) REFERENCES projects(id)
);
-- Step 2: Copy data from old table to new table
INSERT INTO tasks_new (
        id,
        title,
        description,
        priority,
        complexity,
        deadline,
        status,
        assigned_to_id,
        assigned_by_id,
        project_id,
        created_at,
        completed_at
    )
SELECT id,
    title,
    description,
    priority,
    complexity,
    deadline,
    status,
    assigned_to_id,
    assigned_by_id,
    project_id,
    created_at,
    completed_at
FROM tasks;
-- Step 3: Drop old table
DROP TABLE tasks;
-- Step 4: Rename new table to original name
ALTER TABLE tasks_new
    RENAME TO tasks;
COMMIT;
-- Verify the migration
SELECT COUNT(*) as total_tasks
FROM tasks;
SELECT COUNT(*) as unassigned_tasks
FROM tasks
WHERE assigned_to_id IS NULL;