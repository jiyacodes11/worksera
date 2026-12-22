-- Seed data for job roles and role-specific task templates

-- Insert Job Roles
INSERT OR IGNORE INTO job_roles (id, title, department, description, requirements, salary_range, is_active) VALUES
-- Engineering Department
(1, 'Software Engineer', 'Engineering', 'Develop and maintain software applications using modern technologies', 'Bachelor''s in Computer Science, 2+ years experience, Python/JavaScript proficiency', '$60,000 - $90,000', 1),
(2, 'Senior Software Engineer', 'Engineering', 'Lead development projects and mentor junior developers', 'Bachelor''s in Computer Science, 5+ years experience, Leadership skills', '$90,000 - $120,000', 1),
(3, 'DevOps Engineer', 'Engineering', 'Manage CI/CD pipelines, cloud infrastructure, and deployment processes', 'Experience with AWS/Azure, Docker, Kubernetes, Jenkins', '$70,000 - $100,000', 1),
(4, 'QA Engineer', 'Engineering', 'Design and execute test plans, ensure software quality', 'Experience with testing frameworks, automation tools', '$50,000 - $75,000', 1),
(5, 'UI/UX Designer', 'Engineering', 'Design user interfaces and improve user experience', 'Portfolio required, Figma/Adobe Creative Suite proficiency', '$55,000 - $80,000', 1),

-- Finance Department
(6, 'Accountant', 'Finance', 'Manage financial records, prepare reports, handle accounts payable/receivable', 'Bachelor''s in Accounting/Finance, CPA preferred, QuickBooks experience', '$45,000 - $65,000', 1),
(7, 'Financial Analyst', 'Finance', 'Analyze financial data, prepare budgets and forecasts', 'Bachelor''s in Finance, Excel proficiency, analytical skills', '$55,000 - $75,000', 1),
(8, 'Finance Manager', 'Finance', 'Oversee financial operations, manage finance team', 'MBA preferred, 5+ years finance experience, leadership skills', '$80,000 - $110,000', 1),

-- Human Resources Department
(9, 'HR Executive', 'Human Resources', 'Handle recruitment, employee relations, and HR operations', 'Bachelor''s in HR/Business, communication skills, HRIS experience', '$45,000 - $60,000', 1),
(10, 'HR Manager', 'Human Resources', 'Lead HR initiatives, policy development, team management', 'Master''s preferred, 5+ years HR experience, strategic thinking', '$70,000 - $95,000', 1),
(11, 'Recruiter', 'Human Resources', 'Source and recruit top talent, manage hiring process', 'Experience with ATS systems, networking skills, interviewing expertise', '$50,000 - $70,000', 1),

-- Marketing Department
(12, 'Marketing Specialist', 'Marketing', 'Execute marketing campaigns, content creation, social media management', 'Bachelor''s in Marketing, digital marketing experience, creativity', '$45,000 - $65,000', 1),
(13, 'Digital Marketing Manager', 'Marketing', 'Lead digital marketing strategies, SEO/SEM, analytics', 'Google Ads/Analytics certified, 3+ years experience', '$65,000 - $85,000', 1),
(14, 'Content Writer', 'Marketing', 'Create engaging content for various platforms and audiences', 'Excellent writing skills, portfolio required, SEO knowledge', '$40,000 - $55,000', 1),

-- Sales Department
(15, 'Sales Representative', 'Sales', 'Generate leads, close deals, maintain client relationships', 'Communication skills, CRM experience, target-driven mindset', '$40,000 - $60,000 + Commission', 1),
(16, 'Sales Manager', 'Sales', 'Lead sales team, develop strategies, manage key accounts', '5+ years sales experience, leadership skills, proven track record', '$70,000 - $100,000 + Commission', 1),
(17, 'Business Development Executive', 'Sales', 'Identify new business opportunities, partnership development', 'MBA preferred, networking skills, strategic thinking', '$60,000 - $80,000', 1),

-- Operations Department
(18, 'Operations Manager', 'Operations', 'Oversee daily operations, process improvement, team coordination', 'Bachelor''s degree, 3+ years management experience, problem-solving skills', '$65,000 - $85,000', 1),
(19, 'Project Manager', 'Operations', 'Plan and execute projects, coordinate teams, ensure timely delivery', 'PMP certification preferred, project management experience', '$70,000 - $90,000', 1),
(20, 'Administrative Assistant', 'Operations', 'Provide administrative support, manage schedules, handle correspondence', 'High school diploma, organizational skills, MS Office proficiency', '$35,000 - $45,000', 1),

