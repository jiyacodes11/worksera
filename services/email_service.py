import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from config import Config
import threading

from email.mime.application import MIMEApplication
import os

def send_email(subject, recipient, body, html_body=None, attachment_path=None):
    msg = MIMEMultipart()
    msg['From'] = Config.MAIL_USERNAME
    msg['To'] = recipient
    msg['Subject'] = subject
    
    msg.attach(MIMEText(body, 'plain'))
    if html_body:
        msg.attach(MIMEText(html_body, 'html'))
        
    if attachment_path:
        try:
            with open(attachment_path, "rb") as f:
                part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
            part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
            msg.attach(part)
        except Exception as e:
            print(f"Failed to attach file: {e}")
        
    # Threading for async sending to not block request
    # Note: In production use Celery, here usage of Thread is acceptable for simple project
    # We need 'app' context if using flask extensions, but here we use pure smtp, 
    # so simple thread is fine.
    try:
        if Config.MAIL_USERNAME and Config.MAIL_PASSWORD:
            email_thread = threading.Thread(target=lambda: send_actual_email(msg))
            email_thread.start()

        else:

            import sys
            msg = "\n" + "="*50 + "\n"
            msg += f"MOCK EMAIL (No credentials in .env)\n"
            msg += f"To: {recipient}\n"
            msg += f"Subject: {subject}\n"
            msg += "-" * 20 + "\n"
            msg += f"{body}\n"
            msg += "="*50 + "\n"
            
            sys.stdout.write(msg)
            sys.stdout.flush()
    except Exception as e:
        print(f"Email trigger failed: {e}")

def send_actual_email(msg):
    try:
        server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT)
        if Config.MAIL_USE_TLS:
            server.starttls()
        server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        server.send_message(msg)
        server.quit()
    except Exception as e:
        print(f"Async email error: {e}")
