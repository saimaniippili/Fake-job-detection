import socket
import urllib.parse
import re

def verify_domain(url: str):
    """
    Check if a website URL actually resolves to an IP address.
    """
    if not url:
        return {"exists": False, "reason": "No URL provided"}
        
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        parsed_uri = urllib.parse.urlparse(url)
        domain = parsed_uri.netloc
        
        if domain.startswith('www.'):
            domain = domain[4:]
            
        ip = socket.gethostbyname(domain)
        return {"exists": True, "ip": ip}
    except Exception as e:
        return {"exists": False, "reason": "Domain resolution failed. It may not exist."}

def verify_email_match(company_website: str, email: str):
    """
    Check if the email domain matches the company website domain.
    """
    if not email or not company_website:
        return {"match": False, "reason": "Missing email or website"}
        
    try:
        email_domain = email.split('@')[1].lower()
        
        if not company_website.startswith(('http://', 'https://')):
            company_website = 'http://' + company_website
        website_domain = urllib.parse.urlparse(company_website).netloc.lower()
        
        if website_domain.startswith('www.'):
            website_domain = website_domain[4:]
            
        if email_domain == website_domain:
            return {"match": True, "reason": "Email domain matches website domain."}
        else:
            free_providers = ['gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'aol.com']
            if email_domain in free_providers:
                return {"match": False, "is_free": True, "reason": "Using a free personal email address."}
            return {"match": False, "is_free": False, "reason": "Email domain does not match website."}
    except Exception as e:
        return {"match": False, "reason": "Invalid email or website format."}

def detect_scam_patterns(text: str):
    """
    Advanced regex scanning for scam red flags with assigned weights.
    """
    text = text.lower()
    
    # Dictionary of patterns and their associated risk points
    scam_rules = {
        "Verification/Registration Fee": {"pattern": r'(registration fee|verification fee|security deposit|processing fee|upfront payment)', "points": 40},
        "Guaranteed Placement": {"pattern": r'(guaranteed placement|100% guarantee.*?hire|guaranteed job)', "points": 25},
        "No Interview Required": {"pattern": r'(no interview required|no interview process|hired immediately without interview)', "points": 20},
        "Senior Role + No Experience": {"pattern": r'(senior|manager|director).*?(no experience required|0 years experience)', "points": 20},
        "WhatsApp/Telegram Recruitment": {"pattern": r'(whatsapp|telegram|msg me).*?\+?\d{10,14}', "points": 15},
        "Immediate Joining": {"pattern": r'(immediate joining|join immediately|start today)', "points": 10},
        "Unrealistic Salary": {"pattern": r'(\$\d{3,},000/week|\$\d{4,}/day|earn thousands weekly)', "points": 20}
    }
    
    found_flags = []
    total_pattern_points = 0
    
    for name, rule in scam_rules.items():
        if re.search(rule["pattern"], text):
            found_flags.append({"name": name, "points": rule["points"]})
            total_pattern_points += rule["points"]
            
    return {"flags": found_flags, "points": total_pattern_points}
