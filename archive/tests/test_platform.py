"""
AegisMTD - Platform Test Script
Tests all components and generates sample data
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database
from attack_simulator import AttackSimulator
from geoip_service import GeoIPService
from threat_engine import ThreatEngine
import time

def test_platform():
    print("AegisMTD Platform Test Starting...")
    
    # Initialize components
    db = Database()
    geoip = GeoIPService()
    simulator = AttackSimulator(db, geoip)
    threat_engine = ThreatEngine(db)
    
    print("Database initialized")
    print("GeoIP service ready")
    print("Attack simulator ready")
    print("Threat engine ready")
    
    # Generate test attacks
    print("\nGenerating test attacks...")
    
    test_attacks = [
        ('45.142.212.61', 'directory_scan', '/admin'),
        ('103.253.145.28', 'brute_force', '/login'),
        ('185.220.101.32', 'sql_injection', '/api/users'),
        ('91.219.237.244', 'xss_attack', '/search'),
        ('194.67.93.18', 'bot_scan', '/robots.txt'),
        ('177.54.144.66', 'config_exposure', '/.env'),
        ('202.134.4.210', 'honeypot_hit', '/admin'),
        ('41.77.136.250', 'directory_scan', '/backup'),
        ('195.154.146.35', 'brute_force', '/wp-admin'),
        ('23.129.64.218', 'sql_injection', '/database')
    ]
    
    for ip, attack_type, target in test_attacks:
        simulator.simulate_specific_attack(ip, attack_type, target)
        print(f"  Attack: {attack_type} from {ip} -> {target}")
        time.sleep(0.1)
    
    # Test database
    print("\nTesting database...")
    stats = db.get_attack_stats()
    print(f"  Total attacks: {stats['total_attacks']}")
    print(f"  Total blocked: {stats['total_blocked']}")
    print(f"  Total honeypot: {stats['total_honeypot']}")
    
    # Test threat engine
    print("\nTesting threat engine...")
    threat_level, risk_score = threat_engine.get_threat_level()
    print(f"  Threat level: {threat_level}")
    print(f"  Risk score: {risk_score}")
    
    # Test attack distribution
    distribution = threat_engine.get_attack_distribution()
    print(f"  Attack types: {list(distribution.keys())}")
    
    # Test top attackers
    top = threat_engine.get_top_threats(limit=5)
    print(f"  Top attackers: {len(top)} found")
    
    print("\nPlatform test completed successfully!")
    print("Ready to start Flask app with: python app.py")

if __name__ == '__main__':
    test_platform()