-- Customer Service Department
(21, 'Customer Service Representative', 'Customer Service', 'Handle customer inquiries, resolve issues, provide support', 'High school diploma, communication skills, patience', '$35,000 - $45,000', 1),
(22, 'Customer Success Manager', 'Customer Service', 'Ensure customer satisfaction, manage relationships, drive retention', 'Bachelor''s degree, customer service experience, relationship building', '$55,000 - $75,000', 1);

-- Insert Role Task Templates for Software Engineer
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(1, 'Complete Onboarding Documentation', 'Review company policies, development guidelines, and complete all required forms', 'High', 1),
(1, 'Set Up Development Environment', 'Install required software, configure IDE, set up version control access', 'High', 2),
(1, 'Code Review Training', 'Attend code review session and learn company coding standards', 'Medium', 3),
(1, 'First Bug Fix Assignment', 'Pick up and resolve a beginner-friendly bug from the backlog', 'Medium', 7),
(1, 'Team Introduction Meeting', 'Meet with team members and understand project architecture', 'Medium', 5),
(1, 'Complete First Feature Implementation', 'Implement a small feature under senior developer guidance', 'High', 14),
(1, 'Security Training Completion', 'Complete mandatory security awareness training', 'High', 10);

-- Insert Role Task Templates for Senior Software Engineer
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(2, 'Architecture Review Session', 'Review current system architecture and provide improvement suggestions', 'High', 3),
(2, 'Mentor Assignment Setup', 'Set up mentoring relationship with junior developers', 'Medium', 5),
(2, 'Lead Code Review Process', 'Take ownership of code review process for the team', 'High', 7),
(2, 'Technical Documentation Update', 'Update and improve existing technical documentation', 'Medium', 10),
(2, 'Performance Optimization Analysis', 'Analyze system performance and identify optimization opportunities', 'High', 14);

-- Insert Role Task Templates for DevOps Engineer
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(3, 'Infrastructure Access Setup', 'Configure access to cloud platforms and deployment tools', 'High', 1),
(3, 'CI/CD Pipeline Review', 'Review existing CI/CD pipelines and identify improvements', 'High', 5),
(3, 'Monitoring Setup', 'Set up monitoring and alerting for critical systems', 'High', 10),
(3, 'Backup Strategy Implementation', 'Implement and test backup and recovery procedures', 'Medium', 14),
(3, 'Security Audit', 'Conduct security audit of infrastructure and deployment processes', 'High', 21);

-- Insert Role Task Templates for QA Engineer
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(4, 'Test Environment Setup', 'Set up and configure testing environments and tools', 'High', 2),
(4, 'Test Case Review', 'Review existing test cases and update as necessary', 'Medium', 5),
(4, 'Automation Framework Training', 'Learn company''s test automation framework and tools', 'High', 7),
(4, 'First Test Suite Creation', 'Create comprehensive test suite for assigned module', 'High', 14),
(4, 'Bug Triage Process', 'Learn and participate in bug triage and reporting process', 'Medium', 10);

-- Insert Role Task Templates for UI/UX Designer
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(5, 'Design System Review', 'Study company design system and brand guidelines', 'High', 2),
(5, 'User Research Analysis', 'Review existing user research and feedback data', 'Medium', 5),
(5, 'Design Tool Setup', 'Set up design tools and access to design repositories', 'High', 1),
(5, 'First Design Mockup', 'Create design mockups for assigned project', 'High', 10),
(5, 'Usability Testing Plan', 'Develop usability testing plan for current projects', 'Medium', 14);

-- Insert Role Task Templates for Accountant
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(6, 'Accounting Software Training', 'Complete training on company accounting software and procedures', 'High', 2),
(6, 'Chart of Accounts Review', 'Review and understand company chart of accounts structure', 'High', 3),
(6, 'Monthly Reconciliation Process', 'Learn monthly bank and account reconciliation procedures', 'High', 7),
(6, 'Invoice Processing Setup', 'Set up access and learn invoice processing workflow', 'Medium', 5),
(6, 'Financial Reporting Training', 'Learn company financial reporting requirements and deadlines', 'High', 10);

