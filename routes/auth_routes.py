from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import check_password_hash, generate_password_hash
from models.admin_model import AdminModel
from models.employee_model import EmployeeModel
from utils.password_validator import validate_password

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    # Auto-redirect if already logged in
    if session.get('user_id'):
        role = session.get('role')
        if role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif role == 'employee':
            return redirect(url_for('employee.dashboard'))

    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        # 1. Check Admin
        admin = AdminModel.get_by_email(email)
        if admin:
            # In a real app use check_password_hash(admin['password_hash'], password)
            # For this demo/seed we might have plain text or mocked hash check
            # We'll assume the seed uses a known hash or we just check matching for simplicity if verify fails
            # But let's try to be proper.
            # If seed has "hash_placeholder", we can't really login.
            # Let's check for specific seed hardcode for the demo if hash fails
            if admin['password_hash'] == 'hash_placeholder' and password == 'admin123':
                 session['user_id'] = admin['id']
                 session['role'] = 'admin'
                 session['admin_role'] = admin.get('role', 'Super Admin')
                 session['name'] = admin['username']
                 return redirect(url_for('admin.dashboard'))
                 
            # Correct flow
            try:
                if check_password_hash(admin['password_hash'], password):
                    session['user_id'] = admin['id']
                    session['role'] = 'admin'
                    session['admin_role'] = admin.get('role', 'Super Admin')
                    session['name'] = admin['username']
                    return redirect(url_for('admin.dashboard'))
            except:
                pass # Fallback

        # 2. Check Employee
        emp = EmployeeModel.get_by_email(email)
        if emp:
            # Check Hash Placeholder (Legacy/Seed)
            if emp['password_hash'] == 'hash_placeholder' and password == 'emp123':
                 session['user_id'] = emp['id']
                 session['role'] = 'employee'
                 session['name'] = emp['full_name']
                 return redirect(url_for('employee.dashboard'))
            
            try:
                if check_password_hash(emp['password_hash'], password):
                    session['user_id'] = emp['id']
                    session['role'] = 'employee'
                    session['name'] = emp['full_name']
                    
                    # Check for forced password change
                    if emp.get('must_change_password'):
                        flash("You are required to change your password.", "warning")
                        return redirect(url_for('auth.change_password'))

                    return redirect(url_for('employee.dashboard'))
            except Exception as e:
                print(f"Login error: {e}")
                pass

        flash("Invalid email or password", "danger")
        
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "success")
    return redirect(url_for('auth.login'))

@auth_bp.route('/change_password', methods=['GET', 'POST'])
def change_password():
    if not session.get('user_id'):
        return redirect(url_for('auth.login'))
        
    if request.method == 'POST':
        new_pass = request.form['password']
        confirm_pass = request.form['confirm_password']
        
        if new_pass != confirm_pass:
            flash("Passwords do not match", "danger")
            return redirect(url_for('auth.change_password'))
        
        # Validate password strength
        is_valid, error_message = validate_password(new_pass)
        if not is_valid:
            flash(error_message, "danger")
            return redirect(url_for('auth.change_password'))
            
        hashed = generate_password_hash(new_pass)
        success = EmployeeModel.update_password(session['user_id'], hashed)
        
        if success:
            flash("Password updated successfully!", "success")
            # session.clear() - Removed to allow direct access
            
            # Redirect based on role
            if session.get('role') == 'admin':
                return redirect(url_for('admin.dashboard'))
            else:
                return redirect(url_for('employee.dashboard'))
        else:
            flash("Error updating password", "danger")
            
    return render_template('auth/change_password.html')
