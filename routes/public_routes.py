from flask import Blueprint, render_template, request, flash, redirect, url_for, current_app, session
from werkzeug.utils import secure_filename
from models.applicant_model import ApplicantModel
from models.job_role_model import JobRoleModel
from models.enterprise_enquiry_model import EnterpriseEnquiryModel
from services.email_service import send_email
import os
from collections import defaultdict

public_bp = Blueprint('public', __name__)

@public_bp.before_request
def restrict_public_access():
    """Redirect logged-in users to their dashboard"""
    if 'user_id' in session:
        role = session.get('role')
        if role == 'admin':
            return redirect(url_for('admin.dashboard'))
        elif role == 'employee':
            return redirect(url_for('employee.dashboard'))

@public_bp.route('/')
def home():
    return render_template('public/home.html')

@public_bp.route('/about')
def about():
    return render_template('public/about.html')

@public_bp.route('/contact')
def contact():
    return render_template('public/contact.html')

@public_bp.route('/enterprise')
def enterprise():
    return render_template('public/enterprise.html')

@public_bp.route('/privacy-policy')
def privacy_policy():
    return render_template('public/privacy_policy.html')

@public_bp.route('/terms-of-service')
def terms_of_service():
    return render_template('public/terms_of_service.html')

@public_bp.route('/careers', methods=['GET', 'POST'])
def careers():
    if request.method == 'POST':
        full_name = request.form['full_name']
        email = request.form['email']
        phone = request.form['phone']
        applied_for_role_id = request.form.get('applied_for_role_id')
        resume = request.files['resume']
        
        if resume:
            filename = secure_filename(resume.filename)
            # Prepend timestamp or unique ID in real app to avoid overwrite
            save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], 'resumes', filename)
            resume.save(save_path)
            
            # Save relative path to DB
            rel_path = f"uploads/resumes/{filename}"
            
            data = {
                'full_name': full_name,
                'email': email,
                'phone': phone,
                'resume_path': rel_path,
                'applied_for_role_id': applied_for_role_id if applied_for_role_id else None
            }
            result = ApplicantModel.create_applicant(data)
            
            if result == 'DUPLICATE_EMAIL':
                flash(f"An application with email {email} already exists in our system. If you've applied before, please contact HR for updates.", "warning")
            elif result:
                flash("Application submitted successfully! We'll review your resume and get back to you soon.", "success")
            else:
                flash("There was an error submitting your application. Please try again or contact support.", "danger")
            
            return redirect(url_for('public.careers'))
    
    # GET request - show all job roles
    all_roles = JobRoleModel.get_all_active_roles()
    departments = JobRoleModel.get_all_departments()
    
    # Group roles by department
    roles_by_department = defaultdict(list)
    for role in all_roles:
        roles_by_department[role['department']].append(role)
    
    return render_template('public/careers.html', 
                         roles_by_department=dict(roles_by_department),
                         departments=departments)

@public_bp.route('/enterprise-enquiry', methods=['POST'])
def enterprise_enquiry():
    """Handle enterprise enquiry submission with comprehensive validation"""
    try:
        # 3️⃣ Data Structures - Collect form data into dictionary
        data = {
            'company_name': request.form.get('company_name', '').strip(),
            'contact_person': request.form.get('contact_person', '').strip(),
            'job_title': request.form.get('job_title', '').strip(),
            'company_size': request.form.get('company_size', '').strip(),
            'business_email': request.form.get('business_email', '').strip().lower(),
            'phone_number': request.form.get('phone_number', '').strip(),
            'industry': request.form.get('industry', '').strip(),
            'project_type': request.form.get('project_type', '').strip(),
            'budget_range': request.form.get('budget_range', '').strip(),
            'timeline': request.form.get('timeline', '').strip(),
            'requirement_description': request.form.get('requirement_description', '').strip(),
            'current_tech': request.form.get('current_tech', '').strip(),
            'preferred_meeting': request.form.get('preferred_meeting', 'Video Call').strip(),
            'referral_source': request.form.get('referral_source', '').strip(),
            'nda_required': request.form.get('nda_required'),
            'urgent_project': request.form.get('urgent_project')
        }
        
        # 4️⃣ Conditional Statements - Validate required fields
        required_fields = ['company_name', 'contact_person', 'business_email', 'phone_number', 'industry', 'project_type', 'requirement_description']
        missing_fields = [field for field in required_fields if not data[field]]
        
        if missing_fields:
            flash(f"Please fill in all required fields: {', '.join(missing_fields)}", "danger")
            return redirect(url_for('public.home'))
        
        # 8️⃣ Exception Handling - Create enquiry with validation
        enquiry_id = EnterpriseEnquiryModel.create_enquiry(data)
        
        if enquiry_id:
            # 5️⃣ Functions & Methods - Send confirmation emails
            try:
                # Send confirmation email to client
                send_email(
                    "Thank you for your enquiry - WorksEra",
                    data['business_email'],
                    f"Dear {data['contact_person']},\n\n"
                    f"Thank you for reaching out to WorksEra regarding your {data['project_type']} project.\n\n"
                    f"We have received your enquiry and our team will review your requirements. "
                    f"One of our solution architects will contact you within 24 hours to discuss your project in detail.\n\n"
                    f"Enquiry Reference: WE-{enquiry_id:06d}\n\n"
                    f"Project Details:\n"
                    f"• Industry: {data['industry']}\n"
                    f"• Project Type: {data['project_type']}\n"
                    f"• Company: {data['company_name']}\n\n"
                    f"In the meantime, feel free to explore our case studies and solutions at our website.\n\n"
                    f"Best regards,\n"
                    f"Business Development Team\n"
                    f"WorksEra\n\n"
                    f"---\n"
                    f"This is an automated confirmation. Please do not reply to this email."
                )
                
                # Send notification to admin
                send_email(
                    f"🚀 New Enterprise Enquiry - {data['company_name']} ({data['industry']})",
                    "admin@worksera.com",
                    f"📋 NEW ENTERPRISE ENQUIRY RECEIVED\n"
                    f"{'='*50}\n\n"
                    f"🏢 Company: {data['company_name']}\n"
                    f"👤 Contact: {data['contact_person']}\n"
                    f"📧 Email: {data['business_email']}\n"
                    f"📱 Phone: {data['phone_number']}\n"
                    f"🏭 Industry: {data['industry']}\n"
                    f"💼 Project Type: {data['project_type']}\n\n"
                    f"📝 REQUIREMENTS:\n"
                    f"{'-'*20}\n"
                    f"{data['requirement_description']}\n\n"
                    f"🔗 Enquiry ID: WE-{enquiry_id:06d}\n"
                    f"⏰ Received: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
                    f"⚡ ACTION REQUIRED:\n"
                    f"Please review and respond within 24 hours.\n"
                    f"Login to admin panel to manage this enquiry."
                )
                
            except Exception as email_error:
                print(f"Email sending failed: {email_error}")
                # Don't fail the enquiry creation if email fails
            
            flash("✅ Thank you for your enquiry! Our team will contact you within 24 hours.", "success")
        else:
            flash("❌ There was an error submitting your enquiry. Please try again.", "danger")
            
    except ValueError as ve:
        # 8️⃣ Exception Handling - Validation errors
        flash(f"❌ Validation Error: {str(ve)}", "danger")
    except Exception as e:
        # 8️⃣ Exception Handling - General errors
        print(f"Error processing enterprise enquiry: {e}")
        flash("❌ There was an error submitting your enquiry. Please try again later.", "danger")
    
    return redirect(url_for('public.home'))
