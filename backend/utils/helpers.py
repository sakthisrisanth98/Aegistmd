"""
AegisMTD Helper Utilities
Common utility functions used across the platform
"""

import re
import hashlib
import secrets
import ipaddress
import socket
from typing import Dict, List, Any, Optional, Union
from datetime import datetime, timedelta
import json
import base64

def validate_ip_address(ip: str) -> bool:
    """Validate IP address format"""
    try:
        ipaddress.ip_address(ip)
        return True
    except ValueError:
        return False

def is_private_ip(ip: str) -> bool:
    """Check if IP address is private"""
    try:
        ip_obj = ipaddress.ip_address(ip)
        return ip_obj.is_private
    except ValueError:
        return False

def is_loopback_ip(ip: str) -> bool:
    """Check if IP address is loopback"""
    try:
        ip_obj = ipaddress.ip_address(ip)
        return ip_obj.is_loopback
    except ValueError:
        return False

def get_ip_info(ip: str) -> Dict[str, Any]:
    """Get information about an IP address"""
    try:
        ip_obj = ipaddress.ip_address(ip)
        
        return {
            'ip': str(ip_obj),
            'version': ip_obj.version,
            'is_private': ip_obj.is_private,
            'is_loopback': ip_obj.is_loopback,
            'is_multicast': ip_obj.is_multicast,
            'is_reserved': ip_obj.is_reserved,
            'is_global': ip_obj.is_global if hasattr(ip_obj, 'is_global') else not ip_obj.is_private
        }
    except ValueError:
        return {'ip': ip, 'valid': False}

def validate_email(email: str) -> bool:
    """Validate email address format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

def validate_url(url: str) -> bool:
    """Validate URL format"""
    pattern = r'^https?://(?:[-\w.])+(?:[:\d]+)?(?:/(?:[\w/_.])*(?:\?(?:[\w&=%.])*)?(?:#(?:\w*))?)?$'
    return re.match(pattern, url) is not None

def sanitize_string(text: str, max_length: int = 1000) -> str:
    """Sanitize string input"""
    if not isinstance(text, str):
        text = str(text)
    
    # Remove null bytes and control characters
    text = ''.join(char for char in text if ord(char) >= 32 or char in '\t\n\r')
    
    # Truncate if too long
    if len(text) > max_length:
        text = text[:max_length] + '...'
    
    return text.strip()

def generate_secure_token(length: int = 32) -> str:
    """Generate cryptographically secure random token"""
    return secrets.token_urlsafe(length)

def generate_session_id() -> str:
    """Generate unique session ID"""
    timestamp = str(int(datetime.now().timestamp()))
    random_part = secrets.token_hex(8)
    return f"sess_{timestamp}_{random_part}"

def hash_password(password: str, salt: str = None) -> Dict[str, str]:
    """Hash password with salt"""
    if salt is None:
        salt = secrets.token_hex(16)
    
    # Use PBKDF2 with SHA-256
    password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
    
    return {
        'hash': base64.b64encode(password_hash).decode(),
        'salt': salt
    }

def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    """Verify password against stored hash"""
    try:
        password_hash = hashlib.pbkdf2_hmac('sha256', password.encode(), salt.encode(), 100000)
        computed_hash = base64.b64encode(password_hash).decode()
        return computed_hash == stored_hash
    except Exception:
        return False

def calculate_file_hash(file_path: str, algorithm: str = 'sha256') -> str:
    """Calculate file hash"""
    hash_func = getattr(hashlib, algorithm)()
    
    try:
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_func.update(chunk)
        return hash_func.hexdigest()
    except Exception:
        return None

def format_bytes(bytes_value: int) -> str:
    """Format bytes into human readable format"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if bytes_value < 1024.0:
            return f"{bytes_value:.1f} {unit}"
        bytes_value /= 1024.0
    return f"{bytes_value:.1f} PB"

def format_duration(seconds: float) -> str:
    """Format duration in seconds to human readable format"""
    if seconds < 60:
        return f"{seconds:.1f} seconds"
    elif seconds < 3600:
        minutes = seconds / 60
        return f"{minutes:.1f} minutes"
    elif seconds < 86400:
        hours = seconds / 3600
        return f"{hours:.1f} hours"
    else:
        days = seconds / 86400
        return f"{days:.1f} days"

