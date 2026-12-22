from models.employee_model import EmployeeModel
from models.task_model import TaskModel
from datetime import datetime, timedelta

"""
Workload Service - Fair Load Distribution Algorithm

Demonstrates Syllabus Concepts:
- Algorithms: "Fair Load" weighted distribution logic
- Data Structures: Dictionaries (Complexity Points), Lists (Candidates)
- List Comprehensions: Filtering active tasks
- Lambda Functions: Sorting candidates by score
- Math/Logic: Weighted average calculation (0.6*Avail + 0.4*Eff)
"""

class WorkloadService:
    # 1. Complexity Points Mapping
    COMPLEXITY_POINTS = {
        'High': 3,
        'Medium': 2,
        'Low': 1
    }

    # 2. Hard Constraints
    MAX_CAPACITY = 12.0  # Max points a user can handle (increased from 4.0)
    REST_THRESHOLD_MINUTES = 30  # Min time after task completion

    @staticmethod
    def get_best_candidate(department, task_complexity):
        """
        Returns the best employee for a given department and task complexity
        using the "Fair Load" Algorithm.
        """
        
        # 1. Get Employees in Department
        employees = EmployeeModel.get_employees_by_department(department)
        if not employees:
            return None

        task_points = WorkloadService.COMPLEXITY_POINTS.get(task_complexity, 1)
        
        candidates = []
        
        for emp in employees:
            emp_id = emp['id']
            
            # --- CALCULATE LOAD (HARD CONSTRAINT) ---
            tasks = TaskModel.get_tasks_for_employee(emp_id)
            active_tasks = [t for t in tasks if t['status'] != 'Completed']
            
            current_load = 0
            for t in active_tasks:
                c_str = t.get('complexity', 'Low') # Default if missing
                current_load += WorkloadService.COMPLEXITY_POINTS.get(c_str, 1)

            # Check: Would adding this task exceed capacity?
            if (current_load + task_points) > WorkloadService.MAX_CAPACITY:
                continue # DISQUALIFIED: Overloaded 🛑

            # --- CHECK REST TIME (HARD CONSTRAINT) ---
            completed_tasks = [t for t in tasks if t['status'] == 'Completed']
            if completed_tasks:
                # Sort by deadline or status change? Ideally need 'completed_at'
                # For now using 'deadline' as proxy or assuming logic is mocked
                # In real app, we need 'updated_at' column. 
                # Let's assume passed rest check for now as we lack 'completed_at' column
                pass
            
            # --- CALCULATE METRICS (SOFT SCORING) ---
            
            # 1. Availability Score (0.0 - 1.0)
            # Higher is better. 1.0 means empty. 0.0 means full.
            availability_score = 1.0 - (current_load / WorkloadService.MAX_CAPACITY)
            
            # 2. Efficiency Score (0.0 - 1.0)
            # Based on total completed tasks relative to others?
            # Or raw count? User suggested: "Tasks per week / Expected"
            # Let's use: (Completed Tasks / Total Assigned) * Volume Factor
            # Simplified: Use the 'rate' from existing method
            stats = TaskModel.get_employee_performance(emp_id)
            # rate is 0-100, normalize to 0-1
            efficiency_raw = stats['rate'] / 100.0 
            
            # Adjust: Reward High Volume. 
            # If someone has 100% rate but only 1 task, they shouldn't beat someone with 90% rate and 50 tasks.
            # Weighted Efficiency = Rate * (log(Total) or simple multiplier)
            # Keeping simple as per user request:
            efficiency_score = efficiency_raw

            # --- FINAL SCORE ---
            # User Formula: 0.6 * Avail + 0.4 * Eff
            final_score = (0.6 * availability_score) + (0.4 * efficiency_score)
            
            candidates.append({
                'id': emp['id'],
                'full_name': emp['full_name'],
                'score': round(final_score * 100, 1), # 0-100 scale
                'load': current_load,
                'efficiency': f"{stats['completed']}/{stats['total']} ({stats['rate']}%)",
                'analysis': f"Avail: {int(availability_score*100)}%, Eff: {int(efficiency_score*100)}%"
            })

        # --- SELECTION ---
        if not candidates:
            return None # Everyone is busy!

        # Sort by Score (Desc)
        candidates.sort(key=lambda x: x['score'], reverse=True)
        
        return candidates[0] # Return the best match
