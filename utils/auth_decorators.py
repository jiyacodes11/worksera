from functools import wraps
from flask import session, redirect, url_for, flash

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
            flash("Access denied. Admins only.", "danger")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function

def employee_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'employee':
            flash("Access denied. Employees only.", "danger")
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function
    return decorated_function

def hr_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
             return redirect(url_for('auth.login'))
        
        # Super Admin has access to everything
        if session.get('admin_role') not in ['Super Admin', 'HR Manager']:
            flash("Restricted Access: HR Managers only.", "danger")
            return redirect(url_for('admin.dashboard'))
            
        return f(*args, **kwargs)
    return decorated_function

def project_manager_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session or session.get('role') != 'admin':
             return redirect(url_for('auth.login'))
        
        if session.get('admin_role') not in ['Super Admin', 'Project Manager']:
            flash("Restricted Access: Project Managers only.", "danger")
            return redirect(url_for('admin.dashboard'))
            
        return f(*args, **kwargs)
    return decorated_function
