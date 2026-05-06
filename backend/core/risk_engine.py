"""
AegisMTD Risk Engine
Calculates comprehensive risk scores for security events
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta

class RiskEngine:
    """Calculates risk scores for security events"""
    
    def __init__(self):
        self.attack_scores = {
            'brute_force': 60,
            'sql_injection': 85,
            'xss_attack': 70,
            'directory_scan': 40,
            'port_scan': 50,
            'honeypot_interaction': 90,
            'credential_stuffing': 70,
            'bot_scraping': 35
        }
        
        self.severity_multipliers = {
            'LOW': 1.0,
            'MEDIUM': 1.3,
            'HIGH': 1.6,
            'CRITICAL': 2.0
        }
        
        print(" Risk Engine initialized")
    
    def calculate_risk(self, event: Dict[str, Any]) -> int:
        """Calculate comprehensive risk score for an event"""
        try:
            attack_type = event.get('attack_type', 'unknown')
            severity = event.get('severity', 'MEDIUM')
            
            # Base score from attack type
            base_score = self.attack_scores.get(attack_type, 30)
            
            # Apply severity multiplier
            severity_mult = self.severity_multipliers.get(severity, 1.3)
            
            # Calculate final score
            risk_score = int(base_score * severity_mult)
            
            # Cap at 100
            return min(risk_score, 100)
            
        except Exception as e:
            print(f" Risk calculation error: {e}")
            return 50  # Default medium risk
    
    def calculate_ip_risk(self, ip: str, recent_events: List[Dict]) -> int:
        """Calculate risk score for an IP based on recent activity"""
        try:
            if not recent_events:
                return 0
            
            total_risk = 0
            for event in recent_events:
                if event.get('source_ip') == ip:
                    total_risk += self.calculate_risk(event)
            
            # Average risk with frequency bonus
            event_count = len([e for e in recent_events if e.get('source_ip') == ip])
            avg_risk = total_risk / max(event_count, 1)
            
            # Frequency multiplier
            if event_count > 10:
                avg_risk *= 1.5
            elif event_count > 5:
                avg_risk *= 1.2
            
            return min(int(avg_risk), 100)
            
        except Exception as e:
            print(f" IP risk calculation error: {e}")
            return 0
    
    def get_risk_level(self, score: int) -> str:
        """Convert numeric risk score to risk level"""
        if score >= 80:
            return 'CRITICAL'
        elif score >= 60:
            return 'HIGH'
        elif score >= 40:
            return 'MEDIUM'
        else:
            return 'LOW'
    
    def get_risk_stats(self) -> Dict[str, Any]:
        """Get risk engine statistics"""
        return {
            'attack_types_scored': len(self.attack_scores),
            'severity_levels': len(self.severity_multipliers),
            'max_risk_score': 100
        }