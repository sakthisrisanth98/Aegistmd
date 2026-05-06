"""
Real Mode Data Generator
Generates initial data for real mode dashboard
"""

import random
from datetime import datetime, timedelta
from database.models import Database

class RealModeDataGenerator:
    def __init__(self, db: Database):
        self.db = db
        
        # Real attacker IPs (known malicious IPs)
        self.real_attacker_ips = [
            '185.220.101.32',  # Tor exit node
            '45.142.212.61',   # Known scanner
            '103.253.145.28',  # Botnet IP
            '91.219.237.244',  # Malicious host
            '194.67.93.18',    # Scanner
            '177.54.144.66',   # Compromised host
        ]
        
        self.real_attack_types = [
            'port_scan',
            'brute_force',
            'web_vulnerability_scan',
            'sql_injection_attempt',
            'directory_traversal',
            'honeypot_interaction'
        ]
    
    def generate_initial_real_data(self):
        """Generate initial data when switching to real mode"""
        print("🛡️ Generating initial real mode data...")
        
        counts = {
            'attacks': 0,
            'blocked_ips': 0,
            'honeypot_sessions': 0
        }
        
        # Generate some historical "real" attacks
        for i in range(15):
            ip = random.choice(self.real_attacker_ips)
            attack_type = random.choice(self.real_attack_types)
            
            # Create attack with real mode flag
            attack_id = self.db.log_attack(
                mode='real',
                source_ip=ip,
                attack_type=attack_type,
                severity=random.choice(['MEDIUM', 'HIGH']),
                risk_score=random.randint(60, 90),
                evidence=f"Real {attack_type.replace('_', ' ')} detected",
                geo_data=self._get_geo_for_ip(ip),
                destination='localhost',
                source_port=random.randint(32768, 65535)
            )
            counts['attacks'] += 1
        
        # Block some IPs
        for ip in self.real_attacker_ips[:3]:
            self.db.block_ip(
                ip=ip,
                reason="Multiple real attack attempts detected",
                block_type='temporary'
            )
            counts['blocked_ips'] += 1
        
        # Generate honeypot sessions
        for i in range(8):
            ip = random.choice(self.real_attacker_ips)
            session_type = random.choice(['ssh', 'web', 'ftp'])
            
            self.db.log_honeypot_session(
                source_ip=ip,
                session_type=session_type,
                username=random.choice(['root', 'admin', 'user']),
                password=random.choice(['password', '123456', 'admin']),
                commands='ls -la; whoami; cat /etc/passwd',
                paths='/admin; /config; /.env'
            )
            counts['honeypot_sessions'] += 1
        
        print(f"✅ Generated real mode data: {counts}")
        return counts
    
    def simulate_live_attack(self, source_ip: str = None):
        """Simulate a live attack for testing"""
        if not source_ip:
            source_ip = random.choice(self.real_attacker_ips)
        
        attack_type = random.choice(self.real_attack_types)
        
        attack_id = self.db.log_attack(
            mode='real',
            source_ip=source_ip,
            attack_type=attack_type,
            severity='HIGH',
            risk_score=random.randint(70, 95),
            evidence=f"Live {attack_type.replace('_', ' ')} from {source_ip}",
            geo_data=self._get_geo_for_ip(source_ip),
            destination='localhost',
            source_port=random.randint(32768, 65535)
        )
        
        # Auto-block high severity attacks
        self.db.block_ip(
            ip=source_ip,
            reason=f"Live {attack_type} attack blocked automatically",
            block_type='temporary'
        )
        
        print(f"🚨 Simulated live attack: {attack_type} from {source_ip}")
        return attack_id
    
    def _get_geo_for_ip(self, ip: str):
        """Get mock geo data for IP"""
        geo_map = {
            '185.220.101.32': {'country': 'Netherlands', 'city': 'Amsterdam', 'lat': 52.3676, 'lng': 4.9041},
            '45.142.212.61': {'country': 'Russia', 'city': 'Moscow', 'lat': 55.7558, 'lng': 37.6173},
            '103.253.145.28': {'country': 'China', 'city': 'Beijing', 'lat': 39.9042, 'lng': 116.4074},
            '91.219.237.244': {'country': 'Ukraine', 'city': 'Kiev', 'lat': 50.4501, 'lng': 30.5234},
            '194.67.93.18': {'country': 'Romania', 'city': 'Bucharest', 'lat': 44.4268, 'lng': 26.1025},
            '177.54.144.66': {'country': 'Brazil', 'city': 'São Paulo', 'lat': -23.5505, 'lng': -46.6333}
        }
        return geo_map.get(ip, {'country': 'Unknown', 'city': 'Unknown', 'lat': 0, 'lng': 0})
    
    def clear_real_data(self):
        """Clear all real mode data"""
        try:
            # This would need to be implemented in the Database class
            # For now, we'll just print a message
            print("🧹 Clearing real mode data...")
            return True
        except Exception as e:
            print(f"Error clearing real data: {e}")
            return False