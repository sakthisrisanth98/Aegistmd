"""
AegisMTD - Web Attack Detection Engine
Real-time HTTP request monitoring and threat detection
"""

from flask import request
from datetime import datetime, timedelta
from collections import defaultdict
import re
import time

class WebAttackDetector:
    """Real-time web attack detection using Flask middleware"""
    
    def __init__(self, db, geoip_service):
        self.db = db
        self.geoip = geoip_service
        
        # Attack patterns
        self.suspicious_paths = {
            '/admin': 'directory_scan',
            '/login': 'brute_force',
            '/.env': 'config_exposure',
            '/phpmyadmin': 'directory_scan',
            '/wp-admin': 'directory_scan',
            '/config': 'config_exposure',
            '/backup': 'directory_scan',
            '/test': 'directory_scan',
            '/.git': 'config_exposure',
            '/api/v1': 'api_scan',
            '/xmlrpc.php': 'bot_scan',
            '/wp-login.php': 'brute_force',
            '/.aws': 'config_exposure',
            '/database': 'directory_scan',
            '/db': 'directory_scan',
            '/sql': 'directory_scan',
            '/.ssh': 'config_exposure',
            '/shell': 'directory_scan',
            '/console': 'directory_scan'
        }
        
        # SQL injection patterns
        self.sql_patterns = [
            r"(\bunion\b.*\bselect\b)",
            r"(\bor\b.*=.*)",
            r"(\band\b.*=.*)",
            r"(';.*--)",
            r"(\bdrop\b.*\btable\b)",
            r"(\binsert\b.*\binto\b)",
            r"(\bupdate\b.*\bset\b)"
        ]
        
        # XSS patterns
        self.xss_patterns = [
            r"<script[^>]*>.*?</script>",
            r"javascript:",
            r"onerror\s*=",
            r"onload\s*="
        ]
        
        # Track IP activity
        self.ip_requests = defaultdict(list)
        self.ip_attacks = defaultdict(int)
        self.blocked_ips = set()
        
        # Thresholds
        self.rate_limit = 100  # requests per minute
        self.attack_threshold = 5  # attacks before blocking
        
    def inspect_request(self):
        """Inspect incoming HTTP request for threats"""
        ip = self.get_client_ip()
        path = request.path
        method = request.method
        user_agent = request.headers.get('User-Agent', '')
        
        # Skip API and static file requests from monitoring
        if path.startswith('/api/') or path.startswith('/static/'):
            return None
        
        # Check if IP is already blocked
        if ip in self.blocked_ips:
            return {
                'blocked': True,
                'ip': ip,
                'reason': 'Previously blocked'
            }
        
        # Rate limiting check
        if self.check_rate_limit(ip):
            return self.create_threat(ip, 'rate_limit_exceeded', 'HIGH', path)
        
        # Check for suspicious paths
        threat = self.check_suspicious_path(ip, path)
        if threat:
            return threat
        
        # Check for SQL injection
        threat = self.check_sql_injection(ip, path)
        if threat:
            return threat
        
        # Check for XSS
        threat = self.check_xss(ip, path)
        if threat:
            return threat
        
        # Check for bot activity
        threat = self.check_bot_activity(ip, user_agent)
        if threat:
            return threat
        
        # Log normal request
        self.log_request(ip, path, method)
        
        return None
    
    def check_suspicious_path(self, ip, path):
        """Check if path matches known attack patterns"""
        for pattern, attack_type in self.suspicious_paths.items():
            if pattern in path.lower():
                return self.create_threat(ip, attack_type, 'HIGH', path)
        return None
    
    def check_sql_injection(self, ip, path):
        """Detect SQL injection attempts"""
        query_string = request.query_string.decode('utf-8', errors='ignore').lower()
        full_path = (path + '?' + query_string).lower()
        
        for pattern in self.sql_patterns:
            if re.search(pattern, full_path, re.IGNORECASE):
                return self.create_threat(ip, 'sql_injection', 'CRITICAL', path)
        return None
    
    def check_xss(self, ip, path):
        """Detect XSS attempts"""
        query_string = request.query_string.decode('utf-8', errors='ignore')
        full_path = path + '?' + query_string
        
        for pattern in self.xss_patterns:
            if re.search(pattern, full_path, re.IGNORECASE):
                return self.create_threat(ip, 'xss_attack', 'HIGH', path)
        return None
    
    def check_bot_activity(self, ip, user_agent):
        """Detect malicious bot activity"""
        bot_signatures = ['bot', 'crawler', 'spider', 'scraper', 'scanner', 'nikto', 'nmap']
        ua_lower = user_agent.lower()
        
        for sig in bot_signatures:
            if sig in ua_lower:
                return self.create_threat(ip, 'bot_scan', 'MEDIUM', request.path)
        return None
    
    def check_rate_limit(self, ip):
        """Check if IP exceeds rate limit"""
        now = time.time()
        minute_ago = now - 60
        
        # Clean old requests
        self.ip_requests[ip] = [t for t in self.ip_requests[ip] if t > minute_ago]
        
        # Add current request
        self.ip_requests[ip].append(now)
        
        # Check if exceeded
        return len(self.ip_requests[ip]) > self.rate_limit
    
    def create_threat(self, ip, attack_type, severity, target):
        """Create threat object and update counters"""
        self.ip_attacks[ip] += 1
        
        # Get geolocation
        geo = self.geoip.lookup(ip)
        
        threat = {
            'ip': ip,
            'attack_type': attack_type,
            'severity': severity,
            'target': target,
            'timestamp': datetime.now().isoformat(),
            'country': geo.get('country', 'Unknown'),
            'city': geo.get('city', 'Unknown'),
            'risk_score': self.calculate_risk_score(attack_type, severity),
            'attack_count': self.ip_attacks[ip]
        }
        
        # Log to database
        self.db.log_attack(
            ip=ip,
            attack_type=attack_type,
            severity=severity,
            target=target
        )
        
        # Auto-block if threshold exceeded
        if self.ip_attacks[ip] >= self.attack_threshold:
            self.block_ip(ip, attack_type)
            threat['blocked'] = True
        
        return threat
    
    def calculate_risk_score(self, attack_type, severity):
        """Calculate risk score based on attack type and severity"""
        base_scores = {
            'sql_injection': 95,
            'xss_attack': 85,
            'brute_force': 80,
            'config_exposure': 75,
            'directory_scan': 60,
            'bot_scan': 50,
            'rate_limit_exceeded': 70,
            'api_scan': 65
        }
        
        severity_multiplier = {
            'CRITICAL': 1.0,
            'HIGH': 0.9,
            'MEDIUM': 0.7,
            'LOW': 0.5
        }
        
        base = base_scores.get(attack_type, 50)
        multiplier = severity_multiplier.get(severity, 0.5)
        
        return int(base * multiplier)
    
    def block_ip(self, ip, reason):
        """Block an IP address"""
        self.blocked_ips.add(ip)
        self.db.log_blocked_ip(ip, reason)
    
    def log_request(self, ip, path, method):
        """Log normal request for analytics"""
        # Only log for monitoring, not stored in DB
        pass
    
    def get_client_ip(self):
        """Get real client IP (handles proxies)"""
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0].strip()
        elif request.headers.get('X-Real-IP'):
            return request.headers.get('X-Real-IP')
        else:
            return request.remote_addr or '0.0.0.0'
    
    def get_blocked_ips(self):
        """Get list of blocked IPs"""
        return list(self.blocked_ips)
    
    def unblock_ip(self, ip):
        """Unblock an IP address"""
        if ip in self.blocked_ips:
            self.blocked_ips.remove(ip)
            return True
        return False
