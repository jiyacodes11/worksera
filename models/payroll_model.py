"""
Payroll Model - Automated Salary Calculation System

Demonstrates:
- OOP: Class-based model with static methods
- Functions: Multiple calculation methods with parameters
- Data Structures: Dictionaries for payroll records
- Exception Handling: Try-except for database operations
- Operators: Arithmetic operations for salary calculations
"""

from database.db_connection import get_db_connection
from models.task_model import TaskModel
from datetime import datetime


class PayrollModel:
    """
    Model for handling payroll calculations and records.
    
    Calculation Logic:
    - Special Users (HR Manager, PM): Base Salary - PF (12%)
    - Regular Employees: Base Salary + Bonus - PF (12%)
    
    Performance Bonus Formula:
    Score = (High × 0.3) + (Medium × 0.2) + (Low × 0.1)
    Bonus = min(Score × ₹2,000, 20% of Base Salary)
    """
    
    # Class constants for calculations
    COMPLEXITY_WEIGHTS = {
        'High': 0.3,
        'Medium': 0.2,
        'Low': 0.1
    }
    BONUS_PER_POINT = 2000
    MAX_BONUS_PERCENTAGE = 0.20  # 20% of base salary
    PF_PERCENTAGE = 0.12  # 12% PF deduction
    
    @staticmethod
    def calculate_payroll(employee_id, month, year):
        """
        Calculate payroll for an employee for a specific month.
        
        Args:
            employee_id (int): Employee ID
            month (str): Month in format 'MM' (01-12)
            year (int): Year (e.g., 2026)
            
        Returns:
            dict: Payroll record with all calculations or None
            
        Demonstrates:
        - Function with multiple parameters
        - Dictionary return type
        - Conditional execution (if-else)
        - Exception handling
        """
        try:
            conn = get_db_connection()
            if not conn:
                return None
            
            cursor = conn.cursor()
            
            # Get employee details
            cursor.execute("""
                SELECT id, full_name, email, salary, designation, department
                FROM employees 
                WHERE id = ?
            """, (employee_id,))
            employee = cursor.fetchone()
            
            if not employee:
                return None
            
            # Convert annual salary to monthly base salary
            base_salary = float(employee['salary']) / 12
            
            # Check if special user (HR Manager or Project Manager)
            is_special_user = employee['email'] in [
                'hrmanager@worksera.com',
                'pmanager@worksera.com'
            ]
            
            # Initialize payroll data
            payroll_data = {
                'employee_id': employee_id,
                'employee_name': employee['full_name'],
                'designation': employee['designation'],
                'department': employee['department'],
                'month': month,
                'year': year,
                'base_salary': base_salary,
                'is_special_user': is_special_user
            }
            
            if is_special_user:
                # Special users: No bonus, only PF deduction
                payroll_data['high_tasks'] = 0
                payroll_data['medium_tasks'] = 0
                payroll_data['low_tasks'] = 0
                payroll_data['performance_score'] = 0.0
                payroll_data['bonus_amount'] = 0.0
            else:
                # Regular employees: Calculate performance bonus
                task_counts = PayrollModel._count_completed_tasks(employee_id, month, year)
                
                payroll_data['high_tasks'] = task_counts['High']
                payroll_data['medium_tasks'] = task_counts['Medium']
                payroll_data['low_tasks'] = task_counts['Low']
                
                # Calculate performance score
                score = (
                    task_counts['High'] * PayrollModel.COMPLEXITY_WEIGHTS['High'] +
                    task_counts['Medium'] * PayrollModel.COMPLEXITY_WEIGHTS['Medium'] +
                    task_counts['Low'] * PayrollModel.COMPLEXITY_WEIGHTS['Low']
                )
                payroll_data['performance_score'] = round(score, 2)
                
                # Calculate bonus (capped at 20% of base salary)
                calculated_bonus = score * PayrollModel.BONUS_PER_POINT
                max_bonus = base_salary * PayrollModel.MAX_BONUS_PERCENTAGE
                payroll_data['bonus_amount'] = round(min(calculated_bonus, max_bonus), 2)
            
            # Calculate PF deduction (12% of base salary)
            payroll_data['pf_deduction'] = round(base_salary * PayrollModel.PF_PERCENTAGE, 2)
            
            # Calculate final salary
            payroll_data['final_salary'] = round(
                base_salary + payroll_data['bonus_amount'] - payroll_data['pf_deduction'],
                2
            )
            
            conn.close()
            return payroll_data
            
        except Exception as e:
            print(f"Error calculating payroll: {e}")
            return None
    
    @staticmethod
    def _count_completed_tasks(employee_id, month, year):
        """
        Count completed tasks by complexity for a specific month.
        
        Args:
            employee_id (int): Employee ID
            month (str): Month in format 'MM'
            year (int): Year
            
        Returns:
            dict: Task counts by complexity
            
        Demonstrates:
        - Protected method (internal use)
        - Dictionary with default values
        - Date filtering logic
        """
        try:
            # Get all tasks for employee
            tasks = TaskModel.get_tasks_for_employee(employee_id)
            
            # Initialize counters
            task_counts = {'High': 0, 'Medium': 0, 'Low': 0}
            
            # Filter completed tasks for the specific month
            for task in tasks:
                if task['status'] != 'Completed':
                    continue
                
                # Parse created_at date
                try:
                    created_at = datetime.strptime(task['created_at'], '%Y-%m-%d %H:%M:%S')
                    task_month = created_at.strftime('%m')
                    task_year = created_at.year
                    
                    # Check if task is from the specified month/year
                    if task_month == month and task_year == year:
                        complexity = task.get('complexity', 'Low')  # Using complexity column
                        if complexity in task_counts:
                            task_counts[complexity] += 1
                except:
                    continue
            
            return task_counts
            
        except Exception as e:
            print(f"Error counting tasks: {e}")
            return {'High': 0, 'Medium': 0, 'Low': 0}
    
    @staticmethod
    def save_payroll_record(payroll_data):
        """
        Save calculated payroll record to database.
        
        Args:
            payroll_data (dict): Payroll calculation results
            
        Returns:
            int: Payroll record ID or None
            
        Demonstrates:
        - Database INSERT operation
        - Exception handling with specific error types
        - Transaction commit
        """
        try:
            conn = get_db_connection()
            if not conn:
                return None
            
            cursor = conn.cursor()
            
            # Check if record already exists
            cursor.execute("""
                SELECT id, base_salary FROM payroll_records 
                WHERE employee_id = ? AND month = ? AND year = ?
            """, (payroll_data['employee_id'], payroll_data['month'], payroll_data['year']))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update existing record - PRESERVE original base_salary
                # Fetch the existing base_salary to maintain historical accuracy
                existing_base_salary = float(existing['base_salary'])
                
                # Recalculate PF and final salary using the ORIGINAL base_salary
                recalculated_pf = round(existing_base_salary * PayrollModel.PF_PERCENTAGE, 2)
                recalculated_final = round(
                    existing_base_salary + payroll_data['bonus_amount'] - recalculated_pf,
                    2
                )
                
                # Update record WITHOUT changing base_salary
                cursor.execute("""
                    UPDATE payroll_records 
                    SET high_tasks_completed = ?, 
                        medium_tasks_completed = ?, low_tasks_completed = ?,
                        performance_score = ?, bonus_amount = ?, 
                        pf_deduction = ?, final_salary = ?,
                        is_special_user = ?, generated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                """, (
                    payroll_data['high_tasks'],
                    payroll_data['medium_tasks'],
                    payroll_data['low_tasks'],
                    payroll_data['performance_score'],
                    payroll_data['bonus_amount'],
                    recalculated_pf,
                    recalculated_final,
                    payroll_data['is_special_user'],
                    existing['id']
                ))
                payroll_id = existing['id']
            else:
                # Insert new record
                cursor.execute("""
                    INSERT INTO payroll_records (
                        employee_id, month, year, base_salary,
                        high_tasks_completed, medium_tasks_completed, low_tasks_completed,
                        performance_score, bonus_amount, pf_deduction, final_salary,
                        is_special_user
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    payroll_data['employee_id'],
                    payroll_data['month'],
                    payroll_data['year'],
                    payroll_data['base_salary'],
                    payroll_data['high_tasks'],
                    payroll_data['medium_tasks'],
                    payroll_data['low_tasks'],
                    payroll_data['performance_score'],
                    payroll_data['bonus_amount'],
                    payroll_data['pf_deduction'],
                    payroll_data['final_salary'],
                    payroll_data['is_special_user']
                ))
                payroll_id = cursor.lastrowid
            
            conn.commit()
            conn.close()
            return payroll_id
            
        except Exception as e:
            print(f"Error saving payroll record: {e}")
            return None
    
    @staticmethod
    def get_payroll_by_month(month, year):
        """
        Get all payroll records for a specific month.
        
        Args:
            month (str): Month in format 'MM'
            year (int): Year
            
        Returns:
            list: List of payroll records with employee details
            
        Demonstrates:
        - SQL JOIN operation
        - List return type
        - Data aggregation
        """
        try:
            conn = get_db_connection()
            if not conn:
                return []
            
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT 
                    p.*,
                    e.full_name,
                    e.designation,
                    e.department,
                    e.email
                FROM payroll_records p
                JOIN employees e ON p.employee_id = e.id
                WHERE p.month = ? AND p.year = ?
                ORDER BY e.department, e.full_name
            """, (month, year))
            
            records = cursor.fetchall()
            conn.close()
            return records
            
        except Exception as e:
            print(f"Error fetching payroll records: {e}")
            return []
    
    @staticmethod
    def get_employee_payroll_history(employee_id, limit=6):
        """
        Get payroll history for an employee.
        
        Args:
            employee_id (int): Employee ID
            limit (int): Number of months to retrieve
            
        Returns:
            list: List of payroll records
            
        Demonstrates:
        - SQL ORDER BY and LIMIT
        - Default parameter values
        """
        try:
            conn = get_db_connection()
            if not conn:
                return []
            
            cursor = conn.cursor()
            
            cursor.execute("""
                SELECT * FROM payroll_records
                WHERE employee_id = ?
                ORDER BY year DESC, month DESC
                LIMIT ?
            """, (employee_id, limit))
            
            records = cursor.fetchall()
            conn.close()
            return records
            
        except Exception as e:
            print(f"Error fetching payroll history: {e}")
            return []
