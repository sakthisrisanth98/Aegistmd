"""
AegisMTD - Real Attack Detection Engine
Detects actual attacks against your AWS server
"""

import subprocess
import re
import os
from datetime import datetime
import threading
import time

class RealAttackDetector:
    def __init__(self, database, geoip_service):
        self.db = database
        self.geoip = geoip_service
        self.monitored_ports = [22, 80, 443, 21, 23, 25, 53, 110, 143, 993, 995]
        self.running = False
        
    def start_monitoring(self):
        """Start real attack monitoring"""
        self.running = True
        
        # Monitor multiple sources
        threading.Thread(target=self._monitor_auth_logs, daemon=True).start()
        threading.Thread(target=self._monitor_nginx_logs, daemon=True).start()
        threading.Thread(target=self._monitor_netstat, daemon=True).start()
        threading.Thread(target=self._monitor_iptables, daemon=True).start()
        
        print("[RealAttackDetector] Started monitoring for real attacks")
    
    def _monitor_auth_logs(self):
        """Monitor SSH brute force attempts"""
        try:
            # Monitor auth.log for SSH attacks
            cmd = "tail -f /var/log/auth.log 2>/dev/null || tail -f /var/log/secure 2>/dev/null"
            process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE, text=True)
            
            for line in iter(process.stdout.readline, ''):
                if not self.running:
                    break
                self._analyze_auth_line(line.strip())
                
        except Exception as e:
            print(f"[RealAttackDetector] Auth log monitoring error: {e}")
    
    def _monitor_nginx_logs(self):
        """Monitor web server access logs"""
        try:
            # Monitor nginx access logs
            cmd = "tail -f /var/log/nginx/access.log 2>/dev/null"
            process = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, 
                                     stderr=subprocess.PIPE, text=True)
            
            for line in iter(process.stdout.readline, ''):
                if not self.running:
                    break
                self._analyze_web_line(line.strip())
                
        except Exception as e:
            print(f"[RealAttackDetector] Nginx log monitoring error: {e}")
    
    def _monitor_netstat(self):
        """Monitor network connections for port scans"""
        while self.running:
            try:
                # Check for suspicious connection patterns
                result = subprocess.run(['netstat', '-tuln'], capture_output=True, text=True)
                self._analyze_netstat_output(result.stdout)
                time.sleep(10)
            except Exception as e:
                print(f"[RealAttackDetector] Netstat monitoring error: {e}")
                time.sleep(30)
    
    def _monitor_iptables(self):
        """Monitor iptables for dropped packets (port scans)"""
        while self.running:
            try:
                # Check iptables logs for dropped packets
                result = subprocess.run(['dmesg', '|', 'grep', 'DROP'], 
                                      shell=True, capture_output=True, text=True)
                self._analyze_iptables_output(result.stdout)
                time.sleep(15)
            except Exception as e:
                print(f"[RealAttackDetector] Iptables monitoring error: {e}")
                time.sleep(30)
    
    def _analyze_auth_line(self, line):
        """Analyze authentication log line for attacks"""
        # SSH brute force patterns
        ssh_patterns = [
            r'Failed password for .* from (\d+\.\d+\.\d+\.\d+)',
            r'Invalid user .* from (\d+\.\d+\.\d+\.\d+)',
            r'Connection closed by (\d+\.\d+\.\d+\.\d+)',
            r'Bad protocol version identification .* from (\d+\.\d+\.\d+\.\d+)'
        ]
        
        for pattern in ssh_patterns:
            match = re.search(pattern, line)
            if match:
                attacker_ip = match.group(1)
                self._log_real_attack(attacker_ip, 'ssh_brute_force', 'HIGH', '/ssh')
                print(f"🚨 REAL SSH ATTACK from {attacker_ip}")
                break
    
    def _analyze_web_line(self, line):
        """Analyze web access log for attacks"""
        # Extract IP from nginx log format
        ip_match = re.match(r'^(\d+\.\d+\.\d+\.\d+)', line)
        if not ip_match:
            return
            
        attacker_ip = ip_match.group(1)
        
        # Detect suspicious web requests
        suspicious_patterns = [
            (r'/admin', 'directory_scan'),
            (r'/phpmyadmin', 'directory_scan'),
            (r'/wp-admin', 'directory_scan'),
            (r'\.env', 'config_exposure'),
            (r'/backup', 'directory_scan'),
            (r'/config', 'config_exposure'),
            (r'union.*select', 'sql_injection'),
            (r'<script', 'xss_attack'),
            (r'/shell', 'web_shell_access'),
            (r'\.php\?', 'php_injection'),
            (r'/api/.*\?.*=.*\.\./.*', 'directory_traversal')
        ]
        
        for pattern, attack_type in suspicious_patterns:
            if re.search(pattern, line, re.IGNORECASE):
                severity = 'CRITICAL' if attack_type in ['sql_injection', 'web_shell_access'] else 'HIGH'
                self._log_real_attack(attacker_ip, attack_type, severity, pattern)
                print(f"🚨 REAL WEB ATTACK: {attack_type} from {attacker_ip}")
                break
    
    def _analyze_netstat_output(self, output):
        """Analyze netstat output for port scan indicators"""
        # Look for many connections from same IP
        ip_connections = {}
        for line in output.split('\n'):
            match = re.search(r'(\d+\.\d+\.\d+\.\d+):(\d+)', line)
            if match:
                ip, port = match.groups()
                if ip not in ip_connections:
                    ip_connections[ip] = []
                ip_connections[ip].append(port)
        
        # Detect port scans (same IP connecting to multiple ports)
        for ip, ports in ip_connections.items():
            if len(set(ports)) > 5:  # More than 5 different ports
                self._log_real_attack(ip, 'port_scan', 'HIGH', f'Multiple ports: {len(set(ports))}')
                print(f"🚨 REAL PORT SCAN from {ip} - {len(set(ports))} ports")
    
    def _analyze_iptables_output(self, output):
        """Analyze iptables drops for attack patterns"""
        for line in output.split('\n'):
            if 'DROP' in line:
                ip_match = re.search(r'SRC=(\d+\.\d+\.\d+\.\d+)', line)
                port_match = re.search(r'DPT=(\d+)', line)
                
                if ip_match:
                    attacker_ip = ip_match.group(1)
                    port = port_match.group(1) if port_match else 'unknown'
                    self._log_real_attack(attacker_ip, 'blocked_scan', 'MEDIUM', f'Port {port}')
    
    def _log_real_attack(self, ip, attack_type, severity, target):
        """Log real attack to database"""
        try:
            # Get geolocation
            geo = self.geoip.lookup(ip)
            
            # Log to database with real_attack=True
            self.db.log_attack(ip, attack_type, severity, target, real_attack=True)
            
            print(f"[REAL ATTACK] {attack_type} from {ip} ({geo.get('country', 'Unknown')}) -> {target}")
            
            # Auto-block after multiple attacks
            recent_attacks = self.db.get_real_attacks(limit=100)
            ip_attack_count = len([a for a in recent_attacks if a['ip'] == ip])
            
            if ip_attack_count >= 3:
                self._block_real_attacker(ip, attack_type)
                
        except Exception as e:
            print(f"[RealAttackDetector] Logging error: {e}")
    
    def _block_real_attacker(self, ip, reason):
        """Block real attacker using iptables"""
        try:
            # Block IP using iptables
            subprocess.run(['iptables', '-A', 'INPUT', '-s', ip, '-j', 'DROP'], 
                         check=True)
            
            # Log blocked IP
            self.db.log_blocked_ip(ip, f'Real attack: {reason}')
            
            print(f"🚫 BLOCKED REAL ATTACKER: {ip} (Reason: {reason})")
            
        except Exception as e:
            print(f"[RealAttackDetector] Blocking error: {e}")
    
    def stop_monitoring(self):
        """Stop real attack monitoring"""
        self.running = False
        print("[RealAttackDetector] Stopped monitoring")
    
    def get_detection_stats(self):
        """Get real attack detection statistics"""
        try:
            real_attacks = self.db.get_real_attacks(limit=100)
            blocked_ips = self.db.get_blocked_ips()
            
            return {
                'active_threats': len([a for a in real_attacks if a.get('severity') in ['HIGH', 'CRITICAL']]),
                'blocked_ips': len(blocked_ips),
                'mutations': 0,  # Real mutations would be tracked separately
                'total_attacks': len(real_attacks)
            }
        except Exception as e:
            print(f"[RealAttackDetector] Stats error: {e}")
            return {'active_threats': 0, 'blocked_ips': 0, 'mutations': 0, 'total_attacks': 0}
    
    def get_recent_attacks(self, limit=100):
        """Get recent real attacks"""
        try:
            return self.db.get_real_attacks(limit=limit)
        except Exception as e:
            print(f"[RealAttackDetector] Recent attacks error: {e}")
            return []
    
    def get_blocked_ips(self):
        """Get blocked IPs from real attacks"""
        try:
            return self.db.get_blocked_ips()
        except Exception as e:
            print(f"[RealAttackDetector] Blocked IPs error: {e}")
            return []
    
    def get_threat_locations(self):
        """Get threat locations for globe visualization"""
        try:
            attacks = self.db.get_real_attacks(limit=200)
            globe_data = []
            for attack in attacks:
                geo = self.geoip.lookup(attack['ip'])
                globe_data.append({
                    'lat': geo.get('lat', 0),
                    'lng': geo.get('lng', 0),
                    'ip': attack['ip'],
                    'country': geo.get('country', 'Unknown'),
                    'city': geo.get('city', 'Unknown'),
                    'attack_type': attack['type'],
                    'severity': attack['severity'],
                    'risk_score': 80 if attack['severity'] == 'CRITICAL' else 60,
                    'timestamp': attack['time']
                })
            return globe_data
        except Exception as e:
            print(f"[RealAttackDetector] Threat locations error: {e}")
            return []