#!/usr/bin/env python3
"""
Generate Missing Dashboard Data
Creates blocked IPs and honeypot sessions for display
"""

import sys
import os
import random
import time

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database.models import Database

def generate_blocked_ips():
    """Generate blocked IP entries"""
    print("Generating blocked IPs...")
    
    db = Database()
    demo_ips = [
        '45.142.212.61',    # Russia
        '185.220.101.32',   # Netherlands
        '103.253.145.28',   # China
        '91.219.237.244',   # Ukraine
        '194.67.93.18',     # Romania
        '177.54.144.66',    # Brazil
        '202.134.4.210',    # Vietnam
        '41.77.136.250',    # Nigeria
    ]
    
    reasons = [
        'Multiple failed login attempts',
        'SQL injection detected', 
        'Brute force attack',
        'Suspicious scanning activity',
        'Honeypot interaction',
        'Port scanning detected',
        'Malicious payload detected'
    ]
    
    blocked_count = 0
    for i in range(8):
        ip = demo_ips[i % len(demo_ips)]
        reason = random.choice(reasons)
        
        try:
            db.block_ip(ip, reason, 'temporary')
            print(f"  ✓ Blocked {ip}: {reason}")
            blocked_count += 1
        except Exception as e:
            print(f"  ✗ Failed to block {ip}: {e}")
    
    return blocked_count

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
            print(f"  ✓ Created {session_type} session from {ip}")
            session_count += 1
        except Exception as e:
            print(f"  ✗ Failed to create session from {ip}: {e}")
    
    return session_count

def main():
    print("🛡️ AegisMTD - Generating Missing Dashboard Data")
    print("=" * 50)
    
    try:
        # Generate blocked IPs
        blocked_count = generate_blocked_ips()
        print(f"Generated {blocked_count} blocked IPs")
        
        # Generate honeypot sessions
        session_count = generate_honeypot_sessions()
        print(f"Generated {session_count} honeypot sessions")
        
        # Verify data
        print("\nVerifying data...")
        db = Database()
        stats = db.get_dashboard_stats()
        
        print(f"✓ Total attacks: {stats['total_attacks']}")
        print(f"✓ Blocked IPs: {stats['blocked_ips']}")
        print(f"✓ Honeypot sessions: {stats['honeypot_sessions']}")
        print(f"✓ Top attackers: {len(stats['top_attackers'])}")
        
        print("\n🎉 Dashboard data generation complete!")
        print("Restart the platform to see the changes.")
        
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    main()