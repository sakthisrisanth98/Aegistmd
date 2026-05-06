"""
AegisMTD Detection Engine
Analyzes events for attack patterns and anomalies
"""

from typing import Dict, Any, List
from datetime import datetime
import re

class DetectionEngine:
    """Detects attack patterns in security events"""
    
    def __init__(self):
        self.attack_patterns = {
            'sql_injection': [
                r"union\s+select",
                r"or\s+1\s*=\s*1",
                r"drop\s+table",
                r"insert\s+into",
                r"delete\s+from"
            ],
            'xss_attack': [
                r"<script[^>]*>",
                r"javascript:",
                r"onerror\s*=",
                r"onload\s*=",
                r"alert\s*\("
            ],
            'brute_force': [
                r"admin",
                r"login",
                r"password",
                r"root"
            ],
            'directory_scan': [
                r"/\.env",
                r"/config",
                r"/admin",
                r"/backup",
                r"/\.git"
            ]
        }
        
        print(" Detection Engine initialized")
    
    def analyze(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze an event for attack patterns"""
        try:
            detection_result = {
                'detected_attacks': [],
                'confidence': 0.0,
                'evidence': [],
                'detection_timestamp': datetime.now().isoformat()
            }
            
            # Get event data to analyze
            payload = event.get('payload', '')
            destination = event.get('destination', '')
            user_agent = event.get('user_agent', '')
            
            # Combine all text for analysis
            text_to_analyze = f"{payload} {destination} {user_agent}".lower()
            
            # Check for attack patterns
            for attack_type, patterns in self.attack_patterns.items():
                for pattern in patterns:
                    if re.search(pattern, text_to_analyze, re.IGNORECASE):
                        detection_result['detected_attacks'].append(attack_type)
                        detection_result['evidence'].append(f"Pattern matched: {pattern}")
                        detection_result['confidence'] = max(detection_result['confidence'], 0.8)
            
            # Remove duplicates
            detection_result['detected_attacks'] = list(set(detection_result['detected_attacks']))
            
            return detection_result
            
        except Exception as e:
            print(f" Detection analysis error: {e}")
            return {
                'detected_attacks': [],
                'confidence': 0.0,
                'evidence': [f"Detection error: {str(e)}"],
                'detection_timestamp': datetime.now().isoformat()
            }
    
    def is_suspicious_ip(self, ip: str) -> bool:
        """Check if IP is suspicious based on patterns"""
        try:
            # Basic suspicious IP patterns
            suspicious_ranges = [
                '10.0.0.',
                '192.168.',
                '172.16.'
            ]
            
            return any(ip.startswith(range_prefix) for range_prefix in suspicious_ranges)
            
        except Exception:
            return False
    
    def get_detection_stats(self) -> Dict[str, Any]:
        """Get detection engine statistics"""
        return {
            'attack_patterns': len(self.attack_patterns),
            'total_signatures': sum(len(patterns) for patterns in self.attack_patterns.values()),
            'supported_attacks': list(self.attack_patterns.keys())
        }