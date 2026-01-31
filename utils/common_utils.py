import hashlib

def calculate_hash(data):
    return hashlib.md5(str(data).encode()).hexdigest()

def check_permission(user):
    # Placeholder for permission check
    return True
