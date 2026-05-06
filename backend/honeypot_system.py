"""
AegisMTD - Honeypot System
Fake vulnerable endpoints to trap and analyze attackers
"""

from flask import jsonify, request, render_template_string
from datetime import datetime
import random
import hashlib

class HoneypotSystem:
    """Honeypot system with fake vulnerable services"""
    
    def __init__(self, db, geoip_service):
        self.db = db
        self.geoip = geoip_service
        self.hit_count = 0
        
        # Fake service responses
        self.responses = {
            'admin': self.fake_admin_panel,
            'login': self.fake_login_page,
            'mysql': self.fake_mysql_service,
            'ssh': self.fake_ssh_service,
            'ftp': self.fake_ftp_service,
            'phpmyadmin': self.fake_phpmyadmin,
            'config': self.fake_config_file,
            'backup': self.fake_backup_listing
        }
    
    def register_honeypots(self, app):
        """Register honeypot endpoints with Flask app"""
        
        @app.route('/admin')
        @app.route('/admin/')
        def honeypot_admin():
            return self.handle_honeypot_hit('admin', '/admin')
        
        @app.route('/login')
        @app.route('/login.php')
        def honeypot_login():
            return self.handle_honeypot_hit('login', '/login')
        
        @app.route('/mysql')
        @app.route('/mysql/')
        def honeypot_mysql():
            return self.handle_honeypot_hit('mysql', '/mysql')
        
        @app.route('/ssh')
        def honeypot_ssh():
            return self.handle_honeypot_hit('ssh', '/ssh')
        
        @app.route('/ftp')
        def honeypot_ftp():
            return self.handle_honeypot_hit('ftp', '/ftp')
        
        @app.route('/phpmyadmin')
        @app.route('/phpmyadmin/')
        def honeypot_phpmyadmin():
            return self.handle_honeypot_hit('phpmyadmin', '/phpmyadmin')
        
        @app.route('/config')
        @app.route('/config.php')
        @app.route('/.env')
        def honeypot_config():
            return self.handle_honeypot_hit('config', request.path)
        
        @app.route('/backup')
        @app.route('/backup/')
        @app.route('/backups/')
        def honeypot_backup():
            return self.handle_honeypot_hit('backup', request.path)
        
        @app.route('/wp-admin')
        @app.route('/wp-admin/')
        def honeypot_wordpress():
            return self.handle_honeypot_hit('admin', '/wp-admin')
        
        @app.route('/api/v1/users')
        def honeypot_api_users():
            return self.handle_honeypot_hit('api', '/api/v1/users')
        
        @app.route('/shell')
        @app.route('/shell.php')
        def honeypot_shell():
            return self.handle_honeypot_hit('shell', request.path)
    
    def handle_honeypot_hit(self, service_type, path):
        """Handle honeypot interaction"""
        ip = self.get_client_ip()
        user_agent = request.headers.get('User-Agent', 'Unknown')
        method = request.method
        
        # Get geolocation
        geo = self.geoip.lookup(ip)
        
        # Log honeypot hit
        self.db.log_honeypot_interaction(
            ip=ip,
            command=f"{method} {path}",
            interaction_type=service_type
        )
        
        # Log as attack
        self.db.log_attack(
            ip=ip,
            attack_type='honeypot_hit',
            severity='MEDIUM',
            target=service_type
        )
        
        # Increment counter
        self.hit_count += 1
        
        # Return fake response
        response_func = self.responses.get(service_type, self.fake_generic_response)
        return response_func(ip, path)
    
    def fake_admin_panel(self, ip, path):
        """Fake admin panel"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Admin Panel - Login</title>
            <style>
                body { 
                    font-family: Arial; 
                    background: #2c3e50; 
                    color: #ecf0f1;
                    display: flex;
                    justify-content: center;
                    align-items: center;
                    height: 100vh;
                    margin: 0;
                }
                .login-box {
                    background: #34495e;
                    padding: 40px;
                    border-radius: 10px;
                    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
                    width: 300px;
                }
                h2 { text-align: center; margin-bottom: 30px; }
                input {
                    width: 100%;
                    padding: 12px;
                    margin: 10px 0;
                    border: none;
                    border-radius: 5px;
                    box-sizing: border-box;
                }
                button {
                    width: 100%;
                    padding: 12px;
                    background: #e74c3c;
                    color: white;
                    border: none;
                    border-radius: 5px;
                    cursor: pointer;
                    font-size: 16px;
                }
                button:hover { background: #c0392b; }
                .warning {
                    margin-top: 20px;
                    padding: 10px;
                    background: #e74c3c;
                    border-radius: 5px;
                    text-align: center;
                    font-size: 12px;
                }
            </style>
        </head>
        <body>
            <div class="login-box">
                <h2>🔒 Admin Panel</h2>
                <form>
                    <input type="text" placeholder="Username" name="username">
                    <input type="password" placeholder="Password" name="password">
                    <button type="submit">Login</button>
                </form>
                <div class="warning">
                    ⚠️ HONEYPOT DETECTED<br>
                    Your IP has been logged: """ + ip + """
                </div>
            </div>
        </body>
        </html>
        """
        return html, 200
    
    def fake_login_page(self, ip, path):
        """Fake login page"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>System Login</title>
            <style>
                body {
                    background: #000;
                    color: #0f0;
                    font-family: 'Courier New', monospace;
                    padding: 50px;
                }
                .terminal {
                    border: 2px solid #0f0;
                    padding: 20px;
                    max-width: 600px;
                }
                input {
                    background: #000;
                    color: #0f0;
                    border: 1px solid #0f0;
                    padding: 10px;
                    width: 100%;
                    margin: 10px 0;
                    font-family: 'Courier New', monospace;
                }
                .blink { animation: blink 1s infinite; }
                @keyframes blink { 50% { opacity: 0; } }
            </style>
        </head>
        <body>
            <div class="terminal">
                <h2>SYSTEM ACCESS TERMINAL</h2>
                <p>Login: <input type="text" placeholder="username"></p>
                <p>Password: <input type="password" placeholder="password"></p>
                <p style="color: #f00; margin-top: 20px;">
                    ⚠️ HONEYPOT ACTIVE - IP LOGGED: """ + ip + """
                </p>
                <p class="blink">█</p>
            </div>
        </body>
        </html>
        """
        return html, 200
    
    def fake_mysql_service(self, ip, path):
        """Fake MySQL service"""
        return jsonify({
            'error': 'Access denied for user',
            'code': 1045,
            'message': 'Access denied for user \'root\'@\'localhost\' (using password: NO)',
            'honeypot': True,
            'logged_ip': ip
        }), 403
    
    def fake_ssh_service(self, ip, path):
        """Fake SSH service"""
        return """SSH-2.0-OpenSSH_7.4
Protocol mismatch.
Connection closed by """ + ip + """
[HONEYPOT] All SSH attempts are logged and monitored.
""", 200, {'Content-Type': 'text/plain'}
    
    def fake_ftp_service(self, ip, path):
        """Fake FTP service"""
        return """220 FTP Server ready.
530 Login incorrect.
421 Service not available, closing control connection.
[HONEYPOT] IP """ + ip + """ logged.
""", 200, {'Content-Type': 'text/plain'}
    
    def fake_phpmyadmin(self, ip, path):
        """Fake phpMyAdmin"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>phpMyAdmin</title>
            <style>
                body { font-family: Arial; background: #f5f5f5; padding: 20px; }
                .container { background: white; padding: 30px; max-width: 500px; margin: 50px auto; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                h1 { color: #ff6b6b; }
                input { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ddd; border-radius: 3px; box-sizing: border-box; }
                button { width: 100%; padding: 10px; background: #4CAF50; color: white; border: none; border-radius: 3px; cursor: pointer; }
                .alert { background: #ff6b6b; color: white; padding: 15px; margin-top: 20px; border-radius: 3px; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>phpMyAdmin</h1>
                <form>
                    <input type="text" placeholder="Username" name="pma_username">
                    <input type="password" placeholder="Password" name="pma_password">
                    <button type="submit">Go</button>
                </form>
                <div class="alert">
                    ⚠️ HONEYPOT ALERT<br>
                    Unauthorized access attempt detected<br>
                    IP Address: """ + ip + """ has been logged
                </div>
            </div>
        </body>
        </html>
        """
        return html, 200
    
    def fake_config_file(self, ip, path):
        """Fake config file"""
        fake_config = f"""# Configuration File
# WARNING: HONEYPOT - Your IP {ip} has been logged

DB_HOST=localhost
DB_USER=admin
DB_PASS=fake_password_honeypot_{hashlib.md5(ip.encode()).hexdigest()[:8]}
DB_NAME=production_db

API_KEY=HONEYPOT_TRAP_{random.randint(10000, 99999)}
SECRET_KEY=fake_secret_key_logged

# All access attempts are monitored and logged
# IP: {ip}
# Timestamp: {datetime.now().isoformat()}
"""
        return fake_config, 200, {'Content-Type': 'text/plain'}
    
    def fake_backup_listing(self, ip, path):
        """Fake backup directory listing"""
        html = """
        <!DOCTYPE html>
        <html>
        <head>
            <title>Index of /backup</title>
            <style>
                body { font-family: monospace; padding: 20px; background: #f0f0f0; }
                h1 { border-bottom: 2px solid #333; }
                ul { list-style: none; padding: 0; }
                li { padding: 5px; }
                a { color: #0066cc; text-decoration: none; }
                a:hover { text-decoration: underline; }
                .warning { background: #ff6b6b; color: white; padding: 15px; margin: 20px 0; border-radius: 5px; }
            </style>
        </head>
        <body>
            <h1>Index of /backup</h1>
            <ul>
                <li><a href="database_backup_2024.sql">database_backup_2024.sql</a> - 45.2 MB</li>
                <li><a href="config_backup.tar.gz">config_backup.tar.gz</a> - 2.1 MB</li>
                <li><a href="users_export.csv">users_export.csv</a> - 890 KB</li>
                <li><a href="system_snapshot.zip">system_snapshot.zip</a> - 120 MB</li>
            </ul>
            <div class="warning">
                ⚠️ HONEYPOT DETECTED<br>
                This is a decoy directory. Your access attempt has been logged.<br>
                IP Address: """ + ip + """<br>
                Timestamp: """ + datetime.now().isoformat() + """
            </div>
        </body>
        </html>
        """
        return html, 200
    
    def fake_generic_response(self, ip, path):
        """Generic honeypot response"""
        return jsonify({
            'error': 'Unauthorized',
            'message': 'Access denied',
            'honeypot': True,
            'ip_logged': ip,
            'path': path,
            'timestamp': datetime.now().isoformat()
        }), 403
    
    def get_client_ip(self):
        """Get real client IP"""
        if request.headers.get('X-Forwarded-For'):
            return request.headers.get('X-Forwarded-For').split(',')[0].strip()
        elif request.headers.get('X-Real-IP'):
            return request.headers.get('X-Real-IP')
        else:
            return request.remote_addr or '0.0.0.0'
    
    def get_hit_count(self):
        """Get total honeypot hits"""
        return self.hit_count
    
    def get_recent_hits(self, limit=50):
        """Get recent honeypot hits"""
        return self.db.get_honeypot_logs(limit=limit)
