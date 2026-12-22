from fpdf import FPDF
import os
from config import Config

def generate_offer_letter(applicant_name, designation, salary):
    """Generates a PDF offer letter."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    
    # Header
    pdf.set_font("Arial", 'B', 16)
    pdf.cell(200, 10, txt="Worksera - Offer Letter", ln=1, align='C')
    pdf.ln(10)
    
    # Body
    pdf.set_font("Arial", size=12)
    content = f"""
    Dear {applicant_name},

    We are delighted to extend this offer of employment for the position of {designation} 
    with WorksEra.

    We were impressed with your skills and potential, and we are confident that you will 
    make a significant contribution to our success.
    
    Terms of Employment:
    
    1. Role & Compensation
       - Position: {designation}
       - Annual Cost to Company (CTC): INR {salary:,.2f}
       
    2. Work Schedule
       - Your working hours will be from 9:00 AM to 5:00 PM, Monday through Friday.
       
    3. Notice Period
       - The notice period for termination of employment is 30 days.
       
    4. Benefits
       - Comprehensive Health Insurance for you and immediate family.
       - Annual Leave and Sick Leave as per company policy.
       - Performance-based annual bonus.
       
    5. Terms & Conditions
       - You agree to abide by the Company's Code of Conduct and policies.
       - You will maintain strict confidentiality regarding company data and intellectual property.
    
    We look forward to welcoming you to the team and building the future together.
    
    Sincerely,
    
    The HR Team
    WorksEra
    """
    
    pdf.multi_cell(0, 10, content)
    
    # Save
    filename = f"Offer_Letter_{applicant_name.replace(' ', '_')}.pdf"
    path = os.path.join(Config.UPLOAD_FOLDER, 'offer_letters', filename)
    
    # Ensure dir exists (redundant if app.py ran, but safe)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    
    pdf.output(path)
    return filename
