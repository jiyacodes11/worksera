from database.db_connection import get_db_connection
from datetime import datetime

class EnterpriseEnquiryModel:
    @staticmethod
    def create_enquiry(data):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        query = """
            INSERT INTO enterprise_enquiries 
            (company_name, contact_person, job_title, company_size, business_email, phone_number, 
             industry, project_type, budget_range, timeline, requirement_description, current_tech, 
             preferred_meeting, referral_source, nda_required, urgent_project)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """
        try:
            cursor.execute(query, (
                data['company_name'], data['contact_person'], data.get('job_title'),
                data.get('company_size'), data['business_email'], data['phone_number'],
                data['industry'], data['project_type'], data.get('budget_range'),
                data.get('timeline'), data['requirement_description'], data.get('current_tech'),
                data.get('preferred_meeting', 'Video Call'), data.get('referral_source'),
                1 if data.get('nda_required') == 'yes' else 0,
                1 if data.get('urgent_project') == 'yes' else 0
            ))
            conn.commit()
            return cursor.lastrowid
        except Exception as e:
            print(f"Error creating enquiry: {e}")
            return None
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_all_enquiries():
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM enterprise_enquiries ORDER BY created_at DESC")
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_by_id(enquiry_id):
        conn = get_db_connection()
        if not conn: return None
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM enterprise_enquiries WHERE id = ?", (enquiry_id,))
        res = cursor.fetchone()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def update_status(enquiry_id, status, admin_notes=None):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        query = "UPDATE enterprise_enquiries SET status = ?, updated_at = CURRENT_TIMESTAMP"
        params = [status]
        
        if admin_notes:
            query += ", admin_notes = ?"
            params.append(admin_notes)
        
        query += " WHERE id = ?"
        params.append(enquiry_id)
        
        try:
            cursor.execute(query, tuple(params))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error updating enquiry: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def schedule_meeting(enquiry_id, meeting_date, meeting_time, meeting_mode):
        conn = get_db_connection()
        if not conn: return False
        cursor = conn.cursor()
        try:
            cursor.execute("""
                UPDATE enterprise_enquiries 
                SET meeting_date = ?, meeting_time = ?, meeting_mode = ?, 
                    status = 'Meeting Scheduled', updated_at = CURRENT_TIMESTAMP
                WHERE id = ?
            """, (meeting_date, meeting_time, meeting_mode, enquiry_id))
            conn.commit()
            return True
        except Exception as e:
            print(f"Error scheduling meeting: {e}")
            return False
        finally:
            cursor.close()
            conn.close()

    @staticmethod
    def get_enquiries_by_status(status):
        conn = get_db_connection()
        if not conn: return []
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM enterprise_enquiries WHERE status = ? ORDER BY created_at DESC", (status,))
        res = cursor.fetchall()
        cursor.close()
        conn.close()
        return res

    @staticmethod
    def get_enquiry_stats():
        conn = get_db_connection()
        if not conn: return {}
        cursor = conn.cursor()
        
        stats = {}
        
        # Total enquiries
        cursor.execute("SELECT COUNT(*) as count FROM enterprise_enquiries")
        stats['total'] = cursor.fetchone()['count']
        
        # By status
        cursor.execute("SELECT status, COUNT(*) as count FROM enterprise_enquiries GROUP BY status")
        status_counts = cursor.fetchall()
        stats['by_status'] = {row['status']: row['count'] for row in status_counts}
        
        # This month
        cursor.execute("""
            SELECT COUNT(*) as count FROM enterprise_enquiries 
            WHERE strftime('%Y-%m', created_at) = strftime('%Y-%m', 'now')
        """)
        stats['this_month'] = cursor.fetchone()['count']
        
        cursor.close()
        conn.close()
        return stats