import re

def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_username(username):
    """Validate username format"""
    if len(username) < 3 or len(username) > 50:
        return False
    pattern = r'^[a-zA-Z0-9_-]+$'
    return re.match(pattern, username) is not None

def validate_amount(amount, min_amount=0.01, max_amount=1000000):
    """Validate transaction amount"""
    try:
        amount = float(amount)
        return min_amount <= amount <= max_amount
    except (ValueError, TypeError):
        return False

def validate_password(password):
    """Validate password strength"""
    if len(password) < 6:
        return False
    return True

class ValidationError(Exception):
    """Custom validation error"""
    pass
