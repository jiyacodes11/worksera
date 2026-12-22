from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file, session, jsonify
from utils.auth_decorators import admin_required, hr_required, project_manager_required
from models.applicant_model import ApplicantModel
from models.employee_model import EmployeeModel
from models.task_model import TaskModel
from models.probation_model import ProbationModel
from models.leave_model import LeaveModel
from models.job_role_model import JobRoleModel
from models.role_task_template_model import RoleTaskTemplateModel
from models.enterprise_enquiry_model import EnterpriseEnquiryModel
from services.email_service import send_email
from services.offer_letter_generator import generate_offer_letter
from werkzeug.security import generate_password_hash
from datetime import datetime, timedelta
import os
import random
import string
from services.workload_service import WorkloadService
from database.db_connection import get_db_connection

admin_bp = Blueprint('admin', __name__, url_prefix='/admin')

@admin_bp.route('/dashboard')
@admin_required
def dashboard():
    role = session.get('admin_role', 'Super Admin')
    
    if role == 'HR Manager':
        # HR Real Stats
        app_count = len(ApplicantModel.get_all_applicants())
        prob_count = len(ProbationModel.get_all_probation())
        leaves = LeaveModel.get_all_leaves()
        pending_leaves = len([l for l in leaves if l['status'] == 'Pending'])
        
        stats = {
            'applicants': app_count,
            'probation': prob_count,
            'leaves': pending_leaves
        }
        
        # Calculate Total Pending for Hero Section
        total_pending = app_count + prob_count + pending_leaves
        
        return render_template('admin/dashboard_hr.html', 
                             new_applicants_count=app_count,
                             pending_leaves_count=pending_leaves,
                             probation_count=prob_count,
                             total_pending_actions=total_pending)
        
    elif role == 'Project Manager':
        # PM Real Stats
        proj_count = len(ProjectModel.get_all_projects_for_admin())
        
        # Count non-completed tasks
        all_tasks = TaskModel.get_all_tasks()
        pending_tasks = len([t for t in all_tasks if t['status'] != 'Completed'])
        
        enq_count = len(EnterpriseEnquiryModel.get_all_enquiries())
        
        stats = {
            'projects': proj_count,
            'tasks': pending_tasks,
            'enquiries': enq_count
        }
        return render_template('admin/dashboard_pm.html', stats=stats)
        
    
    return render_template('admin/dashboard.html')




@admin_bp.route('/employees')
@hr_required
def manage_employees():
    employees = EmployeeModel.get_all_employees()
    applicants = ApplicantModel.get_pending_applicants()  # Only show pending applicants
    job_roles = JobRoleModel.get_all_active_roles() # Needed for Recruit Modal
    return render_template('admin/manage_employees.html', employees=employees, applicants=applicants, job_roles=job_roles)

@admin_bp.route('/remove_employee/<int:emp_id>', methods=['POST'])
@hr_required
def remove_employee(emp_id):
    try:
        emp = EmployeeModel.get_by_id(emp_id)
        if not emp:
            flash("Employee not found.", "danger")
            return redirect(url_for('admin.manage_employees'))
            
        reason = request.form.get('reason', 'Terminated')
        
        if EmployeeModel.terminate_employee(emp_id):
            # Determine email content based on reason
            subject = "Update regarding your employment at WorksEra"
            if reason == 'Resignation':
                 body = (f"Dear {emp['full_name']},\n\n"
                        f"We have processed your resignation. Your last working day details and exit formalities "
                        f"will be shared shortly.\n\n"
                        f"We wish you all the best in your future endeavors.\n\n"
                        f"Regards,\nHR Team")
            else:
                 body = (f"Dear {emp['full_name']},\n\n"
                        f"This email is to inform you that your employment with WorksEra has been terminated effective immediately.\n"
                        f"Please contact HR regarding the handover process.\n\n"
                        f"Regards,\nHR Team")

            try:
                send_email(subject, emp['email'], body)
                flash(f"Employee {emp['full_name']} removed successfully. Email sent.", "success")
            except Exception as email_error:
                print(f"Email sending error: {email_error}")
                flash(f"Employee {emp['full_name']} removed successfully, but email could not be sent.", "warning")
        else:
            flash("Error removing employee. Please check if the employee has associated records.", "danger")
    except Exception as e:
        print(f"Error in remove_employee: {e}")
        flash(f"An error occurred while removing the employee: {str(e)}", "danger")
        
    return redirect(url_for('admin.manage_employees'))

