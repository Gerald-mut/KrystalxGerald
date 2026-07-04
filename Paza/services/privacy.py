# services/privacy.py
import hashlib

def mask_phone(phone_number: str) -> str:
    """
    Returns a masked version of the phone number.
    e.g., '+254712345678' -> '+254*****5678' or similar.
    """
    if not phone_number:
        return "Unknown"
    
    # Strip whitespace
    p = phone_number.strip()
    
    # If it is long enough, keep prefix and suffix
    if len(p) > 7:
        return f"{p[:4]}*****{p[-4:]}"
    return "*****"

def hash_phone(phone_number: str) -> str:
    """
    Generates a secure hash of the phone number for anonymous tracking.
    """
    if not phone_number:
        return "anonymous"
    return hashlib.sha256(phone_number.encode("utf-8")).hexdigest()[:12]
