"""
AegisMTD - Docker Controller
Container management and monitoring
"""

import random
from datetime import datetime

class DockerController:
    """Manages Docker containers for the platform"""
    
    def __init__(self):
        # Simulated containers for demo
        self.containers = [
            {
                'id': 'web_service_001',
                'name': 'web_service',
                'status': 'running',
                'port': 80,
                'created': datetime.now().isoformat(),
                'image': 'nginx:latest'
            },
            {
                'id': 'api_service_001', 
                'name': 'api_service',
                'status': 'running',
                'port': 3000,
                'created': datetime.now().isoformat(),
                'image': 'node:alpine'
            },
            {
                'id': 'database_001',
                'name': 'database',
                'status': 'running', 
                'port': 5432,
                'created': datetime.now().isoformat(),
                'image': 'postgres:13'
            }
        ]
    
    def list_containers(self):
        """List all containers"""
        return self.containers
    
    def get_container(self, name):
        """Get container by name"""
        for container in self.containers:
            if container['name'] == name:
                return container
        return None
    
    def start_container(self, name, port, mutated=False):
        """Start a new container"""
        container_id = f"{name}_{random.randint(100, 999)}"
        
        new_container = {
            'id': container_id,
            'name': name,
            'status': 'running',
            'port': port,
            'created': datetime.now().isoformat(),
            'image': f"{name}:latest",
            'mutated': mutated
        }
        
        # Remove old container with same name
        self.containers = [c for c in self.containers if c['name'] != name]
        
        # Add new container
        self.containers.append(new_container)
        
        print(f"[DockerController] Started container {name} on port {port}")
        return container_id
    
    def stop_container(self, name):
        """Stop container by name"""
        container = self.get_container(name)
        if container:
            container['status'] = 'stopped'
            print(f"[DockerController] Stopped container {name}")
            return True
        return False
    
    def remove_container(self, name):
        """Remove container by name"""
        self.containers = [c for c in self.containers if c['name'] != name]
        print(f"[DockerController] Removed container {name}")
    
    def get_container_stats(self):
        """Get container statistics"""
        running = len([c for c in self.containers if c['status'] == 'running'])
        stopped = len([c for c in self.containers if c['status'] == 'stopped'])
        
        return {
            'total': len(self.containers),
            'running': running,
            'stopped': stopped
        }
    
    def deploy_honeypot(self, original_port):
        """Deploy honeypot at original service location"""
        honeypot_id = f"honeypot_{random.randint(100, 999)}"
        
        honeypot = {
            'id': honeypot_id,
            'name': 'honeypot',
            'status': 'running',
            'port': original_port,
            'created': datetime.now().isoformat(),
            'image': 'aegismtd/honeypot:latest',
            'type': 'decoy'
        }
        
        self.containers.append(honeypot)
        print(f"[DockerController] Deployed honeypot on port {original_port}")
        return honeypot_id