from datetime import datetime, timedelta

class ThreatEngine:
    def __init__(self, database):
        self.db = database
        self.risk_weights = {
            'port_scan': 3,
            'brute_force': 2,
            'honeypot_hit': 4,
            'failed_login': 2,
            'suspicious_activity': 1
        }
    
    def calculate_risk_score(self):
        stats = self.db.get_attack_stats()
        
        total_attacks = stats['total_attacks']
        total_honeypot = stats['total_honeypot']
        
        port_scans = self._count_attack_type('directory_scan')
        brute_force = self._count_attack_type('brute_force')
        
        risk = (
            (brute_force * self.risk_weights['brute_force']) +
            (port_scans * self.risk_weights['port_scan']) +
            (total_honeypot * self.risk_weights['honeypot_hit'])
        )
        
        return min(risk, 100)
    
    def calculate_threat_score(self):
        return self.calculate_risk_score()
    
    def get_threat_level(self):
        risk = self.calculate_risk_score()
        
        if risk < 20:
            return 'LOW', risk
        elif risk < 50:
            return 'MEDIUM', risk
        elif risk < 80:
            return 'HIGH', risk
        else:
            return 'CRITICAL', risk
    
    def _count_attack_type(self, attack_type):
        attacks = self.db.get_attacks(limit=1000)
        return sum(1 for a in attacks if a['type'] == attack_type)
    
    def get_attack_distribution(self):
        attacks = self.db.get_attacks(limit=1000)
        distribution = {}
        
        for attack in attacks:
            attack_type = attack['type']
            distribution[attack_type] = distribution.get(attack_type, 0) + 1
        
        return distribution
    
    def get_threat_timeline(self, hours=24):
        attacks = self.db.get_attacks(limit=1000)
        timeline = {}
        
        cutoff = datetime.now() - timedelta(hours=hours)
        
        for attack in attacks:
            try:
                attack_time = datetime.fromisoformat(attack['time'])
                if attack_time > cutoff:
                    hour = attack_time.strftime('%H:00')
                    timeline[hour] = timeline.get(hour, 0) + 1
            except:
                pass
        
        return timeline
    
    def get_top_threats(self, limit=5):
        stats = self.db.get_attack_stats()
        return stats['top_attackers'][:limit]
    
    def assess_ip_threat(self, ip):
        attacks = self.db.get_attacks(limit=1000)
        ip_attacks = [a for a in attacks if a['ip'] == ip]
        
        if not ip_attacks:
            return {'threat_level': 'UNKNOWN', 'attack_count': 0}
        
        attack_count = len(ip_attacks)
        attack_types = set(a['type'] for a in ip_attacks)
        
        risk = sum(self.risk_weights.get(t, 1) for t in attack_types) * attack_count
        
        if risk < 10:
            level = 'LOW'
        elif risk < 30:
            level = 'MEDIUM'
        elif risk < 60:
            level = 'HIGH'
        else:
            level = 'CRITICAL'
        
        return {
            'threat_level': level,
            'attack_count': attack_count,
            'attack_types': list(attack_types),
            'risk_score': min(risk, 100)
        }
