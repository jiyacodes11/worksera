class ChatbotService:
    KEYWORDS = {
        'hi': "Hello! How can I assist you today?",
        'hello': "Hi there! I'm here to help with your HR and work queries.",
        'hey': "Hey! efficient work day, isn't it? What do you need help with?",
        'greetings': "Greetings! WorkPulse Assistant at your service.",
        'leave': "You can view your balance and apply for leave under the 'My Leaves' tab. Approval is managed by HR.",
        'sick': "Sick leaves should be reported by 9:30 AM. Please upload a medical certificate if absent for more than 2 days.",
        'casual': "Casual leaves must be applied for at least 2 days in advance to allow for team planning.",
        'policy': "Our standard work hours are 9 AM to 6 PM. Check the Employee Handbook for full Code of Conduct details.",
        'salary': "Salaries are processed on the 1st of every month. Your payslips are available in the 'Payroll' section.",
        'payroll': "You can download monthly payslips from your profile. For discrepancies, raise a support ticket here.",
        'probation': "Probation typically lasts 6 months. HR updates your confirmation status on the Dashboard upon review.",
        'task': "View your assigned work in 'My Tasks'. proper status updates (Planning -> In Progress -> Completed) are required daily.",
        'project': "Your active projects are listed under 'Active Projects'. comprehensive details are in the Project Workspace.",
        'help': "I can help with: Leaves, Tasks, Projects, Salary/Payroll, Probation status, and Company Policy.",
        'holiday': "The list of paid public holidays is displayed on the main dashboard calendar widget."
    }

    @staticmethod
    def get_response(query):
        query = query.lower()
        for key, response in ChatbotService.KEYWORDS.items():
            if key in query:
                return response
        return "I'm sorry, I didn't understand that. Contact HR for assistance."