-- Insert Role Task Templates for Financial Analyst
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(7, 'Financial Model Review', 'Review existing financial models and forecasting methods', 'High', 5),
(7, 'Budget Analysis Training', 'Learn budget preparation and variance analysis processes', 'High', 7),
(7, 'Data Analysis Tools Setup', 'Set up access to financial databases and analysis tools', 'High', 3),
(7, 'First Financial Report', 'Prepare first monthly financial analysis report', 'High', 14),
(7, 'KPI Dashboard Creation', 'Create dashboard for key financial performance indicators', 'Medium', 21);

-- Insert Role Task Templates for Finance Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(8, 'Team Introduction and Assessment', 'Meet with finance team and assess current processes', 'High', 2),
(8, 'Financial Controls Review', 'Review existing financial controls and compliance procedures', 'High', 7),
(8, 'Strategic Planning Session', 'Participate in strategic financial planning meetings', 'High', 10),
(8, 'Process Improvement Plan', 'Develop plan for finance department process improvements', 'Medium', 21),
(8, 'Stakeholder Meetings', 'Schedule meetings with key internal stakeholders', 'Medium', 5);

-- Insert Role Task Templates for HR Executive
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(9, 'HRIS System Training', 'Complete training on HR information system and processes', 'High', 2),
(9, 'Employee Handbook Review', 'Review employee handbook and HR policies', 'High', 3),
(9, 'Recruitment Process Training', 'Learn company recruitment and onboarding processes', 'High', 5),
(9, 'First Employee Onboarding', 'Assist with onboarding of new employee', 'Medium', 10),
(9, 'HR Compliance Training', 'Complete training on employment law and compliance requirements', 'High', 7);

-- Insert Role Task Templates for HR Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(10, 'HR Strategy Review', 'Review current HR strategy and identify improvement areas', 'High', 5),
(10, 'Policy Development Plan', 'Develop plan for updating HR policies and procedures', 'High', 10),
(10, 'Employee Engagement Survey', 'Plan and execute employee engagement survey', 'Medium', 21),
(10, 'Performance Management Review', 'Review and improve performance management processes', 'High', 14),
(10, 'HR Team Leadership', 'Establish leadership approach and team development plan', 'High', 7);

-- Insert Role Task Templates for Recruiter
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(11, 'ATS System Training', 'Learn applicant tracking system and recruitment tools', 'High', 2),
(11, 'Job Description Review', 'Review and update existing job descriptions', 'Medium', 5),
(11, 'Sourcing Strategy Development', 'Develop candidate sourcing strategy for open positions', 'High', 7),
(11, 'First Interview Process', 'Conduct first candidate interviews and assessments', 'High', 10),
(11, 'Recruitment Metrics Setup', 'Set up tracking for recruitment KPIs and metrics', 'Medium', 14);

-- Insert Role Task Templates for Marketing Specialist
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(12, 'Brand Guidelines Training', 'Study company brand guidelines and marketing standards', 'High', 2),
(12, 'Marketing Tools Access', 'Set up access to marketing automation and design tools', 'High', 1),
(12, 'Content Calendar Review', 'Review existing content calendar and upcoming campaigns', 'Medium', 5),
(12, 'First Content Creation', 'Create first piece of marketing content for approval', 'High', 7),
(12, 'Social Media Strategy', 'Develop social media content strategy for assigned platforms', 'Medium', 14);

-- Insert Role Task Templates for Digital Marketing Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(13, 'Digital Marketing Audit', 'Conduct audit of current digital marketing performance', 'High', 5),
(13, 'SEO Strategy Review', 'Review and optimize current SEO strategy and implementation', 'High', 10),
(13, 'PPC Campaign Analysis', 'Analyze existing PPC campaigns and optimize performance', 'High', 7),
(13, 'Analytics Setup', 'Set up comprehensive analytics tracking and reporting', 'High', 3),
(13, 'Digital Strategy Plan', 'Develop comprehensive digital marketing strategy', 'High', 21);

-- Insert Role Task Templates for Content Writer
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(14, 'Content Style Guide Review', 'Study company content style guide and tone of voice', 'High', 2),
(14, 'Content Management System', 'Learn content management system and publishing workflow', 'High', 3),
(14, 'SEO Writing Training', 'Complete training on SEO writing best practices', 'Medium', 5),
(14, 'First Article Assignment', 'Write and publish first article for company blog', 'High', 7),
(14, 'Content Calendar Planning', 'Contribute to content calendar planning and ideation', 'Medium', 10);

