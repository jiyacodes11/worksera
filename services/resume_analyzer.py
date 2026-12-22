import os
import io
import re
import pdfplumber
import docx

class ResumeAnalyzer:
    """
    Service for analyzing resumes against job role requirements.
    Uses basic keyword matching and weighted scoring.
    """

    @staticmethod
    def extract_text(file_path):
        """
        Extracts text from PDF or DOCX files.
        """
        text = ""
        ext = os.path.splitext(file_path)[1].lower()

        try:
            if ext == '.pdf':
                with pdfplumber.open(file_path) as pdf:
                    for page in pdf.pages:
                        extracted = page.extract_text()
                        if extracted:
                            text += extracted + "\n"
                            
            elif ext in ['.docx', '.doc']:
                doc = docx.Document(file_path)
                for para in doc.paragraphs:
                    text += para.text + "\n"
            
            # Simple normalization: lowercase and remove special chars
            normalized_text = text.lower()
            return normalized_text
            
        except Exception as e:
            print(f"Error reading resume file ({file_path}): {e}")
            return ""

    @staticmethod
    def get_role_keywords(job_role_title):
        """
        Returns a dictionary of Technical and Soft skills for a given role.
        Matches job roles from the careers section database.
        """
        keywords = {
            # Customer Service Department
            'Customer Service Representative': {
                'technical': ['ticketing systems', 'zendesk', 'crm', 'troubleshooting', 'product knowledge', 'live chat'],
                'soft': ['empathy', 'patience', 'communication', 'problem solving', 'active listening', 'multitasking']
            },
            'Customer Success Manager': {
                'technical': ['crm', 'salesforce', 'customer analytics', 'onboarding', 'account management', 'product knowledge'],
                'soft': ['relationship building', 'communication', 'strategic thinking', 'empathy', 'problem solving']
            },
            
            # Engineering Department
            'DevOps Engineer': {
                'technical': ['docker', 'kubernetes', 'jenkins', 'ci/cd', 'aws', 'azure', 'gcp', 'terraform', 'ansible', 'linux', 'bash', 'python', 'monitoring', 'prometheus'],
                'soft': ['automation mindset', 'problem solving', 'collaboration', 'communication']
            },
            'QA Engineer': {
                'technical': ['selenium', 'junit', 'pytest', 'test automation', 'manual testing', 'api testing', 'postman', 'jira', 'bug tracking'],
                'soft': ['attention to detail', 'analytical thinking', 'communication', 'patience']
            },
            'Senior Software Engineer': {
                'technical': ['python', 'java', 'javascript', 'flask', 'django', 'spring boot', 'sql', 'html', 'css', 'git', 'docker', 'api', 'rest', 'microservices', 'system design', 'architecture'],
                'soft': ['leadership', 'mentorship', 'problem solving', 'teamwork', 'analytical thinking', 'time management']
            },
            'Software Engineer': {
                'technical': ['python', 'java', 'javascript', 'flask', 'django', 'spring boot', 'sql', 'html', 'css', 'git', 'docker', 'api', 'rest', 'microservices'],
                'soft': ['teamwork', 'analytical thinking', 'time management', 'problem solving']
            },
            'UI/UX Designer': {
                'technical': [
                    'wireframing', 'prototyping', 'figma', 'adobe xd', 'sketch', 'user research', 
                    'usability testing', 'interaction design', 'design systems', 
                    'information architecture', 'user flows', 'responsive design', 'accessibility',
                    'typography', 'color theory', 'visual design'
                ],
                'soft': [
                    'collaboration', 'agile methodologies', 'design thinking', 
                    'communication', 'problem solving', 'creativity', 'empathy'
                ]
            },
            
            # Finance Department
            'Accountant': {
                'technical': ['accounting', 'bookkeeping', 'quickbooks', 'excel', 'financial reporting', 'tax preparation', 'accounts payable', 'accounts receivable', 'reconciliation'],
                'soft': ['attention to detail', 'analytical thinking', 'organization', 'integrity', 'time management']
            },
            'Finance Manager': {
                'technical': ['financial planning', 'budgeting', 'forecasting', 'financial analysis', 'excel', 'erp systems', 'financial reporting', 'compliance'],
                'soft': ['leadership', 'strategic thinking', 'communication', 'decision making', 'analytical thinking']
            },
            'Financial Analyst': {
                'technical': ['financial modeling', 'excel', 'data analysis', 'forecasting', 'budgeting', 'sql', 'tableau', 'financial reporting'],
                'soft': ['analytical thinking', 'attention to detail', 'communication', 'problem solving', 'critical thinking']
            },
            
            # Human Resources Department
            'HR Executive': {
                'technical': ['recruitment', 'onboarding', 'hrms', 'employee relations', 'payroll', 'compliance', 'performance management'],
                'soft': ['communication', 'empathy', 'organization', 'conflict resolution', 'multitasking']
            },
            'HR Manager': {
                'technical': ['recruitment', 'payroll', 'compliance', 'employee relations', 'onboarding', 'hrms', 'performance management', 'labor law', 'talent management'],
                'soft': ['empathy', 'negotiation', 'leadership', 'conflict resolution', 'communication', 'strategic thinking']
            },
            'Recruiter': {
                'technical': ['recruitment', 'applicant tracking system', 'sourcing', 'interviewing', 'linkedin recruiter', 'job posting', 'candidate screening'],
                'soft': ['communication', 'relationship building', 'persuasion', 'organization', 'time management']
            },
            
            # Marketing Department
            'Content Writer': {
                'technical': ['seo writing', 'copywriting', 'content strategy', 'cms', 'wordpress', 'grammar', 'research', 'blogging'],
                'soft': ['creativity', 'communication', 'attention to detail', 'time management', 'adaptability']
            },
            'Digital Marketing Manager': {
                'technical': ['seo', 'sem', 'google analytics', 'google ads', 'social media marketing', 'content marketing', 'email marketing', 'marketing automation', 'campaign management'],
                'soft': ['leadership', 'creativity', 'communication', 'analytical thinking', 'strategic thinking', 'adaptability']
            },
            'Marketing Specialist': {
                'technical': ['seo', 'sem', 'google analytics', 'social media marketing', 'content marketing', 'email marketing', 'wordpress', 'canva'],
                'soft': ['creativity', 'communication', 'analytical thinking', 'adaptability', 'teamwork']
            },
            
            # Operations Department
            'Administrative Assistant': {
                'technical': ['microsoft office', 'excel', 'word', 'powerpoint', 'scheduling', 'data entry', 'email management', 'calendar management'],
                'soft': ['organization', 'communication', 'multitasking', 'attention to detail', 'time management', 'professionalism']
            },
            'Operations Manager': {
                'technical': ['process optimization', 'project management', 'budgeting', 'supply chain', 'erp systems', 'data analysis', 'resource planning'],
                'soft': ['leadership', 'problem solving', 'communication', 'strategic thinking', 'decision making', 'organization']
            },
            'Project Manager': {
                'technical': ['jira', 'scrum', 'agile', 'kanban', 'budgeting', 'risk management', 'scheduling', 'resource planning', 'ms project', 'gantt charts'],
                'soft': ['leadership', 'communication', 'stakeholder management', 'organization', 'time management', 'problem solving']
            },
            
            # Sales Department
            'Business Development Executive': {
                'technical': ['crm', 'salesforce', 'lead generation', 'sales pipeline', 'cold calling', 'negotiation', 'market research', 'proposal writing'],
                'soft': ['communication', 'persuasion', 'relationship building', 'resilience', 'goal-oriented', 'strategic thinking']
            },
            'Sales Manager': {
                'technical': ['crm', 'salesforce', 'sales forecasting', 'pipeline management', 'sales analytics', 'territory management', 'negotiation'],
                'soft': ['leadership', 'communication', 'motivation', 'strategic thinking', 'relationship building', 'goal-oriented']
            },
            'Sales Representative': {
                'technical': ['crm', 'salesforce', 'lead generation', 'sales pipeline', 'cold calling', 'product knowledge', 'presentation'],
                'soft': ['communication', 'persuasion', 'relationship building', 'resilience', 'goal-oriented', 'active listening']
            }
        }
        
        # Default fallback if role not found
        default_role = {
            'technical': ['computer literacy', 'microsoft office'],
            'soft': ['communication', 'teamwork']
        }
        
        # Fuzzy match role title or return default
        for key in keywords:
            if key.lower() in job_role_title.lower():
                return keywords[key]
                
        return default_role

    
    @staticmethod
    def _skill_matches(skill, text):
        """
        Flexible skill matching that handles variations:
        - Case insensitive
        - Handles plural/singular (wireframe matches wireframes, wireframing)
        - Word boundary detection
        """
        import re
        
        # Create a base pattern from the skill
        # Remove common suffixes and create flexible pattern
        skill_lower = skill.lower().strip()
        
        # Create pattern variations
        patterns = []
        
        # Exact match with word boundaries
        patterns.append(r'\b' + re.escape(skill_lower) + r'\b')
        
        # Handle -ing/-ed variations (e.g., wireframing -> wireframe)
        if skill_lower.endswith('ing'):
            base = skill_lower[:-3]
            patterns.append(r'\b' + re.escape(base) + r'(s|es|ing|ed)?\b')
        elif skill_lower.endswith('e'):
            base = skill_lower
            patterns.append(r'\b' + re.escape(base) + r'(s|d)?\b')
        else:
            # Add plural variation
            patterns.append(r'\b' + re.escape(skill_lower) + r'(s|es)?\b')
        
        # Check if any pattern matches
        for pattern in patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False

    @staticmethod
    def analyze_resume(file_path, job_role_title):
        """
        Main method to analyze resume.
        Returns score and breakdown.
        """
        text = ResumeAnalyzer.extract_text(file_path)
        if not text:
            return {'error': 'Could not extract text from file.'}

        skill_set = ResumeAnalyzer.get_role_keywords(job_role_title)
        tech_skills = skill_set['technical']
        soft_skills = skill_set['soft']
        
        # 1. Technical Match - using flexible matching
        tech_found = [skill for skill in tech_skills if ResumeAnalyzer._skill_matches(skill, text)]
        tech_missing = [skill for skill in tech_skills if skill not in tech_found]
        tech_score = (len(tech_found) / len(tech_skills)) * 100 if tech_skills else 0
        
        # 2. Soft Skill Match - using flexible matching
        soft_found = [skill for skill in soft_skills if ResumeAnalyzer._skill_matches(skill, text)]
        soft_missing = [skill for skill in soft_skills if skill not in soft_found]
        soft_score = (len(soft_found) / len(soft_skills)) * 100 if soft_skills else 0
        
        # 3. Weighted Final Score (70% Tech, 30% Soft)
        final_score = (tech_score * 0.70) + (soft_score * 0.30)
        
        return {
            'score': round(final_score, 1),
            'tech_score': round(tech_score, 1),
            'soft_score': round(soft_score, 1),
            'tech_found': tech_found,
            'tech_missing': tech_missing,
            'soft_found': soft_found,
            'soft_missing': soft_missing,
            'total_tech': len(tech_skills),
            'total_soft': len(soft_skills)
        }