@admin_bp.route('/recruit_applicant/<int:app_id>', methods=['POST'])
@hr_required
def recruit_applicant(app_id):
    app = ApplicantModel.get_by_id(app_id)
    if not app:
        flash("Applicant not found", "danger")
        return redirect(url_for('admin.manage_employees'))

    try:
        designation = request.form['designation']
        department = request.form['department']
        job_role_id = request.form.get('job_role_id')
        salary = float(request.form['salary'])
        recruit_type = request.form['recruit_type']
    except KeyError as e:
        flash(f"Missing required form field: {e}", "danger")
        return redirect(url_for('admin.manage_employees'))
    except ValueError:
        flash("Invalid value for Salary. Please enter a number.", "danger")
        return redirect(url_for('admin.manage_employees'))
    
    try:
        # Generate random secure password
        chars = string.ascii_letters + string.digits + "!@#$%^&*"
        raw_password = ''.join(random.choice(chars) for i in range(12))
        password_hash = generate_password_hash(raw_password, method='pbkdf2:sha256')
        
        # Create Employee
        emp_data = {
            'user_id': f"EMP{datetime.now().strftime('%Y%m%d%H%M')}", # Simple unique ID gen
            'full_name': app['full_name'],
            'email': app['email'],
            'password_hash': password_hash,
            'designation': designation,
            'department': department,
            'job_role_id': job_role_id if job_role_id else None,
            'joining_date': datetime.now().strftime('%Y-%m-%d'),
            'salary': salary,
            'must_change_password': True
        }
        
        emp_id = EmployeeModel.create_employee(emp_data)
        
        if emp_id:
            ApplicantModel.update_status(app_id, 'Hired')
            
            # Generate role-specific tasks if job_role_id is provided
            if job_role_id:
                try:
                    admin_id = session.get('admin_id', 1)  # Get admin ID from session or default to 1
                    created_tasks = RoleTaskTemplateModel.generate_tasks_for_employee(
                        emp_id, job_role_id, datetime.now().date(), admin_id
                    )
                    if created_tasks:
                        flash(f"Generated {len(created_tasks)} role-specific tasks for the new employee.", "info")
                except Exception as task_error:
                    print(f"Error generating tasks: {task_error}")
                    flash("Employee created but failed to generate role-specific tasks.", "warning")
            
            # Handle Probation
            if recruit_type == 'probation':
                try:
                    months = int(request.form['probation_months'])
                    start_date = datetime.now().date()
                    end_date = start_date + timedelta(days=months*30)
                    
                    probation_data = {
                        'employee_id': emp_id,
                        'start_date': start_date,
                        'end_date': end_date,
                        'status': 'Probation'
                    }
                    ProbationModel.create_probation(probation_data)
                    flash(f"Applicant hired on {months} months probation.", "success")
                except Exception as prob_error:
                    print(f"Error creating probation record: {prob_error}")
                    flash("Employee created but probation record failed. Please add manually.", "warning")
            else:
                flash(f"Applicant hired as Direct Recruit.", "success")
                
            
            # Send Welcome Email with Credentials
            # Generate Offer Letter
            try:
                pdf_filename = generate_offer_letter(app['full_name'], designation, salary)
                pdf_path = os.path.join(os.getcwd(), 'static', 'uploads', 'offer_letters', pdf_filename)
                
                send_email(
                    "Welcome to WorksEra - Official Offer & Login Credentials",
                    app['email'],
                    f"Dear {app['full_name']},\n\n"
                    f"Congratulations! We are thrilled to welcome you to the WorksEra team as our newest {designation}.\n\n"
                    f"Please find your official Offer Letter attached to this email.\n\n"
                    f"--- SYSTEM ACCESS ---\n"
                    f"To get you started, we have set up your employee account:\n"
                    f"Email: {app['email']}\n"
                    f"Temporary Password: {raw_password}\n\n"
                    f"--- ACTION REQUIRED ---\n"
                    f"Please log in immediately and update your password to something secure.\n\n"
                    f"We look forward to working with you!\n\n"
                    f"Warm regards,\n"
                    f"HR Team, WorksEra",
                    attachment_path=pdf_path
                )
            except Exception as email_error:
                print(f"Error sending welcome email: {email_error}")
                flash(f"Employee created successfully, but failed to send welcome email. Please send credentials manually: {raw_password}", "warning")
            
        else:
            flash("Error creating employee record.", "danger")
    
    except Exception as e:
        print(f"Error during recruitment process: {e}")
        flash(f"An error occurred during recruitment: {str(e)}", "danger")

    return redirect(url_for('admin.manage_employees'))

@admin_bp.route('/reject_applicant/<int:app_id>')
@hr_required
def reject_applicant(app_id):
    app = ApplicantModel.get_by_id(app_id)
    if app:
        ApplicantModel.update_status(app_id, 'Rejected')
        
        # Send Rejection Email
        send_email(
            "Update regarding your application at Worksera",
            app['email'],
            f"Dear {app['full_name']},\n\n"
            f"Thank you for your interest in Worksera. After careful consideration, we regret to inform you that we will not be moving forward with your application at this time.\n\n"
            f"We wish you the best in your future endeavors."
        )
        flash(f"Applicant {app['full_name']} rejected and email sent.", "warning")
    return redirect(url_for('admin.manage_employees'))

@admin_bp.route('/analyze_resume/<int:app_id>', methods=['POST'])
@hr_required
def analyze_resume(app_id):
    """
    Analyzes an applicant's resume against their applied job role.
    Returns JSON score and breakdown.
    """
    app = ApplicantModel.get_by_id(app_id)
    if not app:
        return jsonify({'error': 'Applicant not found'}), 404
        
    # Construct absolute path to resume
    resume_filename = app.get('resume_path', '').replace('uploads/resumes/', '')
    if not resume_filename:
        return jsonify({'error': 'Resume file path not found'}), 404
        
    resume_path = os.path.join(os.getcwd(), 'static', 'uploads', 'resumes', resume_filename)
    
    if not os.path.exists(resume_path):
        return jsonify({'error': 'Resume file not found on server'}), 404
        
    # Get Job Role Title
    job_role_title = "Unknown"
    if app.get('applied_for_role_id'):
         role = JobRoleModel.get_by_id(app['applied_for_role_id'])
         if role:
             job_role_title = role['title']
    
    # Fallback to fuzzy matching from existing designation/role logic if ID is missing
    if job_role_title == "Unknown" and app.get('designation'):
         job_role_title = app['designation']

    print(f"[DEBUG] Analyzing resume for applicant {app_id}")
    print(f"[DEBUG] Job Role Title: {job_role_title}")
    print(f"[DEBUG] Resume Path: {resume_path}")

    # Perform Analysis
    from services.resume_analyzer import ResumeAnalyzer
    analysis_result = ResumeAnalyzer.analyze_resume(resume_path, job_role_title)
    
    print(f"[DEBUG] Analysis Result: {analysis_result}")
    
    return jsonify(analysis_result)

