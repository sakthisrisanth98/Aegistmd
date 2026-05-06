"""
Test Dual Mode System
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import Database
from attack_simulator import AttackSimulator
from geoip_service import GeoIPService
from demo_booster import DemoModeBooster

def test_demo_mode():
    print("🧪 Testing Demo Mode System...")
    
    # Initialize components
    db = Database()
    geoip = GeoIPService()
    simulator = AttackSimulator(db, geoip)
    booster = DemoModeBooster(db, simulator)
    
    # Test demo data generation
    print("📊 Generating demo data...")
    
    # Generate some attacks
    demo_ips = ['45.142.212.61', '185.220.101.32', '103.253.145.28']
    demo_types = ['directory_scan', 'brute_force', 'sql_injection']
    
    for i in range(10):
        ip = demo_ips[i % len(demo_ips)]
        attack_type = demo_types[i % len(demo_types)]
        simulator.simulate_specific_attack(ip, attack_type, '/admin')
    
    # Check stats
    stats = db.get_attack_stats()
    print(f"✅ Generated {stats['total_attacks']} attacks")
    
    # Test blocked IPs
    for ip in demo_ips[:2]:
        db.log_blocked_ip(ip, 'Demo blocking test')
    
    blocked = db.get_blocked_ips()
    print(f"✅ Generated {len(blocked)} blocked IPs")
    
    # Test honeypot logs
    for i in range(5):
        ip = demo_ips[i % len(demo_ips)]
        db.log_honeypot_interaction(ip, f'test command {i}', 'ssh')
    
    honeypot_logs = db.get_honeypot_logs()
    print(f"✅ Generated {len(honeypot_logs)} honeypot interactions")
    
    print("🎉 Demo mode test completed successfully!")
    return True

if __name__ == "__main__":
    test_demo_mode()