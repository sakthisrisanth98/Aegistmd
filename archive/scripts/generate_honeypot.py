#!/usr/bin/env python3
"""
Generate Honeypot Sessions
"""

import sys
import os
import random

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database.models import Database

def generate_honeypot_sessions():
    """Generate honeypot session entries"""
    print("Generating honeypot sessions...")
    
    db = Database()
    demo_ips = [
        '45.142.212.61', '185.220.101.32', '103.253.145.28', 
        '91.219.237.244', '194.67.93.18', '177.54.144.66'
    ]
    
    session_count = 0
    for i in range(10):
        ip = random.choice(demo_ips)
        session_type = random.choice(['ssh', 'web', 'ftp'])
        username = random.choice(['root', 'admin', 'user', 'test'])
        password = random.choice(['password', '123456', 'admin', 'root'])
        
        commands = random.choice([
            'ls -la; whoami; cat /etc/passwd',
            'ps aux; netstat -an; uname -a',
            'find / -name "*.conf"; cat /etc/shadow'
        ])
        
        paths = random.choice([
            '/admin/login; /wp-admin/; /config.php',
            '/phpmyadmin/; /.env; /backup/',
            '/api/admin; /dashboard/; /login.php'
        ])
        
        try:
            db.log_honeypot_session(
                source_ip=ip,
                session_type=session_type,
                username=username,
                password=password,
                commands=commands,
                paths=paths
            )
            print(f"  OK Created {session_type} session from {ip}")
            session_count += 1
        except Exception as e:
            print(f"  ERROR Failed to create session from {ip}: {e}")
    
    return session_count

if __name__ == "__main__":
    print("AegisMTD - Generating Honeypot Sessions")
    print("=" * 40)
    
    try:
        session_count = generate_honeypot_sessions()
        print(f"Generated {session_count} honeypot sessions")
        
        # Verify data
        db = Database()
        stats = db.get_dashboard_stats()
        print(f"Total honeypot sessions: {stats['honeypot_sessions']}")
        print("SUCCESS: Honeypot sessions generated!")
        
    except Exception as e:
        print(f"ERROR: {e}")