@admin_bp.route('/tasks', methods=['GET', 'POST'])
@project_manager_required
def tasks():
    if request.method == 'POST':
        data = {
            'title': request.form['title'],
            'description': request.form['description'],
            'complexity': request.form['complexity'],
            'deadline': request.form['deadline'],
            'assigned_to_id': request.form['assigned_to_id'],
            'assigned_by_id': 1 # Hardcoded or from session
        }
        TaskModel.create_task(data)
        flash("Task assigned successfully", "success")
        return redirect(url_for('admin.tasks'))
        
    tasks = TaskModel.get_all_tasks()
    employees = EmployeeModel.get_all_employees()
    return render_template('admin/tasks.html', tasks=tasks, employees=employees)

@admin_bp.route('/probation')
@hr_required
def probation_tracker():
    probations = ProbationModel.get_all_probation()
    today = datetime.now().date()
    
    for p in probations:
        # Duration calculation
        p['days_remaining'] = None # Default
        if p.get('end_date'):
            end_date = p['end_date']
            # Parse if string
            if isinstance(end_date, str):
                try:
                    # Handle YYYY-MM-DD
                    end_date_obj = datetime.strptime(end_date, '%Y-%m-%d').date()
                except ValueError:
                    end_date_obj = None
            elif isinstance(end_date, date):
                end_date_obj = end_date
            else:
                end_date_obj = None

            if end_date_obj:
                 delta = (end_date_obj - today).days
                 p['days_remaining'] = delta # Can be negative if overdue
            
        # Performance Report
        stats = TaskModel.get_employee_performance(p['employee_id'])
        p['performance'] = stats

    return render_template('admin/probation_tracker.html', probations=probations)

@admin_bp.route('/probation/update/<int:p_id>', methods=['POST'])
@hr_required
def update_probation(p_id):
    action = request.form['action'] # Confirm, Extend, Terminate
    remarks = request.form.get('remarks', '')
    
    status_map = {
        'confirm': 'Confirmed',
        'extend': 'Extended',
        'terminate': 'Terminated'
    }
    
    new_status = status_map.get(action)
    if new_status:
        ProbationModel.update_status(p_id, new_status, remarks)
        flash(f"Probation status updated to {new_status}", "success")
        
    return redirect(url_for('admin.probation_tracker'))

@admin_bp.route('/leaves')
@hr_required
def leaves():
    leaves = LeaveModel.get_all_leaves()
    return render_template('admin/leaves.html', leaves=leaves)

@admin_bp.route('/approve_leave/<int:leave_id>/<action>')
@hr_required
def approve_leave(leave_id, action):
    status = 'Approved' if action == 'approve' else 'Rejected'
    LeaveModel.update_status(leave_id, status)
    flash(f"Leave {status}", "success")
    return redirect(url_for('admin.leaves'))

@admin_bp.route('/enquiries')
@project_manager_required
def enquiries():
    enquiries = EnterpriseEnquiryModel.get_all_enquiries()
    stats = EnterpriseEnquiryModel.get_enquiry_stats()
    return render_template('admin/enquiries.html', enquiries=enquiries, stats=stats)

@admin_bp.route('/enquiries/<int:enquiry_id>')
@project_manager_required
def enquiry_detail(enquiry_id):
    from datetime import date
    enquiry = EnterpriseEnquiryModel.get_by_id(enquiry_id)
    if not enquiry:
        flash("Enquiry not found", "danger")
        return redirect(url_for('admin.enquiries'))
    
    # Pass today's date for calendar min attribute
    today = date.today().strftime('%Y-%m-%d')
    return render_template('admin/enquiry_detail.html', enquiry=enquiry, get_today_date=today)

@admin_bp.route('/enquiries/<int:enquiry_id>/update-status', methods=['POST'])
@project_manager_required
def update_enquiry_status(enquiry_id):
    status = request.form['status']
    admin_notes = request.form.get('admin_notes', '')
    
    if EnterpriseEnquiryModel.update_status(enquiry_id, status, admin_notes):
        flash(f"Enquiry status updated to {status}", "success")
        
        # Send status update email to client if needed
        enquiry = EnterpriseEnquiryModel.get_by_id(enquiry_id)
        if enquiry and status in ['Contacted', 'Meeting Scheduled']:
            send_email(
                f"Update on your WorksEra enquiry - WE-{enquiry_id:06d}",
                enquiry['business_email'],
                f"Dear {enquiry['contact_person']},\n\n"
                f"We wanted to update you on your recent enquiry (Reference: WE-{enquiry_id:06d}).\n\n"
                f"Status: {status}\n\n"
                f"Our team is actively working on your request. "
                f"We will be in touch soon with next steps.\n\n"
                f"Best regards,\n"
                f"WorksEra Team"
            )
    else:
        flash("Error updating enquiry status", "danger")
    
    return redirect(url_for('admin.enquiry_detail', enquiry_id=enquiry_id))

