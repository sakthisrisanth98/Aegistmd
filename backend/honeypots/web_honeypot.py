"""
AegisMTD Web Honeypot
Implements fake web services like admin panels, login pages, and APIs
"""

from flask import Flask, request, jsonify, render_template_string
from typing import Dict, Any, Optional
import json
import time
import random
from datetime import datetime

class WebHoneypot:
    """Web-based honeypot for capturing HTTP-based attacks"""
    
    def __init__(self, deception_controller=None, database=None):
        self.deception_controller = deception_controller
        self.db = database
        
        # Fake response templates
        self.templates = {
            'admin_login': '''
<!DOCTYPE html>
<html>
<head>
    <title>Admin Panel - Login</title>
    <style>
        body { font-family: Arial; background: #f5f5f5; padding: 50px; }
        .login-box { max-width: 400px; margin: 0 auto; background: white; padding: 30px; border-radius: 5px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        input { width: 100%; padding: 10px; margin: 10px 0; border: 1px solid #ddd; }
        button { width: 100%; padding: 12px; background: #007cba; color: white; border: none; cursor: pointer; }
        .error { color: red; margin: 10px 0; }
    </style>
</head>
<body>
    <div class="login-box">
        <h2>Administrator Login</h2>
        {% if error %}
        <div class="error">{{ error }}</div>
        {% endif %}
        <form method="post">
            <input type="text" name="username" placeholder="Username" required>
            <input type="password" name="password" placeholder="Password" required>
            <button type="submit">Login</button>
        </form>
        <p><small>Authorized personnel only</small></p>
    </div>
</body>
</html>
            ''',
            
            'fake_dashboard': '''
<!DOCTYPE html>
<html>
<head>
    <title>System Dashboard</title>
    <style>
        body { font-family: Arial; margin: 0; background: #f0f0f0; }
        .header { background: #333; color: white; padding: 15px; }
        .content { padding: 20px; }
        .card { background: white; padding: 20px; margin: 10px 0; border-radius: 5px; }
        .metric { display: inline-block; margin: 10px 20px; }
        .value { font-size: 24px; font-weight: bold; color: #007cba; }
    </style>
</head>
<body>
    <div class="header">
        <h1>System Dashboard</h1>
        <span>Welcome, Administrator</span>
    </div>
    <div class="content">
        <div class="card">
            <h3>System Status</h3>
            <div class="metric">
                <div class="value">98.5%</div>
                <div>Uptime</div>
            </div>
            <div class="metric">
                <div class="value">1,247</div>
                <div>Active Users</div>
            </div>
            <div class="metric">
                <div class="value">15.2 GB</div>
                <div>Memory Usage</div>
            </div>
        </div>
        <div class="card">
            <h3>Recent Activity</h3>
            <p>• User login: admin@company.com</p>
            <p>• Database backup completed</p>
            <p>• System update available</p>
        </div>
    </div>
</body>
</html>
            ''',
            
            'api_response': {
                'users': [
                    {'id': 1, 'username': 'admin', 'role': 'administrator'},
                    {'id': 2, 'username': 'user1', 'role': 'user'},
                    {'id': 3, 'username': 'guest', 'role': 'guest'}
                ],
                'version': '2.1.4',
                'endpoints': ['/api/users', '/api/data', '/api/config', '/api/logs']
            }
        }
    
    def register_routes(self, app):
        """Register honeypot routes on the main Flask app"""
        
        @app.route('/honeypot/admin', methods=['GET', 'POST'])
        @app.route('/honeypot/admin/', methods=['GET', 'POST'])
        def honeypot_admin_panel():
            return self.handle_admin_panel(request)
        
        @app.route('/honeypot/login', methods=['GET', 'POST'])
        @app.route('/honeypot/login/', methods=['GET', 'POST'])
        def honeypot_login_page():
            return self.handle_login_page(request)
        
        @app.route('/honeypot/api/v1/<path:endpoint>')
        @app.route('/honeypot/api/<path:endpoint>')
        def honeypot_api_endpoint(endpoint):
            return self.handle_api_request(request, endpoint)
        
        @app.route('/honeypot/phpmyadmin')
        @app.route('/honeypot/phpmyadmin/')
        def honeypot_phpmyadmin():
            return self.handle_database_panel(request)
        
        @app.route('/honeypot/.env')
        @app.route('/honeypot/config.php')
        @app.route('/honeypot/wp-config.php')
        def honeypot_config_files():
            return self.handle_config_file(request)
        
        @app.route('/honeypot/backup/')
        @app.route('/honeypot/backups/')
        def honeypot_backup_directory():
            return self.handle_directory_listing(request, 'backup')
        
        # Catch-all for other suspicious paths
        @app.route('/honeypot/<path:path>')
        def honeypot_catch_all(path):
            return self.handle_generic_request(request, path)
    
    def handle_admin_panel(self, request) -> str:
        """Handle admin panel requests"""
        source_ip = self.get_client_ip(request)
        
        # Log the interaction
        self.log_interaction(source_ip, 'admin_panel_access', {
            'path': request.path,
            'method': request.method,
            'user_agent': request.headers.get('User-Agent', ''),
            'form_data': dict(request.form) if request.form else None
        })
        
        if request.method == 'POST':
            # Capture login attempt
            username = request.form.get('username', '')
            password = request.form.get('password', '')
            
            self.log_interaction(source_ip, 'admin_login_attempt', {
                'username': username,
                'password': password,
                'user_agent': request.headers.get('User-Agent', '')
            })
            
            # Always fail but make it look realistic
            time.sleep(random.uniform(1.0, 2.5))  # Realistic delay
            
            error_messages = [
                'Invalid username or password',
                'Authentication failed',
                'Access denied',
                'Login failed. Please try again.'
            ]
            
            return render_template_string(
                self.templates['admin_login'], 
                error=random.choice(error_messages)
            )
        
        # Show login form
        return render_template_string(self.templates['admin_login'])
    
    def handle_login_page(self, request) -> str:
        """Handle generic login page requests"""
        source_ip = self.get_client_ip(request)
        
        self.log_interaction(source_ip, 'login_page_access', {
            'path': request.path,
            'method': request.method,
            'user_agent': request.headers.get('User-Agent', '')
        })
        
        if request.method == 'POST':
            username = request.form.get('username', '')
            password = request.form.get('password', '')
            
            self.log_interaction(source_ip, 'login_attempt', {
                'username': username,
                'password': password,
                'user_agent': request.headers.get('User-Agent', '')
            })
            
            time.sleep(random.uniform(0.8, 2.0))
            
            return render_template_string(
                self.templates['admin_login'], 
                error='Invalid credentials'
            )
        
        return render_template_string(self.templates['admin_login'])
    
    def handle_api_request(self, request, endpoint: str) -> str:
        """Handle API endpoint requests"""
        source_ip = self.get_client_ip(request)
        
        self.log_interaction(source_ip, 'api_access', {
            'endpoint': endpoint,
            'method': request.method,
            'user_agent': request.headers.get('User-Agent', ''),
            'query_params': dict(request.args),
            'json_data': request.get_json() if request.is_json else None
        })
        
        # Add realistic delay
        time.sleep(random.uniform(0.2, 0.8))
        
        # Return fake API data
        if 'users' in endpoint:
            return jsonify(self.templates['api_response']['users'])
        elif 'config' in endpoint:
            return jsonify({
                'database': {'host': 'localhost', 'name': 'app_db'},
                'cache': {'enabled': True, 'ttl': 3600},
                'debug': False
            })
        elif 'logs' in endpoint:
            return jsonify({
                'logs': [
                    {'timestamp': '2024-01-15 10:30:00', 'level': 'INFO', 'message': 'User login successful'},
                    {'timestamp': '2024-01-15 10:25:00', 'level': 'WARN', 'message': 'Failed login attempt'},
                    {'timestamp': '2024-01-15 10:20:00', 'level': 'INFO', 'message': 'System backup started'}
                ]
            })
        else:
            return jsonify(self.templates['api_response'])
    
    def handle_database_panel(self, request) -> str:
        """Handle database management panel requests"""
        source_ip = self.get_client_ip(request)
        
        self.log_interaction(source_ip, 'database_panel_access', {
            'path': request.path,
            'user_agent': request.headers.get('User-Agent', '')
        })
        
        # Return fake phpMyAdmin-like interface
        fake_phpmyadmin = '''
<!DOCTYPE html>
<html>
<head>
    <title>phpMyAdmin</title>
    <style>
        body { font-family: Arial; margin: 0; }
        .header { background: #2c3e50; color: white; padding: 10px; }
        .sidebar { width: 200px; float: left; background: #ecf0f1; height: 500px; padding: 10px; }
        .content { margin-left: 220px; padding: 20px; }
        .db-list { list-style: none; padding: 0; }
        .db-list li { padding: 5px; border-bottom: 1px solid #bdc3c7; }
    </style>
</head>
<body>
    <div class="header">
        <h2>phpMyAdmin 4.9.7</h2>
    </div>
    <div class="sidebar">
        <h4>Databases</h4>
        <ul class="db-list">
            <li>information_schema</li>
            <li>mysql</li>
            <li>performance_schema</li>
            <li>app_database</li>
            <li>user_data</li>
        </ul>
    </div>
    <div class="content">
        <h3>Welcome to phpMyAdmin</h3>
        <p>MySQL server version: 8.0.25</p>
        <p>Server: localhost via TCP/IP</p>
        <p>Please select a database from the left panel.</p>
    </div>
</body>
</html>
        '''
        
        return fake_phpmyadmin
    
    def handle_config_file(self, request) -> str:
        """Handle configuration file requests"""
        source_ip = self.get_client_ip(request)
        
        self.log_interaction(source_ip, 'config_file_access', {
            'path': request.path,
            'user_agent': request.headers.get('User-Agent', '')
        })
        
        # Return fake configuration content
        if '.env' in request.path:
            return '''# Environment Configuration
DB_HOST=localhost
DB_DATABASE=app_database
DB_USERNAME=app_user
DB_PASSWORD=secure_password_123
APP_KEY=base64:randomkeyhere123456789
APP_DEBUG=false
MAIL_DRIVER=smtp
MAIL_HOST=smtp.company.com
MAIL_USERNAME=noreply@company.com
MAIL_PASSWORD=mail_password_456
'''
        else:
            return '''<?php
define('DB_NAME', 'app_database');
define('DB_USER', 'db_user');
define('DB_PASSWORD', 'db_password_789');
define('DB_HOST', 'localhost');
define('AUTH_KEY', 'random_auth_key_here');
define('SECURE_AUTH_KEY', 'secure_key_here');
?>'''
    
    def handle_directory_listing(self, request, directory: str) -> str:
        """Handle directory listing requests"""
        source_ip = self.get_client_ip(request)
        
        self.log_interaction(source_ip, 'directory_listing', {
            'directory': directory,
            'path': request.path,
            'user_agent': request.headers.get('User-Agent', '')
        })
        
        fake_listing = f'''
<!DOCTYPE html>
<html>
<head>
    <title>Index of /{directory}/</title>
</head>
<body>
    <h1>Index of /{directory}/</h1>
    <ul>
        <li><a href="../">../</a></li>
        <li><a href="database_backup_2024.sql">database_backup_2024.sql</a> - 15.2 MB</li>
        <li><a href="config_backup.zip">config_backup.zip</a> - 2.1 MB</li>
        <li><a href="user_data.csv">user_data.csv</a> - 8.7 MB</li>
        <li><a href="logs/">logs/</a></li>
    </ul>
</body>
</html>
        '''
        
        return fake_listing
    
    def handle_generic_request(self, request, path: str) -> str:
        """Handle other suspicious requests"""
        source_ip = self.get_client_ip(request)
        
        self.log_interaction(source_ip, 'generic_access', {
            'path': path,
            'full_path': request.path,
            'method': request.method,
            'user_agent': request.headers.get('User-Agent', ''),
            'query_params': dict(request.args)
        })
        
        # Return 404 but log the attempt
        return '''
<!DOCTYPE html>
<html>
<head>
    <title>404 Not Found</title>
</head>
<body>
    <h1>Not Found</h1>
    <p>The requested URL was not found on this server.</p>
</body>
</html>
        ''', 404
    
    def log_interaction(self, source_ip: str, interaction_type: str, data: Dict[str, Any]):
        """Log honeypot interaction"""
        
        interaction_record = {
            'timestamp': datetime.now().isoformat(),
            'source_ip': source_ip,
            'interaction_type': interaction_type,
            'data': data
        }
        
        print(f"🍯 Honeypot interaction: {source_ip} -> {interaction_type}")
        
        # Store in database if available
        if self.db:
            self.db.log_honeypot_session(
                source_ip=source_ip,
                session_type='web_honeypot',
                interaction_data=data,
                session_id=f"WEB_{int(time.time())}_{source_ip.replace('.', '_')}"
            )
        
        # Notify deception controller if available
        if self.deception_controller:
            self.deception_controller.log_honeypot_interaction(source_ip, interaction_type, data)

    def get_client_ip(self, request) -> str:
        """Resolve the original client IP when running behind a reverse proxy."""
        return (
            request.environ.get('aegis.client_ip') or
            request.headers.get('CF-Connecting-IP') or
            request.headers.get('X-Real-IP') or
            (request.headers.get('X-Forwarded-For', '').split(',')[0].strip() if request.headers.get('X-Forwarded-For') else '') or
            request.remote_addr or
            '0.0.0.0'
        )
    
    def run(self, host='0.0.0.0', port=8080, debug=False):
        """Run the web honeypot"""
        print(f"🍯 Starting Web Honeypot on {host}:{port}")
        self.app.run(host=host, port=port, debug=debug)
