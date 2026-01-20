import re
from email_validator import validate_email as email_validate, EmailNotValidError

def validate_email(email):
    """Validate email format only (no DNS check)"""
    try:
        email_validate(email, check_deliverability=False)
        return True
    except EmailNotValidError:
        return False

def validate_password(password):
    """Validate password strength - min 8 chars, uppercase, lowercase, number, special char"""
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    return True

def validate_career_name(name):
    """Validate career name input"""
    if not name or len(name.strip()) == 0:
        return False
    if len(name) > 100:
        return False
    return True

def validate_experience_level(level):
    """Validate experience level"""
    return level in ['Beginner', 'Intermediate', 'Advanced']

def validate_learning_style(style):
    """Validate learning style"""
    return style in ['Hands-on', 'Theory-first', 'Project-based']

def validate_budget_preference(budget):
    """Validate budget preference"""
    return budget in ['Free', 'Paid', 'Mixed']