def get_time_ago(timestamp: Union[datetime, str]) -> str:
    """Get human readable time ago string"""
    if isinstance(timestamp, str):
        try:
            timestamp = datetime.fromisoformat(timestamp.replace('Z', '+00:00'))
        except ValueError:
            return 'Unknown'
    
    now = datetime.now()
    if timestamp.tzinfo:
        now = now.replace(tzinfo=timestamp.tzinfo)
    
    diff = now - timestamp
    seconds = diff.total_seconds()
    
    if seconds < 60:
        return "Just now"
    elif seconds < 3600:
        minutes = int(seconds / 60)
        return f"{minutes} minute{'s' if minutes != 1 else ''} ago"
    elif seconds < 86400:
        hours = int(seconds / 3600)
        return f"{hours} hour{'s' if hours != 1 else ''} ago"
    elif seconds < 2592000:  # 30 days
        days = int(seconds / 86400)
        return f"{days} day{'s' if days != 1 else ''} ago"
    else:
        return timestamp.strftime('%Y-%m-%d')

def parse_user_agent(user_agent: str) -> Dict[str, str]:
    """Parse user agent string"""
    if not user_agent:
        return {'browser': 'Unknown', 'os': 'Unknown', 'device': 'Unknown'}
    
    user_agent = user_agent.lower()
    
    # Detect browser
    browser = 'Unknown'
    if 'chrome' in user_agent and 'edge' not in user_agent:
        browser = 'Chrome'
    elif 'firefox' in user_agent:
        browser = 'Firefox'
    elif 'safari' in user_agent and 'chrome' not in user_agent:
        browser = 'Safari'
    elif 'edge' in user_agent:
        browser = 'Edge'
    elif 'opera' in user_agent:
        browser = 'Opera'
    elif 'curl' in user_agent:
        browser = 'curl'
    elif 'wget' in user_agent:
        browser = 'wget'
    elif 'python' in user_agent:
        browser = 'Python'
    
    # Detect OS
    os_name = 'Unknown'
    if 'windows' in user_agent:
        os_name = 'Windows'
    elif 'mac' in user_agent or 'darwin' in user_agent:
        os_name = 'macOS'
    elif 'linux' in user_agent:
        os_name = 'Linux'
    elif 'android' in user_agent:
        os_name = 'Android'
    elif 'ios' in user_agent or 'iphone' in user_agent or 'ipad' in user_agent:
        os_name = 'iOS'
    
    # Detect device type
    device = 'Desktop'
    if 'mobile' in user_agent or 'android' in user_agent or 'iphone' in user_agent:
        device = 'Mobile'
    elif 'tablet' in user_agent or 'ipad' in user_agent:
        device = 'Tablet'
    
    return {
        'browser': browser,
        'os': os_name,
        'device': device,
        'raw': user_agent
    }

def extract_domain(url: str) -> str:
    """Extract domain from URL"""
    try:
        if not url.startswith(('http://', 'https://')):
            url = 'http://' + url
        
        from urllib.parse import urlparse
        parsed = urlparse(url)
        return parsed.netloc.lower()
    except Exception:
        return url

def is_suspicious_path(path: str) -> Dict[str, Any]:
    """Check if URL path is suspicious"""
    suspicious_patterns = [
        r'\.\./',  # Directory traversal
        r'%2e%2e%2f',  # Encoded directory traversal
        r'/etc/passwd',  # System files
        r'/proc/',  # Process files
        r'\.env',  # Environment files
        r'wp-admin',  # WordPress admin
        r'phpmyadmin',  # Database admin
        r'admin',  # Admin panels
        r'backup',  # Backup files
        r'\.git',  # Git repositories
        r'\.svn',  # SVN repositories
        r'config\.',  # Config files
        r'\.sql',  # SQL files
        r'\.log',  # Log files
    ]
    
    path_lower = path.lower()
    matches = []
    
    for pattern in suspicious_patterns:
        if re.search(pattern, path_lower):
            matches.append(pattern)
    
    return {
        'is_suspicious': len(matches) > 0,
        'matched_patterns': matches,
        'risk_score': min(len(matches) * 20, 100)
    }

def detect_sql_injection(text: str) -> Dict[str, Any]:
    """Detect potential SQL injection patterns"""
    sql_patterns = [
        r'\bunion\b.*\bselect\b',
        r'\bor\b.*=.*\bor\b',
        r"'.*or.*'.*=.*'",
        r'\bdrop\b.*\btable\b',
        r'\binsert\b.*\binto\b',
        r'\bdelete\b.*\bfrom\b',
        r'\bupdate\b.*\bset\b',
        r'--',
        r'/\*.*\*/',
        r'\bexec\b.*\(',
        r'\bsp_\w+',
        r'\bxp_\w+',
    ]
    
    text_lower = text.lower()
    matches = []
    
    for pattern in sql_patterns:
        if re.search(pattern, text_lower):
            matches.append(pattern)
    
    return {
        'is_sql_injection': len(matches) > 0,
        'matched_patterns': matches,
        'confidence': min(len(matches) * 25, 100)
    }

