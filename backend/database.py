import sqlite3
from datetime import datetime
import os

class Database:
    def __init__(self, db_path='aegis.db'):
        self.db_path = db_path
        self.init_database()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path, timeout=30.0)
    
    def init_database(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attacks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip TEXT NOT NULL,
                attack_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                target TEXT,
                real_attack BOOLEAN DEFAULT 0,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')

        # Ensure legacy databases are upgraded with missing columns
        cursor.execute("PRAGMA table_info(attacks)")
        columns = [row[1] for row in cursor.fetchall()]
        if 'real_attack' not in columns:
            cursor.execute('ALTER TABLE attacks ADD COLUMN real_attack BOOLEAN DEFAULT 0')

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS mutations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                service TEXT NOT NULL,
                old_port INTEGER,
                new_port INTEGER,
                reason TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS blocked_ips (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip TEXT NOT NULL UNIQUE,
                reason TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS honeypot_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip TEXT NOT NULL,
                command TEXT,
                interaction_type TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def log_attack(self, ip, attack_type, severity, target='unknown', real_attack=False):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO attacks (ip, attack_type, severity, target, real_attack) VALUES (?, ?, ?, ?, ?)',
            (ip, attack_type, severity, target, real_attack)
        )
        conn.commit()
        conn.close()
    
    def log_mutation(self, service, old_port, new_port, reason):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO mutations (service, old_port, new_port, reason) VALUES (?, ?, ?, ?)',
            (service, old_port, new_port, reason)
        )
        conn.commit()
        conn.close()
    
    def log_blocked_ip(self, ip, reason):
        conn = self.get_connection()
        cursor = conn.cursor()
        try:
            cursor.execute(
                'INSERT INTO blocked_ips (ip, reason) VALUES (?, ?)',
                (ip, reason)
            )
            conn.commit()
        except sqlite3.IntegrityError:
            pass
        conn.close()
    
    def log_honeypot_interaction(self, ip, command, interaction_type='command'):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            'INSERT INTO honeypot_logs (ip, command, interaction_type) VALUES (?, ?, ?)',
            (ip, command, interaction_type)
        )
        conn.commit()
        conn.close()
    
    def get_attacks(self, limit=100):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM attacks ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'ip': r[1], 'type': r[2], 'severity': r[3], 'target': r[4], 'real_attack': bool(r[5]), 'time': r[6]} for r in rows]
    
    def get_demo_attacks(self, limit=100):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM attacks WHERE real_attack = 0 ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'ip': r[1], 'type': r[2], 'severity': r[3], 'target': r[4], 'real_attack': bool(r[5]), 'time': r[6]} for r in rows]
    
    def get_real_attacks(self, limit=100):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM attacks WHERE real_attack = 1 ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'ip': r[1], 'type': r[2], 'severity': r[3], 'target': r[4], 'real_attack': bool(r[5]), 'time': r[6]} for r in rows]
    
    def get_mutations(self, limit=50):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM mutations ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'service': r[1], 'old_port': r[2], 'new_port': r[3], 'reason': r[4], 'time': r[5]} for r in rows]
    
    def get_blocked_ips(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM blocked_ips ORDER BY timestamp DESC')
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'ip': r[1], 'reason': r[2], 'time': r[3]} for r in rows]
    
    def get_honeypot_logs(self, limit=100):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM honeypot_logs ORDER BY timestamp DESC LIMIT ?', (limit,))
        rows = cursor.fetchall()
        conn.close()
        return [{'id': r[0], 'ip': r[1], 'command': r[2], 'type': r[3], 'time': r[4]} for r in rows]
    
    def get_attack_stats(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('SELECT COUNT(*) FROM attacks')
        total_attacks = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM blocked_ips')
        total_blocked = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM mutations')
        total_mutations = cursor.fetchone()[0]
        
        cursor.execute('SELECT COUNT(*) FROM honeypot_logs')
        total_honeypot = cursor.fetchone()[0]
        
        cursor.execute('SELECT ip, COUNT(*) as count FROM attacks GROUP BY ip ORDER BY count DESC LIMIT 5')
        top_attackers = [{'ip': r[0], 'count': r[1]} for r in cursor.fetchall()]
        
        conn.close()
        
        return {
            'total_attacks': total_attacks,
            'total_blocked': total_blocked,
            'total_mutations': total_mutations,
            'total_honeypot': total_honeypot,
            'top_attackers': top_attackers
        }
    
    def get_attacks_by_hour(self, hour):
        conn = self.get_connection()
        cursor = conn.cursor()
        hour_str = hour.strftime('%Y-%m-%d %H')
        cursor.execute(
            "SELECT COUNT(*) FROM attacks WHERE strftime('%Y-%m-%d %H', timestamp) = ?",
            (hour_str,)
        )
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_hourly_attack_counts(self, hours_back=24):
        """Get hourly attack counts for the last N hours"""
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute(
            f"SELECT strftime('%H:00', timestamp) as hour, COUNT(*) as count FROM attacks WHERE timestamp >= datetime('now', '-{hours_back} hours') GROUP BY hour ORDER BY hour"
        )
        results = cursor.fetchall()
        conn.close()
        return {hour: count for hour, count in results}
    
    def get_attack_type_distribution(self):
        conn = self.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT attack_type, COUNT(*) FROM attacks GROUP BY attack_type')
        rows = cursor.fetchall()
        conn.close()
        return {row[0]: row[1] for row in rows}
    
    def get_recent_logs(self, limit=100):
        return self.get_attacks(limit)