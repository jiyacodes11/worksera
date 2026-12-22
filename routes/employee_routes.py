from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from utils.auth_decorators import employee_required
from models.task_model import TaskModel
from models.leave_model import LeaveModel
from models.chatbot_model import ChatbotModel
from services.chatbot_service import ChatbotService
from services.graph_service import GraphService
from datetime import datetime, timedelta

employee_bp = Blueprint('employee', __name__, url_prefix='/employee')

def generate_weekly_schedule(tasks):
    """Generate rolling 6-day schedule starting from today"""
    today = datetime.now().date()
    
    # Initialize schedule list for next 6 days
    schedule = []
    for i in range(6):
        current_day = today + timedelta(days=i)
        schedule.append({
            'date': current_day,
            'day_name': current_day.strftime('%A'),
            'display_date': current_day.strftime('%b %d'),
            'tasks': []
        })
    
    # Organize tasks by deadline date
    for task in tasks:
        if task['deadline'] and task['status'] != 'Completed':
            try:
                # Parse deadline (handle 'YYYY-MM-DD HH:MM:SS' or 'YYYY-MM-DDTHH:MM')
                deadline_str = task['deadline']
                if 'T' in deadline_str:
                    deadline_str = deadline_str.replace('T', ' ')
                
                # Truncate to YYYY-MM-DD for date extraction AND display
                task_date_str = deadline_str.split(' ')[0]
                task_date = datetime.strptime(task_date_str, '%Y-%m-%d').date()
                
                # Check if task falls within our rolling window (Today -> Today+5)
                delta_days = (task_date - today).days
                if 0 <= delta_days < 6:
                    # Update the task's deadline to be Date Only for cleaner display
                    task['deadline'] = task_date_str 
                    schedule[delta_days]['tasks'].append(task)
                    
            except (ValueError, TypeError):
                continue
    
    return schedule

@employee_bp.route('/dashboard')
@employee_required
def dashboard():
    emp_id = session.get('user_id')
    
    # 4. Assigned Projects
    all_projects = ProjectModel.get_projects_by_employee(emp_id)
    # Filter only active projects for the dashboard view
    active_projects = [p for p in all_projects if p['status'] != 'Completed']
    
    # Get tasks and generate weekly schedule
    all_tasks = TaskModel.get_tasks_for_employee(emp_id)
    weekly_schedule = generate_weekly_schedule(all_tasks)
    
    return render_template('employee/dashboard.html', 
                          projects=active_projects,
                          weekly_schedule=weekly_schedule,
                          tasks=all_tasks)



@employee_bp.route('/tasks')
@employee_required
def tasks():
    emp_id = session.get('user_id')
    my_tasks = TaskModel.get_tasks_for_employee(emp_id)
    return render_template('employee/tasks.html', tasks=my_tasks)

@employee_bp.route('/update_task/<int:task_id>', methods=['POST'])
@employee_required
def update_task(task_id):
    status = request.form['status']
    TaskModel.update_status(task_id, status)
    flash("Task updated", "success")
    return redirect(url_for('employee.tasks'))

@employee_bp.route('/leave', methods=['GET', 'POST'])
@employee_required
def leave():
    if request.method == 'POST':
        data = {
            'employee_id': session.get('user_id'),
            'leave_type': request.form['leave_type'],
            'start_date': request.form['start_date'],
            'end_date': request.form['end_date'],
            'reason': request.form['reason']
        }
        LeaveModel.apply_leave(data)
        flash("Leave application submitted", "success")
        return redirect(url_for('employee.leave'))
        
    my_leaves = LeaveModel.get_employee_leaves(session.get('user_id'))
    return render_template('employee/leave.html', leaves=my_leaves)

@employee_bp.route('/chatbot', methods=['GET', 'POST'])
@employee_required
def chatbot():
    response = None
    query = None
    if request.method == 'POST':
        query = request.form['query']
        response = ChatbotService.get_response(query)
        if "support ticket" in response:
            ChatbotModel.create_ticket(session.get('user_id'), query)
            
    return render_template('employee/chatbot.html', response=response, query=query)

from werkzeug.security import check_password_hash, generate_password_hash
from models.employee_model import EmployeeModel

@employee_bp.route('/change_password', methods=['POST'])
@employee_required
def change_password():
    current_password = request.form['current_password']
    new_password = request.form['new_password']
    confirm_password = request.form['confirm_password']
    
    emp_id = session.get('user_id')
    emp = EmployeeModel.get_by_id(emp_id)
    
    if not emp:
        flash("Employee not found.", "danger")
        return redirect(url_for('employee.dashboard'))
        
    if new_password != confirm_password:
        flash("New passwords do not match.", "danger")
        return redirect(url_for('employee.dashboard'))
        
    if not check_password_hash(emp['password_hash'], current_password):
        flash("Incorrect current password.", "danger")
        return redirect(url_for('employee.dashboard'))
        
    new_hash = generate_password_hash(new_password)
    if EmployeeModel.update_password(emp_id, new_hash):
        flash("Password updated successfully. Please login again.", "success")
        return redirect(url_for('auth.logout'))
    else:
        flash("Error updating password.", "danger")
        return redirect(url_for('employee.dashboard'))

# --- Employee Project Routes ---
from models.project_model import ProjectModel

@employee_bp.route('/projects/<int:project_id>')
@employee_required
def project_workspace(project_id):
    emp_id = session.get('user_id')
    project = ProjectModel.get_project_by_id(project_id)
    
    # Check if employee is member of this project
    is_member = False
    members = ProjectModel.get_members(project_id)
    for m in members:
        if m['employee_id'] == emp_id:
            is_member = True
            break
            
    if not is_member:
        flash("You are not a member of this project.", "danger")
        return redirect(url_for('employee.dashboard'))
        
    logs = ProjectModel.get_logs(project_id)
    return render_template('employee/project_workspace.html', project=project, logs=logs, members=members)

@employee_bp.route('/projects/<int:project_id>/update', methods=['POST'])
@employee_required
def post_project_update(project_id):
    content = request.form['content']
    # Employees mainly post 'Status Update' (their own work) or 'Internal Note'
    # Let's generalize as "Work Update" for simplicity or allow selection
    
    log_data = {
        'project_id': project_id,
        'log_type': 'Internal Note', # Defaulting to Note for general updates
        'content': f"Work Update: {content}",
        'created_by_id': session.get('user_id'),
        'created_by_name': session.get('name', 'Employee') 
    }
    
    ProjectModel.add_log(log_data)
    flash("Update posted to project timeline.", "success")
    return redirect(url_for('employee.project_workspace', project_id=project_id))

@employee_bp.route('/projects')
@employee_required
def projects():
    emp_id = session.get('user_id')
    all_projects = ProjectModel.get_projects_by_employee(emp_id)
    # Filter only active projects
    active_projects = [p for p in all_projects if p['status'] != 'Completed']
    return render_template('employee/projects.html', projects=active_projects)
