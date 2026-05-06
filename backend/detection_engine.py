import re
import os
from datetime import datetime, timedelta
from collections import defaultdict

class DetectionEngine:
    def __init__(self):
        self.log_path = '../logs/access.log'
        self.scan_threshold = 10
        self.brute_threshold = 5
        self.ip_activity = defaultdict(list)
        
    def scan_logs(self):
        threats = []
        if not os.path.exists(self.log_path):
            return threats
            
        try:
            with open(self.log_path, 'r') as f:
                lines = f.readlines()[-100:]
                
            for line in lines:
                threat = self.analyze_line(line)
                if threat:
                    threats.append(threat)
                    
        except Exception as e:
            print(f"Error scanning logs: {e}")
            
        return threats
    
    def analyze_line(self, line):
        ip_match = re.search(r'(\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})', line)
        if not ip_match:
            return None
            
        ip = ip_match.group(1)
        
        if 'nmap' in line.lower() or 'scan' in line.lower():
            return {
                'type': 'port_scan',
                'ip': ip,
                'target': 'web_service',
                'severity': 'HIGH'
            }
            
        if '401' in line or '403' in line:
            self.ip_activity[ip].append(datetime.now())
            recent = [t for t in self.ip_activity[ip] 
                     if datetime.now() - t < timedelta(minutes=5)]
            
            if len(recent) > self.brute_threshold:
                return {
                    'type': 'brute_force',
                    'ip': ip,
                    'target': 'web_service',
                    'severity': 'HIGH'
                }
                
        return None
    
    def detect_port_scan(self, ip):
        recent_activity = self.ip_activity[ip]
        if len(recent_activity) > self.scan_threshold:
            return True
        return False
