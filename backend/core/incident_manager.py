"""
AegisMTD Incident Manager
Manages security incidents and escalation
"""

from typing import Dict, Any, List, Optional
from datetime import datetime
import uuid

class IncidentManager:
    """Manages security incidents and their lifecycle"""
    
    def __init__(self, database):
        self.db = database
        self.active_incidents = {}
        
        print(" Incident Manager initialized")
    
    def create_incident(self, event: Dict[str, Any]) -> str:
        """Create a new security incident"""
        try:
            incident_id = str(uuid.uuid4())[:8]
            
            incident = {
                'id': incident_id,
                'title': f"{event.get('attack_type', 'Unknown')} from {event.get('source_ip', 'Unknown')}",
                'description': event.get('evidence', 'Security incident detected'),
                'severity': event.get('severity', 'MEDIUM'),
                'status': 'OPEN',
                'source_ip': event.get('source_ip'),
                'attack_type': event.get('attack_type'),
                'risk_score': event.get('risk_score', 0),
                'created_at': datetime.now().isoformat(),
                'updated_at': datetime.now().isoformat()
            }
            
            # Store in database
            if self.db:
                self.db.create_incident(
                    title=incident['title'],
                    description=incident['description'],
                    severity=incident['severity'],
                    source_ip=incident['source_ip'],
                    attack_type=incident['attack_type']
                )
            
            self.active_incidents[incident_id] = incident
            
            print(f" Created incident {incident_id}: {incident['title']}")
            return incident_id
            
        except Exception as e:
            print(f" Incident creation error: {e}")
            return ""
    
    def update_incident(self, incident_id: str, updates: Dict[str, Any]) -> bool:
        """Update an existing incident"""
        try:
            if incident_id in self.active_incidents:
                self.active_incidents[incident_id].update(updates)
                self.active_incidents[incident_id]['updated_at'] = datetime.now().isoformat()
                
                print(f" Updated incident {incident_id}")
                return True
            
            return False
            
        except Exception as e:
            print(f" Incident update error: {e}")
            return False
    
    def close_incident(self, incident_id: str, resolution: str = "Resolved") -> bool:
        """Close an incident"""
        try:
            if incident_id in self.active_incidents:
                self.active_incidents[incident_id]['status'] = 'CLOSED'
                self.active_incidents[incident_id]['resolution'] = resolution
                self.active_incidents[incident_id]['closed_at'] = datetime.now().isoformat()
                
                print(f" Closed incident {incident_id}")
                return True
            
            return False
            
        except Exception as e:
            print(f" Incident closure error: {e}")
            return False
    
    def get_incident(self, incident_id: str) -> Optional[Dict[str, Any]]:
        """Get incident details"""
        return self.active_incidents.get(incident_id)
    
    def get_active_incidents(self) -> List[Dict[str, Any]]:
        """Get all active incidents"""
        return [
            incident for incident in self.active_incidents.values()
            if incident['status'] == 'OPEN'
        ]
    
    def get_incident_stats(self) -> Dict[str, Any]:
        """Get incident statistics"""
        total_incidents = len(self.active_incidents)
        open_incidents = len(self.get_active_incidents())
        closed_incidents = total_incidents - open_incidents
        
        return {
            'total_incidents': total_incidents,
            'open_incidents': open_incidents,
            'closed_incidents': closed_incidents,
            'high_severity': len([i for i in self.active_incidents.values() if i['severity'] == 'HIGH'])
        }