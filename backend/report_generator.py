from datetime import datetime
import os

class ReportGenerator:
    def __init__(self, database, threat_engine):
        self.db = database
        self.threat_engine = threat_engine
        self.reports_dir = '../reports'
        
        if not os.path.exists(self.reports_dir):
            os.makedirs(self.reports_dir)
    
    def generate_incident_report(self):
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'incident_report_{timestamp}.txt'
        filepath = os.path.join(self.reports_dir, filename)
        
        threat_level, risk_score = self.threat_engine.get_threat_level()
        stats = self.db.get_attack_stats()
        attacks = self.db.get_attacks(limit=50)
        mutations = self.db.get_mutations(limit=20)
        blocked_ips = self.db.get_blocked_ips()
        
        report_content = self._build_report(
            threat_level, risk_score, stats, attacks, mutations, blocked_ips
        )
        
        with open(filepath, 'w') as f:
            f.write(report_content)
        
        return filename
    
    def _build_report(self, threat_level, risk_score, stats, attacks, mutations, blocked_ips):
        report = []
        report.append("=" * 80)
        report.append("AEGISMTD SECURITY INCIDENT REPORT")
        report.append("=" * 80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append(f"Threat Level: {threat_level}")
        report.append(f"Risk Score: {risk_score}%")
        report.append("")
        
        report.append("-" * 80)
        report.append("EXECUTIVE SUMMARY")
        report.append("-" * 80)
        report.append(f"Total Attacks Detected: {stats['total_attacks']}")
        report.append(f"Total IPs Blocked: {stats['total_blocked']}")
        report.append(f"Service Mutations: {stats['total_mutations']}")
        report.append(f"Honeypot Interactions: {stats['total_honeypot']}")
        report.append("")
        
        report.append("-" * 80)
        report.append("TOP ATTACKERS")
        report.append("-" * 80)
        for i, attacker in enumerate(stats['top_attackers'][:10], 1):
            report.append(f"{i}. {attacker['ip']} - {attacker['count']} attacks")
        report.append("")
        
        report.append("-" * 80)
        report.append("RECENT ATTACK HISTORY (Last 50)")
        report.append("-" * 80)
        for attack in attacks:
            report.append(f"[{attack['time']}] {attack['type']} from {attack['ip']} -> {attack['target']}")
        report.append("")
        
        report.append("-" * 80)
        report.append("SERVICE MUTATIONS")
        report.append("-" * 80)
        for mutation in mutations:
            report.append(f"[{mutation['time']}] {mutation['service']}: Port {mutation['old_port']} -> {mutation['new_port']} (Reason: {mutation['reason']})")
        report.append("")
        
        report.append("-" * 80)
        report.append("BLOCKED IP ADDRESSES")
        report.append("-" * 80)
        for blocked in blocked_ips:
            report.append(f"{blocked['ip']} - {blocked['reason']} (Blocked: {blocked['time']})")
        report.append("")
        
        report.append("-" * 80)
        report.append("RECOMMENDATIONS")
        report.append("-" * 80)
        if threat_level == 'CRITICAL':
            report.append("⚠️  CRITICAL: Immediate action required")
            report.append("   - Review all blocked IPs for patterns")
            report.append("   - Consider additional firewall rules")
            report.append("   - Escalate to security team")
        elif threat_level == 'HIGH':
            report.append("⚠️  HIGH: Enhanced monitoring recommended")
            report.append("   - Monitor mutation effectiveness")
            report.append("   - Review honeypot logs")
        elif threat_level == 'MEDIUM':
            report.append("✓ MEDIUM: System responding appropriately")
            report.append("   - Continue monitoring")
        else:
            report.append("✓ LOW: No immediate action required")
        
        report.append("")
        report.append("=" * 80)
        report.append("END OF REPORT")
        report.append("=" * 80)
        
        return "\n".join(report)
