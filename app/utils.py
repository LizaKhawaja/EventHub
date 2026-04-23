import hashlib
import secrets


def hash_pass(password: str) -> str:

    salt = secrets.token_hex(16) 
    salted_password = password + salt
    hashed = hashlib.sha256(salted_password.encode('utf-8')).hexdigest()
    return f"{hashed}${salt}"  # store hash and salt together

def verify(plain_password: str, hash_password: str) -> bool:
    try:
        stored_hash, salt = hash_password.split('$')
        salted_password = plain_password + salt
        computed_hash = hashlib.sha256(salted_password.encode('utf-8')).hexdigest()
        return secrets.compare_digest(computed_hash, stored_hash)
    except Exception:
        return False