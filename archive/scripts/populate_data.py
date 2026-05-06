#!/usr/bin/env python3
"""
AegisMTD Data Population Script
Ensures database has sample data for dashboard display
"""

import sys
import os
import random
from datetime import datetime, timedelta

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database.models import Database
from config import Config

def populate_sample_data():
    """Populate database with sample data"""
    print("Populating AegisMTD database with sample data...")
    
    db = Database()
    
    # Sample IPs from different countries
    sample_ips = [
        '45.142.212.61',    # Russia
        '185.220.101.32',   # Netherlands  
        '103.253.145.28',   # China
        '91.219.237.244',   # Ukraine
        '194.67.93.18',     # Romania
        '177.54.144.66',    # Brazil
        '202.134.4.210',    # Vietnam
        '41.77.136.250',    # Nigeria
        '195.154.146.35',   # France
        '23.129.64.218'     # USA
    ]
    
    attack_types = [
        'brute_force', 'sql_injection', 'xss_attack', 
        'directory_scan', 'port_scan', 'path_traversal'
    ]
    
    severities = ['LOW', 'MEDIUM', 'HIGH', 'CRITICAL']
    
    # Generate attacks
    print("Creating sample attacks...")
    for i in range(50):
        ip = random.choice(sample_ips)
        attack_type = random.choice(attack_types)
        severity = random.choice(severities)
        
        db.log_attack(
            mode='demo',
            source_ip=ip,
            source_port=random.randint(32768, 65535),
            destination=f"/{random.choice(['admin', 'login', 'api', 'data'])}",
            attack_type=attack_type,
            severity=severity,
            risk_score=random.randint(20, 90),
            evidence=f"{attack_type.replace('_', ' ').title()} detected from {ip}"
        )
    
    # Generate blocked IPs
    print("Creating blocked IPs...")
    for i in range(8):
        ip = random.choice(sample_ips)
        reason = random.choice([
            'Multiple failed login attempts',
            'SQL injection detected',
            'Brute force attack',
            'Suspicious scanning activity',
            'Honeypot interaction'
        ])
        
        db.block_ip(ip, reason, 'temporary')
    
    # Generate honeypot sessions
    print("Creating honeypot sessions...")
    session_types = ['ssh', 'web', 'ftp']
    usernames = ['root', 'admin', 'user', 'test']
    passwords = ['password', '123456', 'admin', 'root']
    
    for i in range(12):
        ip = random.choice(sample_ips)
        session_type = random.choice(session_types)
        username = random.choice(usernames)
        password = random.choice(passwords)
        
        commands = random.choice([
            'ls -la; whoami; cat /etc/passwd',
            'ps aux; netstat -an; uname -a',
            'find / -name "*.conf"; cat /etc/shadow'
        ])
        
        paths = random.choice([
            '/admin/login; /wp-admin/; /config.php',
            '/backup/; /.env; /database.sql',
            '/api/users; /api/admin; /api/config'
        ])
        
        db.log_honeypot_session(
            source_ip=ip,
            session_type=session_type,
            username=username,
            password=password,
            commands=commands,
            paths=paths
        )
    
    # Generate some incidents
    print("Creating incidents...")
    for i in range(5):
        ip = random.choice(sample_ips)
        attack_type = random.choice(attack_types)
        severity = random.choice(['MEDIUM', 'HIGH', 'CRITICAL'])
        
        db.create_incident(
            title=f"{attack_type.replace('_', ' ').title()} from {ip}",
            description=f"Detected {attack_type} attack from {ip}",
            severity=severity,
            source_ip=ip,
            attack_type=attack_type
        )
    
    print("Sample data population completed!")
    
    # Print statistics
    stats = db.get_dashboard_stats()
    print(f"\nDatabase Statistics:")
    print(f"- Total Attacks: {stats.get('total_attacks', 0)}")
    print(f"- Blocked IPs: {stats.get('blocked_ips', 0)}")
    print(f"- Honeypot Sessions: {stats.get('honeypot_sessions', 0)}")
    print(f"- Open Incidents: {stats.get('open_incidents', 0)}")
    print(f"- Top Attackers: {len(stats.get('top_attackers', []))}")

if __name__ == "__main__":
    populate_sample_data()