@admin_bp.route('/enquiries/<int:enquiry_id>/schedule-meeting', methods=['POST'])
@project_manager_required
def schedule_meeting(enquiry_id):
    meeting_date = request.form['meeting_date']
    meeting_time = request.form['meeting_time']
    meeting_mode = request.form['meeting_mode']
    
    if EnterpriseEnquiryModel.schedule_meeting(enquiry_id, meeting_date, meeting_time, meeting_mode):
        enquiry = EnterpriseEnquiryModel.get_by_id(enquiry_id)
        
        # Send meeting confirmation email
        send_email(
            f"Meeting Scheduled - WorksEra Consultation",
            enquiry['business_email'],
            f"Dear {enquiry['contact_person']},\n\n"
            f"Great news! We have scheduled a consultation meeting for your project.\n\n"
            f"Meeting Details:\n"
            f"Date: {meeting_date}\n"
            f"Time: {meeting_time}\n"
            f"Mode: {meeting_mode}\n\n"
            f"Our solution architect will discuss your {enquiry['project_type']} requirements "
            f"and provide you with a detailed proposal.\n\n"
            f"If you need to reschedule, please contact us at worksera15@gmail.com\n\n"
            f"Looking forward to our discussion!\n\n"
            f"Best regards,\n"
            f"WorksEra Team"
        )
        
        flash("Meeting scheduled successfully and confirmation sent to client", "success")
        flash("Error scheduling meeting", "danger")
    
    return redirect(url_for('admin.enquiry_detail', enquiry_id=enquiry_id))

# --- API Endpoints for Ajax ---

from flask import jsonify

@admin_bp.route('/api/employees/<department>')
@admin_required
def get_employees_by_dept(department):
    employees = EmployeeModel.get_employees_by_department(department)
    data = [{
        'id': e['id'],
        'full_name': e['full_name'],
        'designation': e['designation']
    } for e in employees]
    return jsonify(data)

@admin_bp.route('/api/templates/<department>')
@admin_required
def get_templates_by_dept(department):
    templates = RoleTaskTemplateModel.get_templates_by_department(department)
    data = [{
        'id': t['id'],
        'task_title': t['task_title'],
        'task_description': t['task_description'],
        'priority': t['priority']
    } for t in templates]
    return jsonify(data)

@admin_bp.route('/api/suggest-employee/<department>/<complexity>')
@project_manager_required
def suggest_employee(department, complexity):
    candidate = WorkloadService.get_best_candidate(department, complexity)
    if candidate:
        return jsonify(candidate)
    return jsonify({'error': 'No suitable candidate found (All overloaded)'}), 404



# --- Project Management Routes ---
from models.project_model import ProjectModel

@admin_bp.route('/projects')
@project_manager_required
def projects():
    projects = ProjectModel.get_all_projects_for_admin()
    return render_template('admin/projects.html', projects=projects)

@admin_bp.route('/projects/create', methods=['POST'])
@project_manager_required
def create_project():
    data = {
        'title': request.form['title'],
        'description': request.form['description'],
        'client_name': request.form['client_name'],
        'deadline': request.form['deadline'],
        'status': 'Planning'
    }
    project_id = ProjectModel.create_project(data)
    if project_id:
        flash("Project created successfully! Now assign your team.", "success")
        return redirect(url_for('admin.project_detail', project_id=project_id))
    else:
        flash("Error creating project.", "danger")
        return redirect(url_for('admin.projects'))

@admin_bp.route('/projects/<int:project_id>')
@project_manager_required
def project_detail(project_id):
    project = ProjectModel.get_project_by_id(project_id)
    if not project:
        flash("Project not found.", "danger")
        return redirect(url_for('admin.projects'))
    
    logs = ProjectModel.get_logs(project_id) or []
    members = ProjectModel.get_members(project_id) or []
    all_employees = EmployeeModel.get_all_employees() or [] # For the "Add Member" dropdown
    
    return render_template('admin/project_detail.html', 
                         project=project, logs=logs, members=members, 
                         all_employees=all_employees)

@admin_bp.route('/projects/<int:project_id>/add_member', methods=['POST'])
@project_manager_required
def add_project_member(project_id):
    emp_id = request.form['employee_id']
    role = request.form['role_in_project']
    
    if ProjectModel.add_member(project_id, emp_id, role):
        emp_name = "Employee" # Ideally fetch name or trust simpler logging
        ProjectModel.add_log({
            'project_id': project_id,
            'log_type': 'Internal Note',
            'content': f"Added member to team: {role}",
            'created_by_id': session.get('admin_id', 1),
            'created_by_name': 'Admin' 
        })
        flash("Team member added.", "success")
    else:
        flash("Error adding member.", "danger")
    
    return redirect(url_for('admin.project_detail', project_id=project_id))

@admin_bp.route('/projects/<int:project_id>/add_log', methods=['POST'])
@project_manager_required
def add_project_log(project_id):
    log_type = request.form['log_type']
    content = request.form['content']
    
    # If status update, change project status too
    if log_type == 'Status Update':
        new_status = request.form.get('new_status')
        if new_status:
            ProjectModel.update_status(project_id, new_status)
            content = f"Status changed to {new_status}: {content}"
    
    # Get admin username from session
    admin_id = session.get('admin_id', 1)
    admin_username = session.get('admin_username', 'Admin')
    
    log_data = {
        'project_id': project_id,
        'log_type': log_type,
        'content': content,
        'created_by_id': admin_id,
        'created_by_name': admin_username
    }
    
    ProjectModel.add_log(log_data)
    flash("Log entry added.", "success")
    return redirect(url_for('admin.project_detail', project_id=project_id))

# --- Payroll Routes (Replaces HR Analytics) ---
@admin_bp.route('/payroll')
@hr_required
def payroll_dashboard():
    """Payroll dashboard - view and manage employee salaries"""
    from models.payroll_model import PayrollModel
    from services.payroll_service import PayrollService
    
    # Get current month/year or from query params
    month = request.args.get('month', PayrollService.get_current_month_year()[0])
    year = int(request.args.get('year', PayrollService.get_current_month_year()[1]))
    
    # Get payroll records for selected month
    payroll_records = PayrollModel.get_payroll_by_month(month, year)
    
    # Get summary statistics
    summary = PayrollService.get_payroll_summary(month, year)
    
    # Get month and year options for dropdown
    months = PayrollService.get_month_options()
    years = PayrollService.get_year_options()
    
    return render_template('admin/payroll.html',
                         payroll_records=payroll_records,
                         summary=summary,
                         selected_month=month,
                         selected_year=year,
                         months=months,
                         years=years)

