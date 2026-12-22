"""
Payroll Service - Business Logic for Salary Processing

Demonstrates:
- Functions with multiple parameters and return types
- Data processing and calculations
- Integration with models
- Exception handling
"""

from models.payroll_model import PayrollModel
from models.employee_model import EmployeeModel
from datetime import datetime
import calendar


class PayrollService:
    """
    Service layer for payroll processing and batch operations.
    """
    
    @staticmethod
    def process_monthly_payroll(month, year):
        """
        Process payroll for all employees for a specific month.
        
        Args:
            month (str): Month in format 'MM' (01-12)
            year (int): Year (e.g., 2026)
            
        Returns:
            dict: Summary of processing results
            
        Demonstrates:
        - Batch processing
        - List comprehension
        - Dictionary aggregation
        """
        try:
            # Get all active employees
            employees = EmployeeModel.get_all_employees()
            
            results = {
                'total_employees': 0,
                'processed': 0,
                'failed': 0,
                'total_payout': 0.0,
                'total_bonus': 0.0,
                'total_pf': 0.0,
                'details': []
            }
            
            for employee in employees:
                results['total_employees'] += 1
                
                # Calculate payroll
                payroll_data = PayrollModel.calculate_payroll(
                    employee['id'],
                    month,
                    year
                )
                
                if payroll_data:
                    # Save to database
                    payroll_id = PayrollModel.save_payroll_record(payroll_data)
                    
                    if payroll_id:
                        results['processed'] += 1
                        results['total_payout'] += payroll_data['final_salary']
                        results['total_bonus'] += payroll_data['bonus_amount']
                        results['total_pf'] += payroll_data['pf_deduction']
                        
                        results['details'].append({
                            'employee_name': payroll_data['employee_name'],
                            'final_salary': payroll_data['final_salary'],
                            'bonus': payroll_data['bonus_amount']
                        })
                    else:
                        results['failed'] += 1
                else:
                    results['failed'] += 1
            
            return results
            
        except Exception as e:
            print(f"Error processing monthly payroll: {e}")
            return None
    
    @staticmethod
    def get_payroll_summary(month, year):
        """
        Get summary statistics for payroll of a specific month.
        
        Args:
            month (str): Month in format 'MM'
            year (int): Year
            
        Returns:
            dict: Summary statistics
            
        Demonstrates:
        - Data aggregation
        - Statistical calculations (sum, average, min, max)
        - List operations
        """
        try:
            records = PayrollModel.get_payroll_by_month(month, year)
            
            if not records:
                return {
                    'total_employees': 0,
                    'total_payout': 0.0,
                    'total_bonus': 0.0,
                    'total_pf': 0.0,
                    'average_salary': 0.0,
                    'highest_salary': 0.0,
                    'lowest_salary': 0.0
                }
            
            # Calculate statistics using list comprehensions
            final_salaries = [r['final_salary'] for r in records]
            bonuses = [r['bonus_amount'] for r in records]
            pf_deductions = [r['pf_deduction'] for r in records]
            
            summary = {
                'total_employees': len(records),
                'total_payout': round(sum(final_salaries), 2),
                'total_bonus': round(sum(bonuses), 2),
                'total_pf': round(sum(pf_deductions), 2),
                'average_salary': round(sum(final_salaries) / len(final_salaries), 2),
                'highest_salary': round(max(final_salaries), 2),
                'lowest_salary': round(min(final_salaries), 2),
                'month_name': calendar.month_name[int(month)],
                'year': year
            }
            
            return summary
            
        except Exception as e:
            print(f"Error getting payroll summary: {e}")
            return None
    
    @staticmethod
    def get_current_month_year():
        """
        Get current month and year for payroll processing.
        
        Returns:
            tuple: (month, year) as (str, int)
            
        Demonstrates:
        - Date/time operations
        - Tuple return type
        - String formatting
        """
        now = datetime.now()
        month = now.strftime('%m')  # Format: '01', '02', etc.
        year = now.year
        return (month, year)
    
    @staticmethod
    def format_indian_number(amount):
        """
        Format float amount to Indian number string (e.g. 10,00,000.00) without currency symbol.
        """
        if amount is None: return "0.00"
        
        amount_str = f"{amount:.2f}"
        whole, fraction = amount_str.split('.')
        
        # Indian numbering system logic
        # Last 3 digits
        last_three = whole[-3:]
        other_numbers = whole[:-3]
        
        if other_numbers:
            # Insert commas every 2 digits for the rest
            formatted_other = ''
            # Reverse to process from right to left
            rev_other = other_numbers[::-1]
            for i in range(0, len(rev_other), 2):
                formatted_other += rev_other[i:i+2] + ','
            
            # Remove trailing comma and reverse back
            other_numbers_with_commas = formatted_other.rstrip(',')[::-1]
            formatted_whole = f"{other_numbers_with_commas},{last_three}"
        else:
            formatted_whole = last_three
            
        return f"{formatted_whole}.{fraction}"

    @staticmethod
    def format_currency(amount):
        """
        Format amount as Indian currency (e.g. ₹10,00,000.00).
        """
        return f"₹{PayrollService.format_indian_number(amount)}"
    
    @staticmethod
    def get_month_options():
        """
        Get list of months for dropdown selection.
        
        Returns:
            list: List of month dictionaries
            
        Demonstrates:
        - List comprehension
        - Dictionary creation
        - Range function
        """
        months = [
            {'value': f'{i:02d}', 'name': calendar.month_name[i]}
            for i in range(1, 13)
        ]
        return months
    
    @staticmethod
    def get_year_options():
        """
        Get list of years for dropdown selection.
        
        Returns:
            list: List of years
            
        Demonstrates:
        - Range function
        - List creation
        """
        current_year = datetime.now().year
        years = list(range(current_year - 1, current_year + 1))
        return years
