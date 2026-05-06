"""
AegisMTD Response Orchestrator
Coordinates automated responses to security events
"""

from typing import Dict, Any, Optional
from datetime import datetime

class ResponseOrchestrator:
    """Orchestrates automated responses to security threats"""
    
    def __init__(self, firewall_manager=None, deception_controller=None, incident_manager=None):
        self.firewall_manager = firewall_manager
        self.deception_controller = deception_controller
        self.incident_manager = incident_manager
        
        self.response_thresholds = {
            'rate_limit': 40,
            'temporary_block': 60,
            'permanent_block': 80,
            'incident_creation': 75
        }
        
        print(" Response Orchestrator initialized")
    
    def decide_response(self, event: Dict[str, Any]) -> Dict[str, Any]:
        """Decide and execute appropriate response to an event"""
        try:
            risk_score = event.get('risk_score', 0)
            source_ip = event.get('source_ip')
            attack_type = event.get('attack_type')
            
            responses = []
            
            # Determine responses based on risk score
            if risk_score >= self.response_thresholds['permanent_block']:
                responses.append('permanent_block')
                if self.firewall_manager:
                    self.firewall_manager.block_ip(source_ip, 'permanent', f'High risk attack: {attack_type}')
            
            elif risk_score >= self.response_thresholds['temporary_block']:
                responses.append('temporary_block')
                if self.firewall_manager:
                    self.firewall_manager.block_ip(source_ip, 'temporary', f'Medium risk attack: {attack_type}')
            
            elif risk_score >= self.response_thresholds['rate_limit']:
                responses.append('rate_limit')
                if self.firewall_manager:
                    self.firewall_manager.rate_limit_ip(source_ip)
            
            # Create incident for high-risk events
            if risk_score >= self.response_thresholds['incident_creation']:
                responses.append('incident_created')
                if self.incident_manager:
                    self.incident_manager.create_incident(event)
            
            # Honeypot diversion for medium-risk events
            if 50 <= risk_score < 80 and self.deception_controller:
                responses.append('honeypot_diversion')
                self.deception_controller.divert_to_honeypot(source_ip)
            
            return {
                'responses': responses,
                'risk_score': risk_score,
                'timestamp': datetime.now().isoformat()
            }
            
        except Exception as e:
            print(f" Response decision error: {e}")
            return {
                'responses': ['error'],
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }
    
    def execute_response(self, response_type: str, event: Dict[str, Any]) -> bool:
        """Execute a specific response action"""
        try:
            source_ip = event.get('source_ip')
            
            if response_type == 'block_ip' and self.firewall_manager:
                return self.firewall_manager.block_ip(source_ip, 'temporary', 'Automated response')
            
            elif response_type == 'create_incident' and self.incident_manager:
                return self.incident_manager.create_incident(event)
            
            elif response_type == 'honeypot_divert' and self.deception_controller:
                return self.deception_controller.divert_to_honeypot(source_ip)
            
            return False
            
        except Exception as e:
            print(f" Response execution error: {e}")
            return False
    
    def get_response_stats(self) -> Dict[str, Any]:
        """Get response orchestrator statistics"""
        return {
            'thresholds': self.response_thresholds,
            'components_available': {
                'firewall_manager': self.firewall_manager is not None,
                'deception_controller': self.deception_controller is not None,
                'incident_manager': self.incident_manager is not None
            }
        }