@admin_bp.route('/payroll/generate', methods=['POST'])
@hr_required
def generate_payroll():
    """Generate payroll for all employees for selected month"""
    from services.payroll_service import PayrollService
    
    month = request.form.get('month')
    year = int(request.form.get('year'))
    
    # Process payroll for all employees
    results = PayrollService.process_monthly_payroll(month, year)
    
    if results:
        flash(f"Payroll generated successfully! Processed: {results['processed']}, Failed: {results['failed']}", "success")
    else:
        flash("Error generating payroll", "danger")
    
    return redirect(url_for('admin.payroll_dashboard', month=month, year=year))

@admin_bp.route('/update_employee/<int:emp_id>', methods=['POST'])
@hr_required
def update_employee(emp_id):
    # Get current employee data before update
    emp = EmployeeModel.get_by_id(emp_id)
    if not emp:
        flash("Employee not found", "danger")
        return redirect(url_for('admin.manage_employees'))
    
    old_name = emp['full_name']
    old_email = emp['email']
    
    # Get new data from form
    full_name = request.form['full_name']
    email = request.form['email']
    password = request.form.get('password')
    
    password_hash = None
    password_changed = False
    if password:
        password_hash = generate_password_hash(password, method='pbkdf2:sha256')
        password_changed = True
    
    # Update employee details
    if EmployeeModel.update_employee_details(emp_id, full_name, email, password_hash):
        flash(f"Details updated for {full_name}", "success")
        
        # Send notification email about changes
        changes = []
        if old_name != full_name:
            changes.append(f"Name: {old_name} → {full_name}")
        if old_email != email:
            changes.append(f"Email: {old_email} → {email}")
        if password_changed:
            changes.append("Password: Updated")
        
        if changes:
            # Send to new email address
            subject = "Your WorksEra Account Details Have Been Updated"
            body = f"""Dear {full_name},

This is to inform you that your account details have been updated by HR.

Your updated account information:
  • Name: {full_name}
  • Email: {email}
  • Password: {password if password_changed else 'Unchanged'}

If you did not request these changes or have any concerns, please contact HR immediately.

Best regards,
HR Team - WorksEra"""
            
            try:
                send_email(subject, email, body)
            except Exception as e:
                print(f"Error sending notification email: {e}")
    else:
        flash("Error updating employee details", "danger")
        
    return redirect(url_for('admin.manage_employees'))



@admin_bp.route('/payroll/employee/<int:emp_id>')
@hr_required
def payroll_employee_details(emp_id):
    """View payroll history and details for a specific employee"""
    from models.payroll_model import PayrollModel
    
    employee = EmployeeModel.get_by_id(emp_id)
    if not employee:
        flash("Employee not found", "danger")
        return redirect(url_for('admin.payroll_dashboard'))
    
    # Get payroll history (all records)
    payroll_history = PayrollModel.get_employee_payroll_history(emp_id, limit=999)
    
    # Add month names to each record
    month_names = {
        '01': 'January', '02': 'February', '03': 'March', '04': 'April',
        '05': 'May', '06': 'June', '07': 'July', '08': 'August',
        '09': 'September', '10': 'October', '11': 'November', '12': 'December'
    }
    
    for record in payroll_history:
        record['month_name'] = month_names.get(record['month'], record['month'])
    
    return render_template('admin/payroll_details.html',
                         employee=employee,
                         payroll_history=payroll_history)

