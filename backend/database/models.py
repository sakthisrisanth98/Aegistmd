"""
AegisMTD Database Models and Schema
"""

import sqlite3
import threading
import ipaddress
import os
from datetime import datetime
from typing import List, Dict, Optional
from config import Config
from werkzeug.security import generate_password_hash, check_password_hash

DEMO_IPS = {
    '45.142.212.61',
    '185.220.101.32',
    '103.253.145.28',
    '91.219.237.244',
    '194.67.93.18',
    '177.54.144.66',
    '202.134.4.210',
    '41.77.136.250',
    '195.154.146.35',
    '23.129.64.218'
}

class Database:
    """Main database class with thread-safe operations"""
    
    def __init__(self):
        self.db_path = Config.get_database_path()
        self.lock = threading.RLock()
        self.init_database()
    
    def get_connection(self):
        """Get database connection with proper settings"""
        conn = sqlite3.connect(
            self.db_path,
            timeout=Config.DATABASE_TIMEOUT,
            check_same_thread=False
        )
        conn.execute('PRAGMA journal_mode=WAL')
        conn.execute('PRAGMA synchronous=NORMAL')
        return conn
    
    def init_database(self):
        """Initialize all database tables"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Attacks table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS attacks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL DEFAULT 'demo',
                    source_ip TEXT NOT NULL,
                    source_port INTEGER,
                    destination TEXT,
                    attack_type TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    risk_score INTEGER DEFAULT 0,
                    evidence TEXT,
                    geo_country TEXT,
                    geo_city TEXT,
                    latitude REAL,
                    longitude REAL,
                    is_blocked BOOLEAN DEFAULT 0,
                    was_diverted BOOLEAN DEFAULT 0,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Honeypot sessions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS honeypot_sessions (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source_ip TEXT NOT NULL,
                    session_type TEXT NOT NULL,
                    attempted_username TEXT,
                    attempted_password TEXT,
                    commands_entered TEXT,
                    requested_paths TEXT,
                    interaction_count INTEGER DEFAULT 1,
                    first_seen DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_seen DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Blocked IPs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS blocked_ips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ip TEXT NOT NULL UNIQUE,
                    reason TEXT NOT NULL,
                    block_type TEXT DEFAULT 'temporary',
                    blocked_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    expires_at DATETIME,
                    is_active BOOLEAN DEFAULT 1
                )
            ''')
            
            # Incidents table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    source_ip TEXT NOT NULL,
                    severity TEXT NOT NULL,
                    risk_score INTEGER NOT NULL,
                    summary TEXT,
                    status TEXT DEFAULT 'open',
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    closed_at DATETIME
                )
            ''')
            
            # Activity logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS activity_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    source TEXT NOT NULL,
                    message TEXT NOT NULL,
                    related_ip TEXT,
                    metadata_json TEXT,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Mutations table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mutations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mutation_type TEXT NOT NULL,
                    previous_value TEXT,
                    new_value TEXT,
                    reason TEXT,
                    applied_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # System status table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS system_status (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    service_name TEXT NOT NULL,
                    service_state TEXT NOT NULL,
                    cpu_usage REAL,
                    memory_usage REAL,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Settings table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS settings (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    current_mode TEXT DEFAULT 'demo',
                    demo_enabled BOOLEAN DEFAULT 1,
                    real_mode_enabled BOOLEAN DEFAULT 1,
                    live_updates_enabled BOOLEAN DEFAULT 1,
                    deception_enabled BOOLEAN DEFAULT 1,
                    firewall_enabled BOOLEAN DEFAULT 1,
                    mtd_enabled BOOLEAN DEFAULT 1,
                    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            ''')

            # Users table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    email TEXT UNIQUE,
                    password_hash TEXT NOT NULL,
                    role TEXT NOT NULL DEFAULT 'viewer',
                    is_active BOOLEAN DEFAULT 1,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
                    last_login DATETIME
                )
            ''')
            
            # Insert default settings if not exists
            cursor.execute('SELECT COUNT(*) FROM settings')
            if cursor.fetchone()[0] == 0:
                cursor.execute('''
                    INSERT INTO settings (current_mode) VALUES (?)
                ''', (Config.DEFAULT_MODE,))

            # Seed default users if missing
            cursor.execute('SELECT COUNT(*) FROM users')
            if cursor.fetchone()[0] == 0:
                cursor.executemany('''
                    INSERT INTO users (username, email, password_hash, role, is_active)
                    VALUES (?, ?, ?, ?, 1)
                ''', [
                    (
                        os.environ.get('AEGIS_ADMIN_USER', 'admin'),
                        os.environ.get('AEGIS_ADMIN_EMAIL', 'admin@aegismtd.local'),
                        generate_password_hash(os.environ.get('AEGIS_ADMIN_PASSWORD', 'admin@123')),
                        'admin'
                    ),
                    (
                        os.environ.get('AEGIS_VIEWER_USER', 'viewer'),
                        os.environ.get('AEGIS_VIEWER_EMAIL', 'viewer@aegismtd.local'),
                        generate_password_hash(os.environ.get('AEGIS_VIEWER_PASSWORD', 'viewer@123')),
                        'viewer'
                    )
                ])
            
            conn.commit()
            conn.close()

    def get_user_by_identity(self, identity: str) -> Optional[Dict]:
        """Get a user by username or email."""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                SELECT id, username, email, password_hash, role, is_active, created_at, last_login
                FROM users
                WHERE username = ? OR email = ?
                LIMIT 1
            ''', (identity, identity))
            row = cursor.fetchone()
            conn.close()

            if not row:
                return None

            columns = ['id', 'username', 'email', 'password_hash', 'role', 'is_active', 'created_at', 'last_login']
            return dict(zip(columns, row))

    def verify_user_credentials(self, identity: str, password: str) -> Optional[Dict]:
        """Validate a username/email + password pair."""
        user = self.get_user_by_identity(identity)
        if not user or not user.get('is_active'):
            return None

        if not check_password_hash(user['password_hash'], password):
            return None

        self.update_user_last_login(user['id'])
        user['last_login'] = datetime.now().isoformat()
        user.pop('password_hash', None)
        return user

    def update_user_last_login(self, user_id: int) -> None:
        """Update the last-login timestamp."""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            cursor.execute('UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?', (user_id,))
            conn.commit()
            conn.close()

    def _filter_records_by_mode(self, records: List[Dict], ip_field: str, mode: str = None) -> List[Dict]:
        """Filter shared tables by known demo IPs when mode-specific separation is needed."""
        def is_local_only(ip_value: str) -> bool:
            try:
                ip_obj = ipaddress.ip_address(ip_value)
                return ip_obj.is_loopback or ip_obj.is_unspecified
            except ValueError:
                return ip_value in ('localhost', 'unknown', None)

        if mode == 'demo':
            return [
                record for record in records
                if record.get(ip_field) in DEMO_IPS
            ]
        if mode in ('real', 'honeypot'):
            return [
                record for record in records
                if record.get(ip_field) not in DEMO_IPS and not is_local_only(record.get(ip_field))
            ]
        return records
    
    # Attack operations
    def log_attack(self, mode: str, source_ip: str, attack_type: str, severity: str, 
                   risk_score: int = 0, evidence: str = None, geo_data: Dict = None,
                   destination: str = None, source_port: int = None) -> int:
        """Log an attack event"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Ensure evidence is a string
            if isinstance(evidence, list):
                evidence = '; '.join(evidence)
            
            cursor.execute('''
                INSERT INTO attacks (
                    mode, source_ip, source_port, destination, attack_type, 
                    severity, risk_score, evidence, geo_country, geo_city, 
                    latitude, longitude
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                mode, source_ip, source_port, destination, attack_type,
                severity, risk_score, evidence,
                geo_data.get('country') if geo_data else None,
                geo_data.get('city') if geo_data else None,
                geo_data.get('lat') if geo_data else None,
                geo_data.get('lng') if geo_data else None
            ))
            
            attack_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return attack_id
    
    def get_attacks(self, mode: str = None, limit: int = 100) -> List[Dict]:
        """Get attacks, optionally filtered by mode"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if mode:
                cursor.execute('''
                    SELECT * FROM attacks WHERE mode = ? 
                    ORDER BY created_at DESC LIMIT ?
                ''', (mode, limit))
            else:
                cursor.execute('''
                    SELECT * FROM attacks ORDER BY created_at DESC LIMIT ?
                ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            columns = [
                'id', 'mode', 'source_ip', 'source_port', 'destination',
                'attack_type', 'severity', 'risk_score', 'evidence',
                'geo_country', 'geo_city', 'latitude', 'longitude',
                'is_blocked', 'was_diverted', 'created_at'
            ]
            
            return [dict(zip(columns, row)) for row in rows]
    
    # Honeypot operations
    def log_honeypot_session(self, source_ip: str, session_type: str,
                           username: str = None, password: str = None,
                           commands: str = None, paths: str = None) -> int:
        """Log honeypot interaction"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Check if session exists
            cursor.execute('''
                SELECT id, interaction_count FROM honeypot_sessions 
                WHERE source_ip = ? AND session_type = ?
            ''', (source_ip, session_type))
            
            existing = cursor.fetchone()
            
            if existing:
                # Update existing session
                cursor.execute('''
                    UPDATE honeypot_sessions SET
                        interaction_count = interaction_count + 1,
                        last_seen = CURRENT_TIMESTAMP,
                        commands_entered = COALESCE(commands_entered, '') || ? || '\n',
                        requested_paths = COALESCE(requested_paths, '') || ? || '\n'
                    WHERE id = ?
                ''', (commands or '', paths or '', existing[0]))
                session_id = existing[0]
            else:
                # Create new session
                cursor.execute('''
                    INSERT INTO honeypot_sessions (
                        source_ip, session_type, attempted_username,
                        attempted_password, commands_entered, requested_paths
                    ) VALUES (?, ?, ?, ?, ?, ?)
                ''', (source_ip, session_type, username, password, commands, paths))
                session_id = cursor.lastrowid
            
            conn.commit()
            conn.close()
            return session_id
    
    def get_honeypot_sessions(self, limit: int = 100, mode: str = None) -> List[Dict]:
        """Get honeypot sessions"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM honeypot_sessions 
                ORDER BY last_seen DESC LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            columns = [
                'id', 'source_ip', 'session_type', 'attempted_username',
                'attempted_password', 'commands_entered', 'requested_paths',
                'interaction_count', 'first_seen', 'last_seen'
            ]
            
            sessions = [dict(zip(columns, row)) for row in rows]
            return self._filter_records_by_mode(sessions, 'source_ip', mode)[:limit]

    def get_blocked_ips(self, active_only: bool = True, limit: int = 100, mode: str = None) -> List[Dict]:
        """Get blocked IPs"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if active_only:
                cursor.execute('''
                    SELECT * FROM blocked_ips WHERE is_active = 1 
                    ORDER BY blocked_at DESC LIMIT ?
                ''', (limit,))
            else:
                cursor.execute('''
                    SELECT * FROM blocked_ips 
                    ORDER BY blocked_at DESC LIMIT ?
                ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            columns = [
                'id', 'ip', 'reason', 'block_type', 'blocked_at', 
                'expires_at', 'is_active'
            ]
            
            blocked_ips = [dict(zip(columns, row)) for row in rows]
            return self._filter_records_by_mode(blocked_ips, 'ip', mode)[:limit]
    
    def block_ip(self, ip: str, reason: str, block_type: str = 'temporary', 
                 duration_hours: int = 24) -> int:
        """Block an IP address"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Calculate expiry time
            expires_at = None
            if block_type == 'temporary' and duration_hours:
                from datetime import timedelta
                expires_at = datetime.now() + timedelta(hours=duration_hours)
            
            cursor.execute('''
                INSERT OR REPLACE INTO blocked_ips (
                    ip, reason, block_type, expires_at, is_active
                ) VALUES (?, ?, ?, ?, 1)
            ''', (ip, reason, block_type, expires_at))
            
            block_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return block_id

    def log_mutation(self, mutation_type: str, previous_value: str = None,
                    new_value: str = None, reason: str = None) -> int:
        """Log a service mutation event"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()

            cursor.execute('''
                INSERT INTO mutations (mutation_type, previous_value, new_value, reason)
                VALUES (?, ?, ?, ?)
            ''', (mutation_type, previous_value, new_value, reason))

            mutation_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return mutation_id

    def count_attacks_by_ip(self, source_ip: str, mode: str = None) -> int:
        """Count attacks for a source IP, optionally filtered by mode"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()

            if mode:
                cursor.execute('SELECT COUNT(*) FROM attacks WHERE source_ip = ? AND mode = ?', (source_ip, mode))
            else:
                cursor.execute('SELECT COUNT(*) FROM attacks WHERE source_ip = ?', (source_ip,))

            count = cursor.fetchone()[0]
            conn.close()
            return count
    
    # Incident operations
    def create_incident(self, title: str, description: str, severity: str,
                       source_ip: str, attack_type: str) -> int:
        """Create a new incident"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Ensure attack_type is a string
            if isinstance(attack_type, list):
                attack_type = ', '.join(attack_type)
            
            # Combine description and attack_type for summary
            summary = f"{description} (Attack type: {attack_type})"
            
            cursor.execute('''
                INSERT INTO incidents (
                    title, source_ip, severity, risk_score, summary
                ) VALUES (?, ?, ?, ?, ?)
            ''', (title, source_ip, severity, 75, summary))
            
            incident_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return incident_id
    
    def get_incidents(self, status: str = None, limit: int = 100) -> List[Dict]:
        """Get incidents"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            if status:
                cursor.execute('''
                    SELECT * FROM incidents WHERE status = ? 
                    ORDER BY created_at DESC LIMIT ?
                ''', (status, limit))
            else:
                cursor.execute('''
                    SELECT * FROM incidents ORDER BY created_at DESC LIMIT ?
                ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            columns = [
                'id', 'title', 'source_ip', 'severity', 'risk_score',
                'summary', 'status', 'created_at', 'closed_at'
            ]
            
            return [dict(zip(columns, row)) for row in rows]
    
    # Statistics and analytics
    def get_dashboard_stats(self, mode: str = None) -> Dict:
        """Get dashboard statistics"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            stats = {}
            
            # Attack counts
            if mode:
                cursor.execute('SELECT COUNT(*) FROM attacks WHERE mode = ?', (mode,))
            else:
                cursor.execute('SELECT COUNT(*) FROM attacks')
            stats['total_attacks'] = cursor.fetchone()[0]
            
            # Shared tables need mode-aware filtering because they don't store mode directly.
            stats['blocked_ips'] = len(self.get_blocked_ips(active_only=True, limit=10000, mode=mode))
            stats['honeypot_sessions'] = len(self.get_honeypot_sessions(limit=10000, mode=mode))
            
            # Incidents
            cursor.execute('SELECT COUNT(*) FROM incidents WHERE status = "open"')
            stats['open_incidents'] = cursor.fetchone()[0]
            
            # Mutations need mode-aware filtering because the table stores a reason, not a mode column.
            if mode == 'demo':
                cursor.execute('''
                    SELECT COUNT(*) FROM mutations
                    WHERE reason LIKE "%demo%" OR reason LIKE "%Demo%"
                ''')
            elif mode == 'real':
                cursor.execute('''
                    SELECT COUNT(*) FROM mutations
                    WHERE reason IS NULL
                       OR (reason NOT LIKE "%demo%" AND reason NOT LIKE "%Demo%")
                ''')
            else:
                cursor.execute('SELECT COUNT(*) FROM mutations')
            stats['mutations'] = cursor.fetchone()[0]
            
            # Top attackers
            if mode:
                cursor.execute('''
                    SELECT source_ip, COUNT(*) as count FROM attacks 
                    WHERE mode = ? GROUP BY source_ip 
                    ORDER BY count DESC LIMIT 10
                ''', (mode,))
            else:
                cursor.execute('''
                    SELECT source_ip, COUNT(*) as count FROM attacks 
                    GROUP BY source_ip ORDER BY count DESC LIMIT 10
                ''')
            
            stats['top_attackers'] = [
                {'ip': row[0], 'count': row[1]} for row in cursor.fetchall()
            ]
            
            # Attack type distribution
            if mode:
                cursor.execute('''
                    SELECT attack_type, COUNT(*) as count FROM attacks 
                    WHERE mode = ? GROUP BY attack_type
                ''', (mode,))
            else:
                cursor.execute('''
                    SELECT attack_type, COUNT(*) as count FROM attacks 
                    GROUP BY attack_type
                ''')
            
            stats['attack_types'] = dict(cursor.fetchall())
            
            conn.close()
            return stats
    
    # Settings operations
    def get_settings(self) -> Dict:
        """Get current settings"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM settings ORDER BY id DESC LIMIT 1')
            row = cursor.fetchone()
            conn.close()
            
            if row:
                columns = [
                    'id', 'current_mode', 'demo_enabled', 'real_mode_enabled',
                    'live_updates_enabled', 'deception_enabled', 'firewall_enabled',
                    'mtd_enabled', 'updated_at'
                ]
                return dict(zip(columns, row))
            
            return {'current_mode': Config.DEFAULT_MODE}
    
    def update_settings(self, **kwargs) -> bool:
        """Update settings"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            # Get current settings
            settings = self.get_settings()
            settings.update(kwargs)
            settings['updated_at'] = datetime.now()
            
            cursor.execute('''
                INSERT OR REPLACE INTO settings (
                    current_mode, demo_enabled, real_mode_enabled,
                    live_updates_enabled, deception_enabled, firewall_enabled,
                    mtd_enabled, updated_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                settings['current_mode'], settings.get('demo_enabled', True),
                settings.get('real_mode_enabled', True), settings.get('live_updates_enabled', True),
                settings.get('deception_enabled', True), settings.get('firewall_enabled', True),
                settings.get('mtd_enabled', True), settings['updated_at']
            ))
            
            conn.commit()
            conn.close()
            return True
    
    def clear_demo_data(self) -> bool:
        """Clear all demo mode data COMPLETELY"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            try:
                # Clear demo attacks (by mode only, since source column doesn't exist)
                cursor.execute('DELETE FROM attacks WHERE mode = "demo"')
                
                # Clear attacks from known demo IPs (regardless of mode tag)
                demo_ips = list(DEMO_IPS)
                
                # Delete attacks from demo IPs
                for ip in demo_ips:
                    cursor.execute('DELETE FROM attacks WHERE source_ip = ?', (ip,))
                
                # Clear demo blocked IPs (known demo IPs)
                for ip in demo_ips:
                    cursor.execute('DELETE FROM blocked_ips WHERE ip = ?', (ip,))
                
                # Clear demo honeypot sessions from demo IPs
                for ip in demo_ips:
                    cursor.execute('DELETE FROM honeypot_sessions WHERE source_ip = ?', (ip,))
                
                # Clear demo-related activity logs
                cursor.execute('DELETE FROM activity_logs WHERE source = "demo"')
                
                # Clear demo mutations
                cursor.execute('DELETE FROM mutations WHERE reason LIKE "%demo%" OR reason LIKE "%Demo%"')
                
                conn.commit()
                print("Demo data cleared completely (including demo IPs)")
                return True
                
            except Exception as e:
                conn.rollback()
                print(f"Error clearing demo data: {e}")
                return False
            finally:
                conn.close()
    
    def get_mutations(self, limit: int = 100) -> List[Dict]:
        """Get mutation history"""
        with self.lock:
            conn = self.get_connection()
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM mutations 
                ORDER BY applied_at DESC LIMIT ?
            ''', (limit,))
            
            rows = cursor.fetchall()
            conn.close()
            
            columns = [
                'id', 'mutation_type', 'previous_value', 'new_value',
                'reason', 'applied_at'
            ]
            
            return [dict(zip(columns, row)) for row in rows]
