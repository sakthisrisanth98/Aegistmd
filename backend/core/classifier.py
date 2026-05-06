"""
AegisMTD Threat Classifier
Classifies raw events into structured threat intelligence
"""

from typing import Dict, Any, List
from datetime import datetime

class ThreatClassifier:
    """Classifies security events into structured threats"""
    
    def __init__(self):
        self.attack_signatures = {
            'sql_injection': ['union', 'select', 'drop', 'insert', 'delete', 'or 1=1'],
            'xss_attack': ['<script>', 'javascript:', 'onerror=', 'onload='],
            'brute_force': ['login', 'admin', 'password', 'auth'],
            'directory_scan': ['/.env', '/config', '/admin', '/backup'],
            'port_scan': ['nmap', 'scan', 'probe']
        }
        
        self.severity_matrix = {
            'brute_force': {'base_score': 60, 'escalation_factor': 1.2},
            'sql_injection': {'base_score': 80, 'escalation_factor': 1.5},
            'xss_attack': {'base_score': 70, 'escalation_factor': 1.3},
            'directory_scan': {'base_score': 40, 'escalation_factor': 1.1},
            'port_scan': {'base_score': 50, 'escalation_factor': 1.2},
            'honeypot_interaction': {'base_score': 85, 'escalation_factor': 1.6}
        }
        
        print("Threat Classifier initialized")
    
    def classify(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Classify an event and return classification data"""
        try:
            attack_type = event.get('attack_type', 'unknown')
            
            # Basic classification
            classification = {
                'attack_type': attack_type,
                'severity': self._determine_severity(event),
                'confidence': self._calculate_confidence(event),
                'mitre_tactics': self._map_mitre_tactics(attack_type),
                'classification_timestamp': datetime.now().isoformat()
            }
            
            return classification
            
        except Exception as e:
            print(f" Classification error: {e}")
            return {
                'attack_type': 'unknown',
                'severity': 'LOW',
                'confidence': 0.5,
                'mitre_tactics': [],
                'classification_timestamp': datetime.now().isoformat()
            }
    
    def _determine_severity(self, event: Dict[str, Any]) -> str:
        """Determine event severity"""
        attack_type = event.get('attack_type', 'unknown')
        
        # Use existing severity if provided
        if 'severity' in event:
            return event['severity']
        
        # Map attack types to severity
        severity_map = {
            'sql_injection': 'HIGH',
            'xss_attack': 'HIGH',
            'brute_force': 'HIGH',
            'honeypot_interaction': 'HIGH',
            'directory_scan': 'MEDIUM',
            'port_scan': 'MEDIUM',
            'bot_scraping': 'LOW'
        }
        
        return severity_map.get(attack_type, 'MEDIUM')
    
    def _calculate_confidence(self, event: Dict[str, Any]) -> float:
        """Calculate classification confidence"""
        attack_type = event.get('attack_type', 'unknown')
        
        # High confidence for known attack types
        if attack_type in self.severity_matrix:
            return 0.9
        
        # Medium confidence for unknown types
        return 0.6
    
    def _map_mitre_tactics(self, attack_type: str) -> List[str]:
        """Map attack type to MITRE ATT&CK tactics"""
        mitre_map = {
            'brute_force': ['Credential Access'],
            'sql_injection': ['Initial Access', 'Execution'],
            'xss_attack': ['Initial Access', 'Execution'],
            'directory_scan': ['Discovery'],
            'port_scan': ['Discovery'],
            'honeypot_interaction': ['Discovery', 'Collection']
        }
        
        return mitre_map.get(attack_type, ['Unknown'])
    
    def get_classification_stats(self) -> Dict[str, Any]:
        """Get classifier statistics"""
        return {
            'signatures_loaded': len(self.attack_signatures),
            'severity_rules': len(self.severity_matrix),
            'supported_attacks': list(self.attack_signatures.keys())
        }