@admin_bp.route('/payroll/slip/<int:payroll_id>')
@hr_required
def download_salary_slip(payroll_id):
    """Download salary slip PDF for a payroll record"""
    from models.payroll_model import PayrollModel
    from services.payroll_service import PayrollService
    from fpdf import FPDF
    import io
    
    # Get payroll record
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT p.*, e.full_name, e.designation, e.department, e.user_id
        FROM payroll_records p
        JOIN employees e ON p.employee_id = e.id
        WHERE p.id = ?
    """, (payroll_id,))
    record = cursor.fetchone()
    conn.close()
    
    if not record:
        flash("Payroll record not found", "danger")
        return redirect(url_for('admin.payroll_dashboard'))
    
    # Generate PDF
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", "B", 16)
    
    # Header
    pdf.cell(0, 10, "WORKSERA - SALARY SLIP", ln=True, align="C")
    pdf.set_font("Arial", "", 12)
    pdf.cell(0, 10, f"Month: {record['month']}/{record['year']}", ln=True, align="C")
    pdf.ln(10)
    
    # Employee Details
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, f"Employee: {record['full_name']}", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(0, 6, f"Employee ID: {record['user_id']}", ln=True)
    pdf.cell(0, 6, f"Designation: {record['designation']}", ln=True)
    pdf.cell(0, 6, f"Department: {record['department']}", ln=True)
    pdf.ln(10)
    
    # Earnings
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "EARNINGS:", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(100, 6, "Base Salary:", border=0)
    pdf.cell(0, 6, f"Rs. {PayrollService.format_indian_number(record['base_salary'])}", ln=True)
    
    if not record['is_special_user']:
        pdf.cell(100, 6, "Performance Bonus:", border=0)
        pdf.cell(0, 6, f"Rs. {PayrollService.format_indian_number(record['bonus_amount'])}", ln=True)
    
    pdf.set_font("Arial", "B", 11)
    gross = record['base_salary'] + record['bonus_amount']
    pdf.cell(100, 6, "Gross Salary:", border=0)
    pdf.cell(0, 6, f"Rs. {PayrollService.format_indian_number(gross)}", ln=True)
    pdf.ln(5)
    
    # Deductions
    pdf.set_font("Arial", "B", 12)
    pdf.cell(0, 8, "DEDUCTIONS:", ln=True)
    pdf.set_font("Arial", "", 11)
    pdf.cell(100, 6, "Provident Fund (12%):", border=0)
    pdf.cell(0, 6, f"Rs. {PayrollService.format_indian_number(record['pf_deduction'])}", ln=True)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(100, 6, "Total Deductions:", border=0)
    pdf.cell(0, 6, f"Rs. {PayrollService.format_indian_number(record['pf_deduction'])}", ln=True)
    pdf.ln(10)
    
    # Net Salary
    pdf.set_font("Arial", "B", 14)
    pdf.cell(100, 10, "NET SALARY:", border=0)
    pdf.cell(0, 10, f"Rs. {PayrollService.format_indian_number(record['final_salary'])}", ln=True)
    
    if not record['is_special_user']:
        pdf.ln(10)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 8, "Performance Summary:", ln=True)
        pdf.set_font("Arial", "", 11)
        pdf.cell(0, 6, f"High Priority Tasks: {record['high_tasks_completed']}", ln=True)
        pdf.cell(0, 6, f"Medium Priority Tasks: {record['medium_tasks_completed']}", ln=True)
        pdf.cell(0, 6, f"Low Priority Tasks: {record['low_tasks_completed']}", ln=True)
        pdf.cell(0, 6, f"Performance Score: {record['performance_score']}", ln=True)
    
    # Output PDF
    pdf_output = pdf.output(dest='S').encode('latin1')
    
    return send_file(
        io.BytesIO(pdf_output),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"salary_slip_{record['user_id']}_{record['month']}_{record['year']}.pdf"
    )


# --- PM Analytics Routes ---
@admin_bp.route('/pm/analytics')
@project_manager_required
def pm_analytics_list():
    employees = EmployeeModel.get_all_employees()
    analytics_data = []
    
    for emp in employees:
        # Get Active Projects Count (keep this useful metric)
        projects = ProjectModel.get_projects_by_employee(emp['id'])
        active_projects_count = len([p for p in projects if p['status'] != 'Completed'])
        
        # Get Task Stats
        stats = TaskModel.get_employee_performance(emp['id'])
        
        analytics_data.append({
            'id': emp['id'],
            'full_name': emp['full_name'],
            'designation': emp['designation'],
            'active_projects': active_projects_count,
            'total_tasks': stats['total'],
            'completed_tasks': stats['completed'],
            'efficiency': stats['rate']
        })
    
    # --- Advanced Analytics (Refined Suite) ---
    from services.graph_service import GraphService
    analytics_graphs = {
        # Keep Recent Payroll Graphs
        'payroll_growth': GraphService.generate_payroll_growth_vs_workforce(date_range='all'),
        'dept_efficiency': GraphService.generate_dept_efficiency(date_range='all'),
        
        # Add New Requested Graphs
        'workforce_attrition': GraphService.generate_workforce_attrition(date_range='all'),
        'payroll_efficiency_trend': GraphService.generate_payroll_efficiency_trend(date_range='all'),
        'workload_imbalance': GraphService.generate_workload_imbalance(date_range='all'),
        'burnout_risk': GraphService.generate_burnout_risk(date_range='all')
    }

    return render_template('admin/pm_analytics.html', analytics_data=analytics_data, analytics_graphs=analytics_graphs)

@admin_bp.route('/pm/analytics/report/<int:emp_id>')
@project_manager_required
def pm_analytics_report(emp_id):
    employee = EmployeeModel.get_by_id(emp_id)
    if not employee:
        flash("Employee not found", "danger")
        return redirect(url_for('admin.pm_analytics_list'))
        
    stats = TaskModel.get_employee_performance(emp_id)
    
    # Fetch Data for Chart.js
    from services.graph_service import GraphService
    # Status: All Time (as per UI badge)
    status_data = GraphService.get_employee_status_data(emp_id, month_filter=False)
    # Complexity: Current Month (as per user request)
    complexity_data = GraphService.get_employee_complexity_data(emp_id, month_filter=True)
    
    return render_template('admin/pm_analytics_report.html', 
                         employee=employee, stats=stats, 
                         status_data=status_data, complexity_data=complexity_data)

@admin_bp.route('/pm/analytics/project/<int:project_id>')
@project_manager_required
def pm_project_report(project_id):
    project = ProjectModel.get_project_by_id(project_id)
    if not project:
        flash("Project not found", "danger")
        return redirect(url_for('admin.pm_analytics_list'))
        
    # Get stats for all members in this project
    member_stats = TaskModel.get_project_stats(project_id)
    
    # Prepare Graph Data: Names and Contributions (Logs) - UPDATED METRIC
    labels = [m['full_name'] for m in member_stats]
    data_points = [m['contributions'] for m in member_stats] # Was 'completed_tasks'
    
    # Calculate Aggregate Metrics for the Dashboard
    total_tasks = sum(m['total_tasks'] for m in member_stats)
    completed = sum(m['completed_tasks'] for m in member_stats)
    total_contributions = sum(m['contributions'] for m in member_stats)
    percent_complete = round((completed / total_tasks * 100), 1) if total_tasks > 0 else 0
    
    metrics = {
        'total_tasks': total_tasks,
        'completed': completed,
        'total_contributions': total_contributions,
        'percent_complete': percent_complete
    }
    
    # Generate Graph
    from services.graph_service import GraphService
    graph_data = GraphService.generate_contribution_velocity_chart(labels, data_points)
    
    return render_template('admin/pm_project_report.html', 
                         project=project, stats=member_stats, graph_data=graph_data, metrics=metrics)

@admin_bp.route('/pm/analytics/report/<int:emp_id>/download')
@project_manager_required
def download_employee_analytics_pdf(emp_id):
    """Download employee analytics report as PDF"""
    from fpdf import FPDF
    import io
    from datetime import datetime
    
    employee = EmployeeModel.get_by_id(emp_id)
    if not employee:
        flash("Employee not found", "danger")
        return redirect(url_for('admin.pm_analytics_list'))
    
    stats = TaskModel.get_employee_performance(emp_id)
    
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Header with company branding
    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(31, 79, 163)  # Blue color
    pdf.cell(0, 15, "WORKSERA", ln=True, align="C")
    
    pdf.set_font("Arial", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Employee Performance Analytics Report", ln=True, align="C")
    pdf.ln(5)
    
    # Report metadata
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 6, f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", ln=True, align="R")
    pdf.ln(10)
    
    # Employee Information Section
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "Employee Information", ln=True, fill=True)
    pdf.ln(3)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Name:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(employee.get('full_name', 'N/A')), ln=True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Employee ID:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(employee.get('user_id', employee.get('id', 'N/A'))), ln=True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Designation:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(employee.get('designation', 'N/A')), ln=True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Department:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(employee.get('department', 'N/A')), ln=True)
    pdf.ln(10)
    
    # Performance Metrics Section
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "Performance Metrics", ln=True, fill=True)
    pdf.ln(3)
    
    # Task Statistics
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(31, 79, 163)
    pdf.cell(0, 8, "Task Completion Summary", ln=True)
    pdf.ln(2)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    
    # Create a table-like structure
    pdf.cell(90, 8, "Total Tasks Assigned:", border=1)
    pdf.cell(90, 8, str(stats['total']), border=1, ln=True, align="C")
    
    pdf.cell(90, 8, "Tasks Completed:", border=1)
    pdf.set_text_color(16, 185, 129)  # Green
    pdf.cell(90, 8, str(stats['completed']), border=1, ln=True, align="C")
    
    pdf.set_text_color(0, 0, 0)
    pdf.cell(90, 8, "Tasks Pending:", border=1)
    pdf.set_text_color(239, 68, 68)  # Red
    pdf.cell(90, 8, str(stats['pending']), border=1, ln=True, align="C")
    
    pdf.set_text_color(0, 0, 0)
    pdf.cell(90, 8, "Completion Rate:", border=1)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(31, 79, 163)
    pdf.cell(90, 8, f"{stats['rate']}%", border=1, ln=True, align="C")
    
    pdf.ln(10)
    
    # Performance Analysis
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(31, 79, 163)
    pdf.cell(0, 8, "Performance Analysis", ln=True)
    pdf.ln(2)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    
    # Determine performance level
    if stats['rate'] >= 80:
        performance_level = "Excellent"
        performance_color = (16, 185, 129)
    elif stats['rate'] >= 60:
        performance_level = "Good"
        performance_color = (59, 130, 246)
    elif stats['rate'] >= 40:
        performance_level = "Average"
        performance_color = (245, 158, 11)
    else:
        performance_level = "Needs Improvement"
        performance_color = (239, 68, 68)
    
    pdf.cell(50, 8, "Performance Level:", border=0)
    pdf.set_text_color(*performance_color)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, performance_level, ln=True)
    
    pdf.ln(15)
    
    # Footer
    pdf.set_y(-30)
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 5, "This is a computer-generated document. No signature is required.", ln=True, align="C")
    pdf.cell(0, 5, "For queries, contact: admin@worksera.com", ln=True, align="C")
    
    # Output PDF
    pdf_output = pdf.output(dest='S').encode('latin1')
    
    return send_file(
        io.BytesIO(pdf_output),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"employee_analytics_{employee.get('user_id', employee.get('id', 'emp'))}_{datetime.now().strftime('%Y%m%d')}.pdf"
    )

@admin_bp.route('/pm/analytics/project/<int:project_id>/download')
@project_manager_required
def download_project_analytics_pdf(project_id):
    """Download project analytics report as PDF"""
    from fpdf import FPDF
    import io
    from datetime import datetime
    
    project = ProjectModel.get_project_by_id(project_id)
    if not project:
        flash("Project not found", "danger")
        return redirect(url_for('admin.pm_analytics_list'))
    
    member_stats = TaskModel.get_project_stats(project_id)
    
    # Calculate metrics
    total_tasks = sum(m['total_tasks'] for m in member_stats)
    completed = sum(m['completed_tasks'] for m in member_stats)
    total_contributions = sum(m['contributions'] for m in member_stats)
    percent_complete = round((completed / total_tasks * 100), 1) if total_tasks > 0 else 0
    
    # Create PDF
    pdf = FPDF()
    pdf.add_page()
    
    # Header with company branding
    pdf.set_font("Arial", "B", 20)
    pdf.set_text_color(31, 79, 163)
    pdf.cell(0, 15, "WORKSERA", ln=True, align="C")
    
    pdf.set_font("Arial", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Project Analytics Report", ln=True, align="C")
    pdf.ln(5)
    
    # Report metadata
    pdf.set_font("Arial", "I", 9)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 6, f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", ln=True, align="R")
    pdf.ln(10)
    
    # Project Information Section
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "Project Information", ln=True, fill=True)
    pdf.ln(3)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Project Name:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(project.get('title', 'N/A')), ln=True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Client:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(project.get('client_name', 'N/A')), ln=True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Status:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(project.get('status', 'N/A')), ln=True)
    
    pdf.set_font("Arial", "", 11)
    pdf.cell(50, 7, "Deadline:", border=0)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 7, str(project.get('deadline', 'N/A')), ln=True)
    pdf.ln(10)
    
    # Project Metrics Section
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "Project Metrics", ln=True, fill=True)
    pdf.ln(3)
    
    pdf.set_font("Arial", "", 11)
    
    # Metrics table
    pdf.cell(90, 8, "Completion Progress:", border=1)
    pdf.set_font("Arial", "B", 11)
    pdf.set_text_color(31, 79, 163)
    pdf.cell(90, 8, f"{percent_complete}%", border=1, ln=True, align="C")
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(90, 8, "Total Contributions:", border=1)
    pdf.cell(90, 8, str(total_contributions), border=1, ln=True, align="C")
    
    pdf.cell(90, 8, "Team Size:", border=1)
    pdf.cell(90, 8, str(len(member_stats)), border=1, ln=True, align="C")
    
    pdf.ln(10)
    
    # Team Members Section
    pdf.set_fill_color(240, 242, 245)
    pdf.set_font("Arial", "B", 14)
    pdf.set_text_color(0, 0, 0)
    pdf.cell(0, 10, "Team Performance Matrix", ln=True, fill=True)
    pdf.ln(3)
    
    # Table header
    pdf.set_fill_color(31, 79, 163)
    pdf.set_text_color(255, 255, 255)
    pdf.set_font("Arial", "B", 10)
    pdf.cell(70, 8, "Team Member", border=1, fill=True)
    pdf.cell(50, 8, "Role", border=1, fill=True)
    pdf.cell(35, 8, "Tasks", border=1, fill=True, align="C")
    pdf.cell(35, 8, "Contributions", border=1, fill=True, ln=True, align="C")
    
    # Table rows
    pdf.set_text_color(0, 0, 0)
    pdf.set_font("Arial", "", 9)
    
    for member in member_stats:
        pdf.cell(70, 7, str(member.get('full_name', 'N/A'))[:30], border=1)
        pdf.cell(50, 7, str(member.get('role', 'N/A'))[:20], border=1)
        pdf.cell(35, 7, f"{member.get('completed_tasks', 0)}/{member.get('total_tasks', 0)}", border=1, align="C")
        pdf.cell(35, 7, str(member.get('contributions', 0)), border=1, ln=True, align="C")
    
    pdf.ln(10)
    
    # Project Status Assessment
    pdf.set_font("Arial", "B", 12)
    pdf.set_text_color(31, 79, 163)
    pdf.cell(0, 8, "Project Status Assessment", ln=True)
    pdf.ln(2)
    
    pdf.set_font("Arial", "", 11)
    pdf.set_text_color(0, 0, 0)
    
    if percent_complete >= 80:
        status_text = "On Track - Excellent Progress"
        status_color = (16, 185, 129)
    elif percent_complete >= 50:
        status_text = "On Track - Good Progress"
        status_color = (59, 130, 246)
    elif percent_complete >= 25:
        status_text = "Needs Attention"
        status_color = (245, 158, 11)
    else:
        status_text = "Critical - Immediate Action Required"
        status_color = (239, 68, 68)
    
    pdf.cell(50, 8, "Overall Status:", border=0)
    pdf.set_text_color(*status_color)
    pdf.set_font("Arial", "B", 11)
    pdf.cell(0, 8, status_text, ln=True)
    
    # Footer
    pdf.set_y(-30)
    pdf.set_font("Arial", "I", 8)
    pdf.set_text_color(150, 150, 150)
    pdf.cell(0, 5, "This is a computer-generated document. No signature is required.", ln=True, align="C")
    pdf.cell(0, 5, "For queries, contact: admin@worksera.com", ln=True, align="C")
    
    # Output PDF
    pdf_output = pdf.output(dest='S').encode('latin1')
    
    return send_file(
        io.BytesIO(pdf_output),
        mimetype='application/pdf',
        as_attachment=True,
        download_name=f"project_analytics_{project.get('title', 'project').replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.pdf"
    )

# ---------------------------------------------------------------------
# PM ANALYTICS GRAPH API
# ---------------------------------------------------------------------
@admin_bp.route('/pm/analytics/graph/<graph_type>')
@project_manager_required
def get_analytics_graph(graph_type):
    """
    API endpoint to get specific graph with filters
    Query Params: date_range (all, recent)
    """
    date_range = request.args.get('date_range', 'all')
    from services.graph_service import GraphService
    
    graph_map = {
        'payroll_growth': GraphService.generate_payroll_growth_vs_workforce,
        'dept_efficiency': GraphService.generate_dept_efficiency,
        'workforce_attrition': GraphService.generate_workforce_attrition,
        'payroll_efficiency_trend': GraphService.generate_payroll_efficiency_trend,
        'workload_imbalance': GraphService.generate_workload_imbalance,
        'burnout_risk': GraphService.generate_burnout_risk
    }
    
    if graph_type not in graph_map:
        return jsonify({'error': 'Invalid graph type'}), 400
        
    try:
        # Generate graph with filter
        graph_data = graph_map[graph_type](date_range=date_range)
        
        if not graph_data:
            return jsonify({'image': None, 'status': 'no_data'})
            
        return jsonify({'image': graph_data, 'status': 'success'})
    except Exception as e:
        print(f"Graph API Error: {e}")
        return jsonify({'error': str(e)}), 500