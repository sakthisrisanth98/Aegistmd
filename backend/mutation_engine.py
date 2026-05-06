import random
from datetime import datetime
from docker_controller import DockerController

class MutationEngine:
    def __init__(self):
        self.docker = DockerController()
        self.used_ports = set([80, 443, 5000])
        
    def mutate_service(self, service_name):
        old_port = self.get_service_port(service_name)
        new_port = self.generate_new_port()
        
        self.docker.stop_container(service_name)
        
        new_container = self.docker.start_container(
            service_name,
            new_port,
            mutated=True
        )
        
        mutation_record = {
            'service': service_name,
            'old_port': old_port,
            'new_port': new_port,
            'timestamp': datetime.now().isoformat(),
            'container_id': new_container
        }
        
        return mutation_record
    
    def generate_new_port(self):
        while True:
            port = random.randint(8000, 9000)
            if port not in self.used_ports:
                self.used_ports.add(port)
                return port
    
    def get_service_port(self, service_name):
        containers = self.docker.list_containers()
        for container in containers:
            if container['name'] == service_name:
                return container.get('port', 80)
        return 80
    
    def rotate_infrastructure(self):
        services = ['web_service', 'api_service']
        mutations = []
        
        for service in services:
            mutation = self.mutate_service(service)
            mutations.append(mutation)
            
        return mutations
