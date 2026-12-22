import re

def validate_password(password):
    """
    Validates password strength.
    
    Requirements:
    - Minimum 8 characters
    - At least 1 letter (uppercase or lowercase)
    - At least 1 number
    - At least 1 special character
    
    Returns:
        tuple: (is_valid: bool, error_message: str or None)
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters long"
    
    if not re.search(r'[a-zA-Z]', password):
        return False, "Password must contain at least one letter"
    
    if not re.search(r'\d', password):
        return False, "Password must contain at least one number"
    
    if not re.search(r'[!@#$%^&*(),.?":{}|<>_\-+=\[\]\\\/;`~]', password):
        return False, "Password must contain at least one special character (!@#$%^&* etc.)"
    
    return True, None
