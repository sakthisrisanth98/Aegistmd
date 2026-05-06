"""
AegisMTD: Dual-Mode Deception-Based Cloud Cyber Defense Platform
Configuration Management
"""

import os
from datetime import datetime

class Config:
    """Main configuration class"""
    
    # Platform Identity
    PLATFORM_NAME = "AegisMTD"
    PLATFORM_TITLE = "Dual-Mode Deception-Based Cloud Cyber Defense Platform"
    VERSION = "2.0.0"
    
    # Database Configuration
    DATABASE_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data', 'aegis.db')
    DATABASE_TIMEOUT = 30.0
    
    # Flask Configuration
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'aegis-mtd-secret-key-2024'
    HOST = '0.0.0.0'
    PORT = 5000
    DEBUG = False
    
    # Mode Configuration
    DEFAULT_MODE = 'demo'  # 'demo' or 'real'
    
    # Demo Mode Settings
    DEMO_ATTACK_INTERVAL = (10, 30)  # seconds between attacks
    DEMO_BURST_PROBABILITY = 0.3
    DEMO_ATTACK_TYPES = [
        'brute_force', 'sql_injection', 'xss_attack', 'directory_scan',
        'path_traversal', 'api_abuse', 'credential_stuffing', 'bot_scraping',
        'port_scan', 'malicious_crawler'
    ]
    
    # Real Mode Settings
    REAL_MODE_DETECTION_ENABLED = True
    REAL_MODE_HONEYPOTS_ENABLED = True
    REAL_MODE_DECEPTION_ENABLED = True
    
    # Risk Scoring
    RISK_WEIGHTS = {
        'brute_force': 8,
        'sql_injection': 9,
        'xss_attack': 7,
        'directory_scan': 4,
        'path_traversal': 6,
        'api_abuse': 5,
        'credential_stuffing': 8,
        'bot_scraping': 3,
        'port_scan': 5,
        'malicious_crawler': 3,
        'honeypot_interaction': 9
    }
    
    # Response Thresholds
    RISK_THRESHOLDS = {
        'low': 20,
        'medium': 50,
        'high': 75,
        'critical': 90
    }
    
    # Firewall Settings
    TEMP_BLOCK_DURATION = 3600  # 1 hour
    PERM_BLOCK_THRESHOLD = 5    # attacks before permanent block
    
    # Deception Settings
    HONEYPOT_PORTS = {
        'ssh': 2222,
        'ftp': 2121,
        'telnet': 2323,
        'mysql': 3306
    }
    
    # GeoIP Settings
    GEOIP_FALLBACK_LOCATIONS = [
        {'country': 'Russia', 'city': 'Moscow', 'lat': 55.7558, 'lng': 37.6173},
        {'country': 'China', 'city': 'Beijing', 'lat': 39.9042, 'lng': 116.4074},
        {'country': 'USA', 'city': 'New York', 'lat': 40.7128, 'lng': -74.0060},
        {'country': 'Germany', 'city': 'Berlin', 'lat': 52.5200, 'lng': 13.4050},
        {'country': 'Brazil', 'city': 'São Paulo', 'lat': -23.5505, 'lng': -46.6333}
    ]
    
    # Dashboard Settings
    MAX_RECENT_ACTIVITIES = 100
    MAX_GLOBE_MARKERS = 500
    CHART_DATA_HOURS = 24
    
    # Logging
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    
    @classmethod
    def get_database_path(cls):
        """Ensure database directory exists and return path"""
        db_dir = os.path.dirname(cls.DATABASE_PATH)
        os.makedirs(db_dir, exist_ok=True)
        return cls.DATABASE_PATH