-- Insert Role Task Templates for Sales Representative
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(15, 'CRM System Training', 'Complete training on CRM system and sales processes', 'High', 2),
(15, 'Product Knowledge Training', 'Learn company products/services and value propositions', 'High', 5),
(15, 'Sales Territory Assignment', 'Review assigned sales territory and target accounts', 'High', 3),
(15, 'First Client Meeting', 'Conduct first client meeting with senior sales support', 'Medium', 10),
(15, 'Sales Goals Setup', 'Establish sales targets and activity goals', 'High', 7);

-- Insert Role Task Templates for Sales Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(16, 'Sales Team Assessment', 'Assess current sales team performance and capabilities', 'High', 5),
(16, 'Sales Strategy Review', 'Review and optimize current sales strategy and processes', 'High', 10),
(16, 'Key Account Management', 'Take over management of key client accounts', 'High', 7),
(16, 'Sales Training Program', 'Develop sales training program for team members', 'Medium', 21),
(16, 'Performance Metrics Setup', 'Establish sales performance tracking and reporting', 'High', 14);

-- Insert Role Task Templates for Business Development Executive
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(17, 'Market Research Analysis', 'Conduct market research and competitive analysis', 'High', 7),
(17, 'Partnership Opportunity Mapping', 'Identify potential partnership and collaboration opportunities', 'High', 10),
(17, 'Business Development Strategy', 'Develop business development strategy and action plan', 'High', 14),
(17, 'Stakeholder Relationship Building', 'Build relationships with key industry stakeholders', 'Medium', 21),
(17, 'Proposal Development', 'Create first business development proposal', 'Medium', 28);

-- Insert Role Task Templates for Operations Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(18, 'Operations Assessment', 'Conduct comprehensive assessment of current operations', 'High', 7),
(18, 'Process Documentation Review', 'Review existing process documentation and procedures', 'High', 5),
(18, 'Team Management Setup', 'Establish management approach and team communication protocols', 'High', 3),
(18, 'Efficiency Improvement Plan', 'Develop plan for operational efficiency improvements', 'Medium', 21),
(18, 'KPI Dashboard Creation', 'Create operational KPI dashboard and reporting system', 'Medium', 14);

-- Insert Role Task Templates for Project Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(19, 'Project Management Tools Setup', 'Set up access to project management tools and systems', 'High', 1),
(19, 'Current Projects Review', 'Review status of all current projects and deliverables', 'High', 3),
(19, 'Stakeholder Mapping', 'Identify and map all project stakeholders and communication needs', 'High', 5),
(19, 'Project Methodology Training', 'Learn company project management methodology and standards', 'Medium', 7),
(19, 'First Project Assignment', 'Take ownership of first project and create project plan', 'High', 10);

-- Insert Role Task Templates for Administrative Assistant
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(20, 'Office Systems Training', 'Learn office systems, procedures, and administrative tools', 'High', 2),
(20, 'Calendar Management Setup', 'Set up calendar management and scheduling systems', 'High', 3),
(20, 'Document Management Training', 'Learn document management system and filing procedures', 'Medium', 5),
(20, 'Communication Protocols', 'Learn communication protocols and phone/email etiquette', 'High', 1),
(20, 'Administrative Task Assignment', 'Begin handling routine administrative tasks and responsibilities', 'Medium', 7);

-- Insert Role Task Templates for Customer Service Representative
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(21, 'Customer Service System Training', 'Complete training on customer service software and tools', 'High', 2),
(21, 'Product Knowledge Training', 'Learn company products/services for customer support', 'High', 5),
(21, 'Customer Service Scripts', 'Learn customer service scripts and communication guidelines', 'Medium', 3),
(21, 'First Customer Interaction', 'Handle first customer inquiries with supervisor support', 'High', 7),
(21, 'Escalation Procedures', 'Learn escalation procedures and problem resolution protocols', 'High', 10);

-- Insert Role Task Templates for Customer Success Manager
INSERT OR IGNORE INTO role_task_templates (job_role_id, task_title, task_description, priority, days_after_joining) VALUES
(22, 'Customer Portfolio Review', 'Review assigned customer portfolio and account history', 'High', 5),
(22, 'Customer Success Platform Training', 'Learn customer success management platform and tools', 'High', 3),
(22, 'Customer Health Score Analysis', 'Analyze customer health scores and identify at-risk accounts', 'High', 10),
(22, 'Success Metrics Setup', 'Establish customer success metrics and tracking systems', 'Medium', 14),
(22, 'First Customer Check-in', 'Conduct first customer check-in and relationship building call', 'High', 7);