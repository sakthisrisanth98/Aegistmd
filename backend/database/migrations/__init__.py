# Database Migrations
# This directory contains database migration scripts

# Initial migration - create all tables
# Run this when setting up the database for the first time

CREATE_TABLES_SQL = """
-- Create attacks table
CREATE TABLE IF NOT EXISTS attacks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mode TEXT NOT NULL DEFAULT 'real',
    source_ip TEXT NOT NULL,
    source_port INTEGER,
    destination TEXT,
    attack_type TEXT NOT NULL,
    severity TEXT NOT NULL DEFAULT 'MEDIUM',
    risk_score INTEGER DEFAULT 0,
    evidence TEXT,
    geo_country TEXT,
    geo_city TEXT,
    latitude REAL,
    longitude REAL,
    is_blocked BOOLEAN DEFAULT FALSE,
    was_diverted BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create honeypot_sessions table
CREATE TABLE IF NOT EXISTS honeypot_sessions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source_ip TEXT NOT NULL,
    session_type TEXT NOT NULL,
    attempted_username TEXT,
    attempted_password TEXT,
    commands_entered TEXT,
    requested_paths TEXT,
    interaction_count INTEGER DEFAULT 0,
    first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create blocked_ips table
CREATE TABLE IF NOT EXISTS blocked_ips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ip TEXT NOT NULL,
    reason TEXT NOT NULL,
    block_type TEXT NOT NULL DEFAULT 'temporary',
    blocked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    expires_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Create incidents table
CREATE TABLE IF NOT EXISTS incidents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    source_ip TEXT,
    severity TEXT NOT NULL DEFAULT 'MEDIUM',
    risk_score INTEGER DEFAULT 0,
    summary TEXT,
    status TEXT DEFAULT 'open',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    closed_at TIMESTAMP
);

-- Create activity_logs table
CREATE TABLE IF NOT EXISTS activity_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_type TEXT NOT NULL,
    source TEXT NOT NULL,
    message TEXT NOT NULL,
    related_ip TEXT,
    metadata_json TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create mutations table
CREATE TABLE IF NOT EXISTS mutations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mutation_type TEXT NOT NULL,
    previous_value TEXT NOT NULL,
    new_value TEXT NOT NULL,
    reason TEXT NOT NULL,
    applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create system_status table
CREATE TABLE IF NOT EXISTS system_status (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    service_name TEXT NOT NULL,
    service_state TEXT NOT NULL,
    cpu_usage REAL DEFAULT 0.0,
    memory_usage REAL DEFAULT 0.0,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create settings table
CREATE TABLE IF NOT EXISTS settings (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    current_mode TEXT DEFAULT 'demo',
    demo_enabled BOOLEAN DEFAULT TRUE,
    real_mode_enabled BOOLEAN DEFAULT TRUE,
    live_updates_enabled BOOLEAN DEFAULT TRUE,
    deception_enabled BOOLEAN DEFAULT TRUE,
    firewall_enabled BOOLEAN DEFAULT TRUE,
    mtd_enabled BOOLEAN DEFAULT TRUE,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_attacks_source_ip ON attacks(source_ip);
CREATE INDEX IF NOT EXISTS idx_attacks_created_at ON attacks(created_at);
CREATE INDEX IF NOT EXISTS idx_attacks_mode ON attacks(mode);
CREATE INDEX IF NOT EXISTS idx_blocked_ips_ip ON blocked_ips(ip);
CREATE INDEX IF NOT EXISTS idx_blocked_ips_active ON blocked_ips(is_active);
CREATE INDEX IF NOT EXISTS idx_honeypot_sessions_ip ON honeypot_sessions(source_ip);
CREATE INDEX IF NOT EXISTS idx_incidents_status ON incidents(status);
CREATE INDEX IF NOT EXISTS idx_activity_logs_timestamp ON activity_logs(timestamp);
"""