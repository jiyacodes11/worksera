from flask import Blueprint, render_template, request, redirect, url_for, flash
from utils.auth_decorators import admin_required
from models.probation_model import ProbationModel
from datetime import datetime

probation_bp = Blueprint('probation', __name__, url_prefix='/admin/probation')

from models.task_model import TaskModel

@probation_bp.route('/')
@admin_required
def tracker():
    probations = ProbationModel.get_all_probation()
    today = datetime.now().date()
    
    for p in probations:
        # Duration calculation
        if p.get('end_date'):
            # Convert string to date if necessary (sqlite stores DATE as string usually)
            end_date = p['end_date']
            if isinstance(end_date, str):
                try:
                    end_date = datetime.strptime(end_date, '%Y-%m-%d').date()
                except:
                    pass # Keep as is if fail
            
            # Simple check if it's a date object now
            if not isinstance(end_date, str):
                 delta = (end_date - today).days
                 p['days_remaining'] = delta if delta > 0 else 0
            else:
                 p['days_remaining'] = "N/A"

        # Performance Report
        stats = TaskModel.get_employee_performance(p['employee_id'])
        p['performance'] = stats

    return render_template('admin/probation_tracker.html', probations=probations)

@probation_bp.route('/update/<int:p_id>', methods=['POST'])
@admin_required
def update(p_id):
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
        
    return redirect(url_for('probation.tracker'))
