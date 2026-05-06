"""
AegisMTD Demo Attack Simulator
Generates realistic attack events for demonstration mode
"""

import threading
import time
import random
from typing import Dict, Any, List
from datetime import datetime, timedelta

from config import Config

class DemoAttackSimulator:
    """Generates realistic simulated attacks for demo mode"""
    
    def __init__(self, event_pipeline, mode_controller):
        self.event_pipeline = event_pipeline
        self.mode_controller = mode_controller
        self.running = False
        self.simulator_thread = None
        self.auto_attack_counter = 0
        
        # Demo attack configuration
        self.demo_ips = [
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
        
        self.attack_patterns = {
            'brute_force': {
                'targets': ['/login', '/admin', '/wp-admin', '/administrator'],
                'evidence': ['Multiple failed login attempts', 'Password guessing detected'],
                'severity': 'HIGH'
            },
            'sql_injection': {
                'targets': ['/search', '/product', '/user', '/api/data'],
                'evidence': ['SQL injection payload detected', 'Database query manipulation'],
                'severity': 'HIGH'
            },
            'xss_attack': {
                'targets': ['/comment', '/search', '/contact', '/feedback'],
                'evidence': ['XSS payload detected', 'Script injection attempt'],
                'severity': 'HIGH'
            },
            'directory_scan': {
                'targets': ['/admin', '/.env', '/config', '/backup', '/.git'],
                'evidence': ['Directory enumeration', 'Sensitive file access attempt'],
                'severity': 'MEDIUM'
            },
            'path_traversal': {
                'targets': ['/file', '/download', '/image', '/document'],
                'evidence': ['Path traversal attempt', 'Directory traversal detected'],
                'severity': 'MEDIUM'
            },
            'api_abuse': {
                'targets': ['/api/users', '/api/admin', '/api/config', '/api/data'],
                'evidence': ['API endpoint abuse', 'Unauthorized API access'],
                'severity': 'MEDIUM'
            },
            'credential_stuffing': {
                'targets': ['/login', '/signin', '/auth'],
                'evidence': ['Credential stuffing attack', 'Automated login attempts'],
                'severity': 'HIGH'
            },
            'bot_scraping': {
                'targets': ['/products', '/users', '/data', '/content'],
                'evidence': ['Automated scraping detected', 'Bot activity'],
                'severity': 'LOW'
            },
            'port_scan': {
                'targets': ['22', '80', '443', '3306', '5432'],
                'evidence': ['Port scanning activity', 'Network reconnaissance'],
                'severity': 'MEDIUM'
            },
            'malicious_crawler': {
                'targets': ['/robots.txt', '/sitemap.xml', '/.well-known'],
                'evidence': ['Malicious crawler detected', 'Suspicious user agent'],
                'severity': 'LOW'
            }
        }
        
        # Mode change listener
        self.mode_controller.add_mode_listener(self._on_mode_change)
        
        print("Demo Attack Simulator initialized")
    
    def start(self):
        """Start the demo attack simulator"""
        if not self.running and self.mode_controller.is_demo_mode():
            self.running = True
            self.simulator_thread = threading.Thread(target=self._simulation_loop, daemon=True)
            self.simulator_thread.start()
            print("Demo Attack Simulator started")
    
    def stop(self):
        """Stop the demo attack simulator"""
        if self.running:
            self.running = False
            if self.simulator_thread:
                self.simulator_thread.join(timeout=5)
            print("Demo Attack Simulator stopped")
    
    def _on_mode_change(self, old_mode: str, new_mode: str):
        """Handle mode changes"""
        if new_mode == 'demo' and not self.running:
            self.start()
        elif new_mode == 'real' and self.running:
            self.stop()
    
    def _simulation_loop(self):
        """Main simulation loop"""
        print("Demo simulation loop started")
        
        while self.running and self.mode_controller.is_demo_mode():
            try:
                # Generate single attack
                self._generate_single_attack()
                self.auto_attack_counter += 1

                # Presentation ratio: per 50 auto attacks add
                # 1 honeypot hit, 1 blocked IP, and 1 mutation.
                if self.auto_attack_counter % 50 == 0:
                    self.generate_honeypot_sessions(1)
                    self.generate_blocked_ips(1)
                    self.generate_demo_mutation()
                
                # Fixed cadence: 50 attacks per minute.
                wait_time = 1.2
                time.sleep(wait_time)
                
            except Exception as e:
                print(f" Demo simulation error: {e}")
                time.sleep(5)
    
    def _generate_single_attack(self):
        """Generate a single demo attack"""
        try:
            # Select attack type
            attack_types = ['brute_force', 'sql_injection', 'xss_attack', 'directory_scan', 'port_scan']
            attack_type = random.choice(attack_types)
            pattern = self.attack_patterns.get(attack_type, {})
            
            # Select attacker IP
            source_ip = random.choice(self.demo_ips)
            
            # Create attack event
            event = {
                'source': 'simulator',
                'source_ip': source_ip,
                'source_port': random.randint(32768, 65535),
                'event_type': attack_type,
                'attack_type': attack_type,
                'destination': random.choice(pattern.get('targets', ['/'])),
                'severity': pattern.get('severity', 'MEDIUM'),
                'evidence': random.choice(pattern.get('evidence', ['Simulated attack'])),
                'timestamp': datetime.now().isoformat(),
                'user_agent': self._get_malicious_user_agent(),
                'method': random.choice(['GET', 'POST', 'PUT', 'DELETE'])
            }
            
            # Add attack-specific details
            if attack_type == 'brute_force':
                event['attempted_username'] = random.choice(['admin', 'root', 'user', 'test'])
                event['attempted_password'] = random.choice(['password', '123456', 'admin', 'root'])
            
            elif attack_type == 'sql_injection':
                event['payload'] = random.choice([
                    "' OR '1'='1",
                    "'; DROP TABLE users; --",
                    "' UNION SELECT * FROM passwords --"
                ])
            
            elif attack_type == 'xss_attack':
                event['payload'] = random.choice([
                    "<script>alert('XSS')</script>",
                    "javascript:alert('XSS')",
                    "<img src=x onerror=alert('XSS')>"
                ])
            
            # Send to pipeline
            self.event_pipeline.ingest_event(event)
            
        except Exception as e:
            print(f" Single attack generation error: {e}")
    
    def generate_burst_attacks(self, count: int = 10) -> int:
        """Generate multiple attacks quickly for testing"""
        generated = 0
        try:
            for i in range(count):
                self._generate_single_attack()
                generated += 1
                time.sleep(0.1)  # Small delay
            
            print(f" Generated {generated} burst attacks")
            return generated
            
        except Exception as e:
            print(f" Burst attack generation error: {e}")
            return generated
    
    def generate_blocked_ips(self, count: int = 5) -> int:
        """Generate blocked IP entries"""
        try:
            blocked_count = 0
            from database.models import Database
            db = Database()
            existing_demo_blocks = {
                row['ip'] for row in db.get_blocked_ips(active_only=True, limit=10000, mode='demo')
            }
            for _ in range(count):
                available_demo_ips = [ip for ip in self.demo_ips if ip not in existing_demo_blocks]
                ip = random.choice(available_demo_ips or self.demo_ips)
                reason = random.choice([
                    'Multiple failed login attempts',
                    'SQL injection detected', 
                    'Brute force attack',
                    'Suspicious scanning activity',
                    'Honeypot interaction'
                ])
                
                db.block_ip(ip, reason, 'temporary')
                existing_demo_blocks.add(ip)
                blocked_count += 1
                print(f" Blocked IP {ip}: {reason}")
            
            return blocked_count
        except Exception as e:
            print(f" Blocked IP generation error: {e}")
            return 0
    
    def generate_honeypot_sessions(self, count: int = 8) -> int:
        """Generate honeypot session entries"""
        try:
            session_count = 0
            for _ in range(count):
                ip = random.choice(self.demo_ips)
                session_type = random.choice(['ssh', 'web', 'ftp'])
                username = random.choice(['root', 'admin', 'user', 'test'])
                password = random.choice(['password', '123456', 'admin', 'root'])
                
                # Actually create honeypot session in database
                from database.models import Database
                db = Database()
                db.log_honeypot_session(
                    source_ip=ip,
                    session_type=session_type,
                    username=username,
                    password=password,
                    commands='ls -la; whoami; cat /etc/passwd',
                    paths='/admin/login; /wp-admin/; /config.php'
                )
                session_count += 1
                print(f" Created honeypot session: {session_type} from {ip}")
                time.sleep(0.1)
            
            return session_count
        except Exception as e:
            print(f" Honeypot session generation error: {e}")
            return 0

    def generate_demo_mutation(self, count: int = 1) -> int:
        """Generate demo mutation entries"""
        try:
            mutation_count = 0
            from database.models import Database
            db = Database()
            conn = db.get_connection()
            cursor = conn.cursor()

            for _ in range(count):
                mutation_index = self.auto_attack_counter // 50
                cursor.execute('''
                    INSERT INTO mutations (mutation_type, previous_value, new_value, reason)
                    VALUES (?, ?, ?, ?)
                ''', (
                    'service_port_rotation',
                    f'web:{8080 + mutation_index}',
                    f'web:{8443 + mutation_index}',
                    f'Demo service mutation auto batch #{mutation_index}'
                ))
                mutation_count += 1

            conn.commit()
            conn.close()
            print(f" Created {mutation_count} demo mutation entries")
            return mutation_count
        except Exception as e:
            print(f" Demo mutation generation error: {e}")
            return 0
    
    def _get_malicious_user_agent(self) -> str:
        """Get a realistic malicious user agent"""
        malicious_agents = [
            'Mozilla/5.0 (compatible; Baiduspider/2.0)',
            'sqlmap/1.4.7#stable',
            'Nikto/2.1.6',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
            'python-requests/2.25.1',
            'curl/7.68.0',
            'Wget/1.20.3'
        ]
        return random.choice(malicious_agents)
    
    def generate_honeypot_interaction(self, source_ip: str = None):
        """Generate a honeypot interaction event"""
        try:
            if not source_ip:
                source_ip = random.choice(self.demo_ips)
            
            session_types = ['ssh', 'web', 'ftp']
            session_type = random.choice(session_types)
            
            event = {
                'source': 'honeypot',
                'source_ip': source_ip,
                'event_type': 'honeypot_interaction',
                'attack_type': 'honeypot_interaction',
                'session_type': session_type,
                'severity': 'HIGH',
                'evidence': f'{session_type.upper()} honeypot interaction',
                'timestamp': datetime.now().isoformat()
            }
            
            if session_type == 'ssh':
                event['attempted_username'] = random.choice(['root', 'admin', 'user'])
                event['attempted_password'] = random.choice(['password', '123456', 'admin'])
                event['commands'] = random.choice([
                    'ls -la',
                    'cat /etc/passwd',
                    'whoami'
                ])
            
            elif session_type == 'web':
                event['requested_paths'] = random.choice([
                    '/admin/login',
                    '/wp-admin/',
                    '/config.php'
                ])
            
            self.event_pipeline.ingest_event(event)
            
        except Exception as e:
            print(f" Honeypot interaction generation error: {e}")
    
    def initialize_demo_data(self) -> Dict[str, int]:
        """Initialize demo mode with initial attack data"""
        try:
            print(" Initializing demo data...")
            
            counts = {
                'attacks': 0,
                'honeypot_interactions': 0,
                'burst_attacks': 0
            }
            
            # Generate initial attacks
            for _ in range(25):
                self._generate_single_attack()
                counts['attacks'] += 1
                time.sleep(0.1)
            
            # Generate some honeypot interactions
            for _ in range(8):
                self.generate_honeypot_interaction()
                counts['honeypot_interactions'] += 1
                time.sleep(0.1)
            
            print(f" Demo data initialized: {counts}")
            return counts
            
        except Exception as e:
            print(f" Demo data initialization error: {e}")
            return {'error': str(e)}
    
    def get_simulator_stats(self) -> Dict[str, Any]:
        """Get simulator statistics"""
        return {
            'running': self.running,
            'mode': self.mode_controller.get_current_mode(),
            'demo_ips': len(self.demo_ips),
            'patterns': len(self.attack_patterns)
        }
