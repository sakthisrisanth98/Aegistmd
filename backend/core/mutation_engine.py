"""
AegisMTD Mutation Engine
Implements moving target defense through service mutation
"""

from typing import Dict, Any, List
from datetime import datetime
import random

class MutationEngine:
    """Implements moving target defense strategies"""
    
    def __init__(self):
        self.active_mutations = {}
        self.mutation_history = []
        
        self.service_ports = {
            'web': [80, 8080, 8000, 8888],
            'ssh': [22, 2222, 2200, 2022],
            'ftp': [21, 2121, 2100],
            'mysql': [3306, 3307, 3308]
        }
        
        print(" Mutation Engine initialized")
    
    def mutate_service_port(self, service: str) -> int:
        """Mutate a service to use a different port"""
        try:
            if service not in self.service_ports:
                return 0
            
            available_ports = self.service_ports[service]
            new_port = random.choice(available_ports)
            
            mutation_id = f"{service}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            self.active_mutations[mutation_id] = {
                'id': mutation_id,
                'service': service,
                'new_port': new_port,
                'mutated_at': datetime.now().isoformat(),
                'status': 'active'
            }
            
            self.mutation_history.append(self.active_mutations[mutation_id])
            
            print(f" Mutated {service} service to port {new_port}")
            return new_port
            
        except Exception as e:
            print(f" Service mutation error: {e}")
            return 0
    
    def mutate_endpoint_path(self, original_path: str) -> str:
        """Mutate an endpoint path"""
        try:
            path_variations = [
                f"{original_path}_v2",
                f"{original_path}_new",
                f"{original_path}_secure",
                f"/api/v2{original_path}",
                f"/secure{original_path}"
            ]
            
            new_path = random.choice(path_variations)
            
            print(f" Mutated endpoint: {original_path} -> {new_path}")
            return new_path
            
        except Exception as e:
            print(f" Endpoint mutation error: {e}")
            return original_path
    
    def create_decoy_service(self, service_type: str) -> Dict[str, Any]:
        """Create a decoy service"""
        try:
            decoy_port = random.randint(8000, 9000)
            
            decoy = {
                'type': service_type,
                'port': decoy_port,
                'created_at': datetime.now().isoformat(),
                'status': 'active',
                'interactions': 0
            }
            
            print(f" Created decoy {service_type} service on port {decoy_port}")
            return decoy
            
        except Exception as e:
            print(f" Decoy creation error: {e}")
            return {}
    
    def schedule_mutation(self, service: str, delay_minutes: int = 30) -> bool:
        """Schedule a future mutation"""
        try:
            # In a real implementation, this would schedule the mutation
            print(f" Scheduled {service} mutation in {delay_minutes} minutes")
            return True
            
        except Exception as e:
            print(f" Mutation scheduling error: {e}")
            return False
    
    def get_active_mutations(self) -> List[Dict[str, Any]]:
        """Get list of active mutations"""
        return list(self.active_mutations.values())
    
    def get_mutation_stats(self) -> Dict[str, Any]:
        """Get mutation engine statistics"""
        return {
            'active_mutations': len(self.active_mutations),
            'total_mutations': len(self.mutation_history),
            'services_available': len(self.service_ports),
            'last_mutation': self.mutation_history[-1]['mutated_at'] if self.mutation_history else None
        }