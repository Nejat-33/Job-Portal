import re

BANNED_KEYWORDS = ["whatsapp", "telegram", "send money", "crypto", "investment"]

def validate_job_safety(description: str):
    description_lower = description.lower()
    
    # 1. Check for off-platform payment/contact scams
    for word in BANNED_KEYWORDS:
        if word in description_lower:
            return False, f"Job description contains prohibited term: {word}"
            
    # 2. Check for suspicious link patterns
    if re.search(r"bit\.ly|t\.me", description_lower):
        return False, "Shortened URLs are not allowed for security reasons."
        
    return True, "Safe"