def detect_xss(text: str) -> Dict[str, Any]:
    """Detect potential XSS patterns"""
    xss_patterns = [
        r'<script[^>]*>',
        r'</script>',
        r'javascript:',
        r'on\w+\s*=',
        r'<iframe[^>]*>',
        r'document\.cookie',
        r'alert\s*\(',
        r'eval\s*\(',
        r'<object[^>]*>',
        r'<embed[^>]*>',
        r'<form[^>]*>',
        r'<img[^>]*onerror',
        r'<svg[^>]*onload',
    ]
    
    text_lower = text.lower()
    matches = []
    
    for pattern in xss_patterns:
        if re.search(pattern, text_lower):
            matches.append(pattern)
    
    return {
        'is_xss': len(matches) > 0,
        'matched_patterns': matches,
        'confidence': min(len(matches) * 30, 100)
    }

def get_geolocation_from_ip(ip: str) -> Dict[str, Any]:
    """Get geolocation from IP (mock implementation)"""
    # This would integrate with a real GeoIP service
    # For now, return mock data based on IP ranges
    
    if ip.startswith('192.168.') or ip.startswith('10.') or ip.startswith('172.'):
        return {
            'country': 'Private Network',
            'city': 'Local',
            'latitude': 0.0,
            'longitude': 0.0,
            'is_private': True
        }
    
    # Mock geolocation based on first octet
    first_octet = int(ip.split('.')[0])
    
    if first_octet < 64:
        return {'country': 'United States', 'city': 'New York', 'latitude': 40.7128, 'longitude': -74.0060}
    elif first_octet < 128:
        return {'country': 'China', 'city': 'Beijing', 'latitude': 39.9042, 'longitude': 116.4074}
    elif first_octet < 192:
        return {'country': 'Russia', 'city': 'Moscow', 'latitude': 55.7558, 'longitude': 37.6173}
    else:
        return {'country': 'Germany', 'city': 'Berlin', 'latitude': 52.5200, 'longitude': 13.4050}

def resolve_hostname(ip: str) -> str:
    """Resolve IP to hostname"""
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except (socket.herror, socket.gaierror):
        return ip

def check_port_open(host: str, port: int, timeout: int = 3) -> bool:
    """Check if port is open on host"""
    try:
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        result = sock.connect_ex((host, port))
        sock.close()
        return result == 0
    except Exception:
        return False

def generate_fake_data(data_type: str, count: int = 1) -> List[Any]:
    """Generate fake data for testing"""
    import random
    
    if data_type == 'ip':
        return [f"{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}.{random.randint(1,255)}" for _ in range(count)]
    elif data_type == 'username':
        usernames = ['admin', 'user', 'guest', 'root', 'administrator', 'test', 'demo', 'support']
        return [random.choice(usernames) for _ in range(count)]
    elif data_type == 'password':
        passwords = ['password', '123456', 'admin', 'root', 'guest', 'test', 'demo', 'password123']
        return [random.choice(passwords) for _ in range(count)]
    elif data_type == 'country':
        countries = ['United States', 'China', 'Russia', 'Germany', 'Brazil', 'India', 'Japan', 'United Kingdom']
        return [random.choice(countries) for _ in range(count)]
    else:
        return [f"fake_{data_type}_{i}" for i in range(count)]

def safe_json_loads(json_str: str, default: Any = None) -> Any:
    """Safely load JSON string"""
    try:
        return json.loads(json_str)
    except (json.JSONDecodeError, TypeError):
        return default

def safe_json_dumps(obj: Any, default: str = "{}") -> str:
    """Safely dump object to JSON string"""
    try:
        return json.dumps(obj, default=str)
    except (TypeError, ValueError):
        return default

def truncate_string(text: str, max_length: int = 100, suffix: str = "...") -> str:
    """Truncate string to maximum length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix

def mask_sensitive_data(text: str, mask_char: str = "*") -> str:
    """Mask sensitive data in text"""
    # Mask email addresses
    text = re.sub(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', 
                  lambda m: m.group(0)[:2] + mask_char * (len(m.group(0)) - 4) + m.group(0)[-2:], text)
    
    # Mask IP addresses (partially)
    text = re.sub(r'\b(\d{1,3})\.(\d{1,3})\.(\d{1,3})\.(\d{1,3})\b',
                  r'\1.\2.***.\4', text)
    
    # Mask potential passwords (simple heuristic)
    text = re.sub(r'(password|pass|pwd)\s*[:=]\s*\S+', 
                  r'\1: ' + mask_char * 8, text, flags=re.IGNORECASE)
    
    return text