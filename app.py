from flask import Flask, render_template, session, g

try:
    from config import Config
except ImportError:
    # Fallback if config is not yet created (shouldn't happen with our flow)
    class Config:
        SECRET_KEY = 'dev'

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    
    if test_config is None:
        app.config.from_object(Config)
    else:
        app.config.from_mapping(test_config)

    # Ensure upload and database directories exist
    import os
    os.makedirs(os.path.join(app.root_path, 'static', 'uploads', 'resumes'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static', 'uploads', 'documents'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static', 'uploads', 'offer_letters'), exist_ok=True)
    os.makedirs(os.path.join(app.root_path, 'static', 'reports', 'graphs'), exist_ok=True)

    # Auto-initialize SQLite database & demo seed data if missing (e.g. fresh deploy)
    from database.db_connection import ensure_db_initialized
    ensure_db_initialized()
    
    # Register Blueprints
    from models.employee_model import EmployeeModel
    from models.applicant_model import ApplicantModel
    from models.task_model import TaskModel
    from models.leave_model import LeaveModel
    from models.chatbot_model import ChatbotModel
    from routes.auth_routes import auth_bp
    from routes.public_routes import public_bp
    from routes.admin_routes import admin_bp
    from routes.employee_routes import employee_bp
    from routes.probation_routes import probation_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(public_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(employee_bp)
    app.register_blueprint(probation_bp)
    
    @app.route('/')
    def index():
        return render_template('public/home.html')
        
    # Register Custom Filters
    from services.payroll_service import PayrollService
    @app.template_filter('format_currency')
    def format_currency_filter(amount):
        return PayrollService.format_currency(amount)

    return app

if __name__ == '__main__':
    import os
    app = create_app()
    debug_mode = os.environ.get('FLASK_DEBUG') == '1'
    port = int(os.environ.get('PORT', 5002))
    app.run(debug=debug_mode, host='0.0.0.0', port=port)
