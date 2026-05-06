from flask import Flask, jsonify, request, send_from_directory, redirect, url_for, render_template_string, session, current_app
from flask_cors import CORS
import threading
import os
from datetime import datetime, timedelta
import re
import random
import time
from functools import wraps
import ipaddress

# Import core components
from config import Config
from database.models import Database
from core.mode_controller import ModeController
from core.event_pipeline import EventPipeline
from core.simulator import DemoAttackSimulator
from core.geoip_service import GeoIPService
from core.detection_engine import DetectionEngine
from core.classifier import ThreatClassifier
from core.risk_engine import RiskEngine
from core.response_orchestrator import ResponseOrchestrator
from core.deception_controller import DeceptionController
from core.incident_manager import IncidentManager
from core.firewall_manager import FirewallManager
from core.mutation_engine import MutationEngine

# Import route modules
from routes.mode_routes import mode_bp
from routes.dashboard_routes import dashboard_bp
from routes.attack_routes import attack_bp
from routes.firewall_routes import firewall_bp
from routes.incident_routes import incident_bp

# Import honeypots
from honeypots.web_honeypot import WebHoneypot

def create_app():
    """Application factory"""
    app = Flask(__name__, static_folder='../frontend', static_url_path='')
    app.config.from_object(Config)
    app.secret_key = Config.SECRET_KEY
    
    # Enable CORS
    CORS(app)

    def get_current_user():
        user_id = session.get('user_id')
        username = session.get('username')
        role = session.get('role')
        if not user_id or not username or not role:
            return None
        return {
            'id': user_id,
            'username': username,
            'role': role
        }

    def is_authenticated():
        return get_current_user() is not None

    def wants_json_response():
        return (
            request.path.startswith('/api/') or
            request.headers.get('X-Requested-With') == 'XMLHttpRequest' or
            'application/json' in request.headers.get('Accept', '')
        )

    def _is_valid_ip(candidate: str) -> bool:
        try:
            ipaddress.ip_address(candidate)
            return True
        except ValueError:
            return False

    def _is_public_ip(candidate: str) -> bool:
        try:
            ip_obj = ipaddress.ip_address(candidate)
            return not (
                ip_obj.is_private or
                ip_obj.is_loopback or
                ip_obj.is_reserved or
                ip_obj.is_link_local or
                ip_obj.is_multicast or
                ip_obj.is_unspecified
            )
        except ValueError:
            return False

    def get_client_ip():
        """Resolve the best client IP, preferring public forwarded IPs behind proxies."""
        forwarded_chain = []
        for header_name in ('CF-Connecting-IP', 'X-Forwarded-For', 'X-Real-IP'):
            raw_value = request.headers.get(header_name, '')
            if not raw_value:
                continue
            if header_name == 'X-Forwarded-For':
                forwarded_chain.extend([part.strip() for part in raw_value.split(',') if part.strip()])
            else:
                forwarded_chain.append(raw_value.strip())

        remote_addr = (request.remote_addr or '').strip()
        if remote_addr:
            forwarded_chain.append(remote_addr)

        valid_candidates = [ip for ip in forwarded_chain if _is_valid_ip(ip)]
        for ip in valid_candidates:
            if _is_public_ip(ip):
                return ip
        if valid_candidates:
            return valid_candidates[0]
        return remote_addr or 'unknown'

    def login_required(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            if not is_authenticated():
                if wants_json_response():
                    return jsonify({'error': 'Authentication required'}), 401
                return redirect('/login.html')
            return view_func(*args, **kwargs)
        return wrapped_view

    def admin_required(view_func):
        @wraps(view_func)
        def wrapped_view(*args, **kwargs):
            user = get_current_user()
            if not user:
                if wants_json_response():
                    return jsonify({'error': 'Authentication required'}), 401
                return redirect('/login.html')
            if user.get('role') != 'admin':
                return jsonify({'error': 'Admin access required'}), 403
            return view_func(*args, **kwargs)
        return wrapped_view

    def require_admin_api():
        """Return a 403 response if the current user is not an admin."""
        user = get_current_user()
        if not user or user.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return None

    reports_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'reports'))
    os.makedirs(reports_dir, exist_ok=True)

    def build_report_content(mode: str) -> str:
        """Build a human-readable incident report from current stored data."""
        generated_at = datetime.now()
        stats = db.get_dashboard_stats(mode=mode)
        attacks = db.get_attacks(mode=mode, limit=25)
        blocked_ips = db.get_blocked_ips(active_only=True, limit=25, mode=mode)
        honeypot_sessions = db.get_honeypot_sessions(limit=25, mode=mode)
        incidents = db.get_incidents(limit=25)
        mutations = db.get_mutations(limit=50)

        if mode == 'demo':
            mutations = [
                mutation for mutation in mutations
                if (mutation.get('reason') or '').lower().find('demo') != -1
            ]
        elif mode == 'real':
            mutations = [
                mutation for mutation in mutations
                if 'demo' not in (mutation.get('reason') or '').lower()
            ]

        attacks = list(reversed(attacks))
        blocked_ips = list(reversed(blocked_ips))
        honeypot_sessions = list(reversed(honeypot_sessions))
        incidents = list(reversed(incidents))
        mutations = list(reversed(mutations[:25]))

        lines = [
            '# AegisMTD Incident Report',
            '',
            f'- Generated: {generated_at.strftime("%Y-%m-%d %H:%M:%S")}',
            f'- Mode: {mode.upper()}',
            f'- Platform: {Config.PLATFORM_NAME}',
            f'- Version: {Config.VERSION}',
            '',
            '## Executive Summary',
            '',
            f'- Total detected attacks: {stats.get("total_attacks", 0)}',
            f'- Active blocked IPs: {stats.get("blocked_ips", 0)}',
            f'- Honeypot hits: {stats.get("honeypot_sessions", 0)}',
            f'- Service mutations: {stats.get("mutations", 0)}',
            f'- Open incidents: {stats.get("open_incidents", 0)}',
            '',
            '## Attack Type Distribution',
            ''
        ]

        attack_types = stats.get('attack_types', {}) or {}
        if attack_types:
            for attack_type, count in sorted(attack_types.items(), key=lambda item: item[1], reverse=True):
                lines.append(f'- {attack_type}: {count}')
        else:
            lines.append('- No attack data available')

        lines.extend([
            '',
            '## Top Attackers',
            ''
        ])

        top_attackers = stats.get('top_attackers', []) or []
        if top_attackers:
            for attacker in top_attackers[:10]:
                lines.append(f'- {attacker["ip"]}: {attacker["count"]} attacks')
        else:
            lines.append('- No attacker activity recorded')

        lines.extend([
            '',
            '## Recent Attacks',
            ''
        ])

        if attacks:
            for attack in attacks:
                location_parts = [attack.get('geo_city'), attack.get('geo_country')]
                location = ', '.join(part for part in location_parts if part) or 'Unknown location'
                lines.append(
                    f'- [{attack.get("created_at")}] {attack.get("source_ip")} -> '
                    f'{attack.get("attack_type")} | severity={attack.get("severity")} | '
                    f'risk={attack.get("risk_score")} | location={location}'
                )
                if attack.get('evidence'):
                    lines.append(f'  Evidence: {attack.get("evidence")}')
        else:
            lines.append('- No attacks recorded for this mode')

        lines.extend([
            '',
            '## Blocked IP Addresses',
            ''
        ])

        if blocked_ips:
            for blocked in blocked_ips:
                lines.append(
                    f'- [{blocked.get("blocked_at")}] {blocked.get("ip")} | '
                    f'{blocked.get("block_type")} | {blocked.get("reason")}'
                )
        else:
            lines.append('- No blocked IPs recorded')

        lines.extend([
            '',
            '## Honeypot Sessions',
            ''
        ])

        if honeypot_sessions:
            for session_data in honeypot_sessions:
                lines.append(
                    f'- [{session_data.get("last_seen")}] {session_data.get("source_ip")} | '
                    f'{session_data.get("session_type")} | interactions={session_data.get("interaction_count")}'
                )
        else:
            lines.append('- No honeypot sessions recorded')

        lines.extend([
            '',
            '## Service Mutations',
            ''
        ])

        if mutations:
            for mutation in mutations:
                lines.append(
                    f'- [{mutation.get("applied_at")}] {mutation.get("mutation_type")} | '
                    f'{mutation.get("previous_value")} -> {mutation.get("new_value")} | '
                    f'{mutation.get("reason") or "No reason recorded"}'
                )
        else:
            lines.append('- No service mutations recorded')

        lines.extend([
            '',
            '## Incidents',
            ''
        ])

        if incidents:
            for incident in incidents:
                lines.append(
                    f'- [{incident.get("created_at")}] {incident.get("title")} | '
                    f'{incident.get("severity")} | status={incident.get("status")} | '
                    f'source={incident.get("source_ip")}'
                )
        else:
            lines.append('- No incidents recorded')

        return '\n'.join(lines) + '\n'

    def list_saved_reports():
        """Return report metadata sorted by newest first."""
        saved_reports = []
        for filename in os.listdir(reports_dir):
            filepath = os.path.join(reports_dir, filename)
            if not os.path.isfile(filepath):
                continue

            stat_info = os.stat(filepath)
            mode_guess = 'unknown'
            if '_demo_' in filename:
                mode_guess = 'demo'
            elif '_real_' in filename:
                mode_guess = 'real'

            saved_reports.append({
                'filename': filename,
                'mode': mode_guess,
                'size_bytes': stat_info.st_size,
                'created_at': datetime.fromtimestamp(stat_info.st_mtime).isoformat(),
                'download_url': f'/api/report/download/{filename}'
            })

        saved_reports.sort(key=lambda item: item['created_at'], reverse=True)
        return saved_reports
    
    # Initialize core components
    print("=" * 60)
    print(f"AegisMTD {Config.PLATFORM_TITLE}")
    print(f"Version: {Config.VERSION}")
    print("=" * 60)
    
    # Database
    db = Database()
    app.db = db
    print("Database initialized")
    db.clear_demo_data()
    print("Demo data cleared for clean startup")
    
    # Mode Controller
    mode_controller = ModeController(db)
    app.mode_controller = mode_controller
    print("Mode Controller initialized")
    
    # GeoIP Service
    geoip_service = GeoIPService()
    app.geoip_service = geoip_service
    print("GeoIP Service initialized")
    
    # Detection Engine
    detection_engine = DetectionEngine()
    app.detection_engine = detection_engine
    print("Detection Engine initialized")
    
    # Threat Classifier
    threat_classifier = ThreatClassifier()
    app.threat_classifier = threat_classifier
    print("Threat Classifier initialized")
    
    # Risk Engine
    risk_engine = RiskEngine()
    app.risk_engine = risk_engine
    print("Risk Engine initialized")
    
    # Deception Controller
    deception_controller = DeceptionController(db)
    app.deception_controller = deception_controller
    print("Deception Controller initialized")
    
    # Incident Manager
    incident_manager = IncidentManager(db)
    app.incident_manager = incident_manager
    print("Incident Manager initialized")
    
    # Firewall Manager
    firewall_manager = FirewallManager()
    app.firewall_manager = firewall_manager
    print("Firewall Manager initialized")
    
    # Mutation Engine
    mutation_engine = MutationEngine()
    app.mutation_engine = mutation_engine
    print("Mutation Engine initialized")
    
    # Web Honeypot
    web_honeypot = WebHoneypot(deception_controller=deception_controller, database=db)
    app.web_honeypot = web_honeypot
    print("Web Honeypot initialized")
    
    # Response Orchestrator (depends on other components)
    response_orchestrator = ResponseOrchestrator(
        firewall_manager=firewall_manager,
        deception_controller=deception_controller,
        incident_manager=incident_manager
    )
    app.response_orchestrator = response_orchestrator
    print("Response Orchestrator initialized")
    
    # Event Pipeline
    event_pipeline = EventPipeline(db, mode_controller)
    event_pipeline.set_components(
        geoip_service=geoip_service,
        detector=detection_engine,
        classifier=threat_classifier,
        risk_engine=risk_engine,
        response_orchestrator=response_orchestrator
    )
    app.event_pipeline = event_pipeline
    print("Event Pipeline initialized")
    
    # Demo Attack Simulator
    demo_simulator = DemoAttackSimulator(event_pipeline, mode_controller)
    app.demo_simulator = demo_simulator
    print("Demo Attack Simulator initialized")
    
    # Register blueprints
    app.register_blueprint(mode_bp, url_prefix='/api/mode')
    app.register_blueprint(dashboard_bp, url_prefix='/api')
    app.register_blueprint(attack_bp, url_prefix='/api/attacks')
    app.register_blueprint(firewall_bp, url_prefix='/api/firewall')
    app.register_blueprint(incident_bp, url_prefix='/api/incidents')
    
    # Register honeypot routes
    web_honeypot.register_routes(app)
    print("Honeypot routes registered")

    @app.before_request
    def attach_client_ip():
        """Expose the resolved client IP to the rest of the request lifecycle."""
        request.environ['aegis.client_ip'] = get_client_ip()
    
    # Request inspection middleware for real mode
    @app.before_request
    def inspect_request():
        """Inspect incoming requests for suspicious activity in real mode"""
        # Skip API requests, static files, and honeypot routes
        static_extensions = (
            '.css', '.js', '.map', '.png', '.jpg', '.jpeg', '.gif',
            '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot'
        )
        if (request.path.startswith('/api/') or 
            request.path.startswith('/static/') or 
            request.path.startswith('/honeypot/') or
            request.path.startswith('/assets/') or
            request.path.endswith(static_extensions) or
            request.path in ['/', '/login', '/login.html', '/enterprise.html', '/settings.html', '/dashboard.html']):
            return
        
        # Only inspect in real mode
        if mode_controller.get_current_mode() != 'real':
            return
        
        source_ip = request.environ.get('aegis.client_ip') or get_client_ip()

        # Never treat local loopback traffic as an attacker.
        if source_ip in ('127.0.0.1', '::1', 'localhost'):
            return
        
        # Check if IP is blocked
        if source_ip != 'unknown':
            blocked_ips = db.get_blocked_ips(active_only=True)
            if any(blocked['ip'] == source_ip for blocked in blocked_ips):
                return jsonify({'error': 'Access denied', 'reason': 'IP blocked'}), 403
        
        user_agent = request.headers.get('User-Agent', '')
        path = request.path
        method = request.method
        query_string = request.query_string.decode('utf-8', errors='ignore')
        
        # Enhanced suspicious patterns detection
        suspicious_patterns = [
            r'\.env', r'config\.php', r'wp-config\.php', r'phpmyadmin',
            r'/admin', r'/login', r'/backup', r'/\.git', r'/\.svn',
            r'union.*select', r'drop.*table', r'<script>', r'javascript:',
            r'\.\./', r'\.\.\\', r'%2e%2e', r'%2e%2e%2f',
            r'cmd=', r'exec\(', r'system\(', r'passthru\(',
            r'/etc/passwd', r'/etc/shadow', r'boot\.ini'
        ]
        
        is_suspicious = False
        evidence = []
        severity = 'MEDIUM'
        
        # Check path for suspicious patterns
        for pattern in suspicious_patterns:
            if re.search(pattern, path, re.IGNORECASE):
                is_suspicious = True
                evidence.append(f"Suspicious path pattern: {pattern}")
                if pattern in [r'union.*select', r'drop.*table', r'cmd=', r'exec\(']:
                    severity = 'HIGH'
                break
        
        # Check user agent for attack tools
        suspicious_uas = ['sqlmap', 'nmap', 'nikto', 'dirbuster', 'gobuster', 'masscan', 'nessus', 'burp']
        for ua in suspicious_uas:
            if ua.lower() in user_agent.lower():
                is_suspicious = True
                evidence.append(f"Attack tool detected: {ua}")
                severity = 'HIGH'
                break
        
        # Check for SQL injection in query params
        for key, values in request.args.lists():
            for value in values:
                if re.search(r'union.*select|drop.*table|or.*1=1|\'.*or.*\'|\".*or.*\"', value, re.IGNORECASE):
                    is_suspicious = True
                    evidence.append(f"SQL injection in {key}: {value[:50]}")
                    severity = 'HIGH'
                    break
        
        # Check for XSS attempts
        if re.search(r'<script|javascript:|onload=|onerror=', query_string, re.IGNORECASE):
            is_suspicious = True
            evidence.append("XSS attempt detected")
            severity = 'HIGH'
        
        if is_suspicious:
            # Log the real attack
            event_data = {
                'mode': 'real',
                'source_ip': source_ip,
                'source_port': 0,
                'destination': request.host,
                'event_type': 'web_attack',
                'attack_type': 'web_attack',
                'severity': severity,
                'evidence': '; '.join(evidence),
                'user_agent': user_agent,
                'path': path,
                'method': method,
                'query_string': query_string,
                'timestamp': datetime.now().isoformat(),
                'source': 'real'
            }
            
            # Process through event pipeline
            try:
                result = event_pipeline.ingest_event(event_data)
                print(f"🚨 REAL ATTACK DETECTED from {source_ip}: {path}")
                
                # Auto-block high severity attacks
                if severity == 'HIGH':
                    db.block_ip(source_ip, f"Real attack detected: {evidence[0]}", 'temporary')
                    print(f"🚫 BLOCKED IP: {source_ip}")

                # Trigger a real mutation when the attacker crosses a repeated-attack threshold.
                real_attack_count = db.count_attacks_by_ip(source_ip, mode='real')
                if real_attack_count >= 3 and real_attack_count % 3 == 0:
                    new_port = mutation_engine.mutate_service_port('web')
                    if new_port:
                        db.log_mutation(
                            mutation_type='real_service_port_rotation',
                            previous_value='web:8080',
                            new_value=f'web:{new_port}',
                            reason=f'Real attack threshold crossed by {source_ip} after {real_attack_count} attacks'
                        )
                        print(f"🔄 REAL MODE MUTATION TRIGGERED for {source_ip}: web -> {new_port}")
                    
            except Exception as e:
                print(f"Error processing real attack: {e}")
            
            # Return 403 for blocked attacks
            if severity == 'HIGH':
                return jsonify({
                    'error': 'Access denied', 
                    'reason': 'Suspicious activity detected',
                    'blocked': True
                }), 403
            
            # Divert medium severity to honeypot
            honeypot_path = f"/honeypot{path}"
            return redirect(honeypot_path, code=302)

    @app.before_request
    def enforce_authentication():
        """Protect dashboard pages and APIs behind login."""
        public_paths = {
            '/', '/login', '/login.html', '/api/health', '/api/auth/login', '/api/auth/logout'
        }
        public_prefixes = ('/assets/',)
        public_extensions = (
            '.css', '.js', '.map', '.png', '.jpg', '.jpeg', '.gif',
            '.svg', '.ico', '.woff', '.woff2', '.ttf', '.eot'
        )

        if (
            request.path in public_paths or
            request.path.startswith(public_prefixes) or
            request.path.endswith(public_extensions)
        ):
            return None

        if request.path.startswith('/api/auth/me'):
            if not is_authenticated():
                return jsonify({'authenticated': False}), 401
            return None

        if not is_authenticated():
            if wants_json_response():
                return jsonify({'error': 'Authentication required'}), 401
            return redirect('/login.html')

        return None
    
    # Additional API endpoints for frontend compatibility
    @app.route('/api/dashboard/summary')
    def get_dashboard_summary():
        """STRICT MODE AWARE dashboard summary"""
        try:
            current_mode = mode_controller.get_current_mode()
            
            # STRICT MODE FILTERING
            if current_mode == 'demo':
                stats = db.get_dashboard_stats(mode='demo')
            else:
                # Real mode: ONLY real and honeypot data, NO demo data
                real_stats = db.get_dashboard_stats(mode='real')
                honeypot_stats = db.get_dashboard_stats(mode='honeypot')
                stats = {
                    'total_attacks': real_stats.get('total_attacks', 0) + honeypot_stats.get('total_attacks', 0),
                    'blocked_ips': real_stats.get('blocked_ips', 0),
                    'honeypot_sessions': honeypot_stats.get('honeypot_sessions', 0),
                    'mutations': real_stats.get('mutations', 0),
                    'top_attackers': real_stats.get('top_attackers', [])
                }
            
            return jsonify({
                'platform': Config.PLATFORM_NAME,
                'mode': current_mode,
                'active_threats': stats.get('total_attacks', 0),
                'blocked_ips': stats.get('blocked_ips', 0),
                'mutations': stats.get('mutations', 0),
                'honeypot_hits': stats.get('honeypot_sessions', 0),
                'risk_score': min(stats.get('total_attacks', 0) * 2, 100) if stats.get('total_attacks', 0) > 0 else 0,
                'threat_level': 'HIGH' if stats.get('total_attacks', 0) > 50 else 'MEDIUM' if stats.get('total_attacks', 0) > 20 else 'LOW',
                'timestamp': datetime.now().isoformat(),
                'data_source': 'demo_pipeline' if current_mode == 'demo' else 'real_pipeline'
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/mode/current')
    def get_current_mode():
        """Get current mode"""
        try:
            mode = mode_controller.get_current_mode()
            mode_info = mode_controller.get_mode_info()
            return jsonify({
                'current_mode': mode,
                'mode_info': mode_info,
                'timestamp': datetime.now().isoformat()
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/status')
    def get_status():
        """Get overall platform status"""
        try:
            current_mode = mode_controller.get_current_mode()
            mode_info = mode_controller.get_mode_info()
            stats = mode_controller.get_mode_statistics()
            
            return jsonify({
                'platform': Config.PLATFORM_NAME,
                'version': Config.VERSION,
                'status': 'operational',
                'mode': current_mode,
                'mode_info': mode_info,
                'active_threats': stats.get('total_attacks', 0),
                'blocked_ips': stats.get('blocked_ips', 0),
                'mutations': stats.get('mutations', 0),
                'active_containers': 4,
                'honeypot_hits': stats.get('honeypot_sessions', 0),
                'risk_score': min(stats.get('total_attacks', 0) * 2, 100),
                'threat_level': 'HIGH' if stats.get('total_attacks', 0) > 50 else 'MEDIUM' if stats.get('total_attacks', 0) > 20 else 'LOW',
                'timestamp': datetime.now().isoformat(),
                'components': {
                    'database': True,
                    'event_pipeline': event_pipeline.running,
                    'demo_simulator': demo_simulator.running,
                    'geoip_service': True
                }
            })
        except Exception as e:
            return jsonify({
                'status': 'error',
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            }), 500

    @app.route('/api/attack-trend')
    def get_attack_trend():
        """Get attack trend data with STRICT mode filtering"""
        try:
            current_mode = mode_controller.get_current_mode()
            
            if current_mode == 'real':
                # REAL MODE: Only real attacks
                attacks = db.get_attacks(mode='real', limit=1000)
                
                if len(attacks) == 0:
                    # NO REAL ATTACKS = FLAT LINE
                    hours = []
                    for i in range(24):
                        hour = (datetime.now() - timedelta(hours=23-i)).strftime('%H:00')
                        hours.append(hour)
                    
                    return jsonify({
                        'labels': hours,
                        'data': [0] * 24  # All zeros - no fake data
                    })
                
                # Calculate real trend from real attacks only
                hours = []
                data = [0] * 24
                
                for i in range(24):
                    hour = (datetime.now() - timedelta(hours=23-i)).strftime('%H:00')
                    hours.append(hour)
                    
                    # Count real attacks in this hour
                    hour_start = datetime.now() - timedelta(hours=23-i)
                    hour_end = hour_start + timedelta(hours=1)
                    
                    hour_attacks = [a for a in attacks if 
                                  hour_start <= datetime.fromisoformat(a['created_at'].replace('Z', '+00:00')) < hour_end]
                    data[i] = len(hour_attacks)
                
                return jsonify({
                    'labels': hours,
                    'data': data
                })
            else:
                # DEMO MODE: Use existing demo data
                hours = []
                data = []
                for i in range(24):
                    hour = (datetime.now() - timedelta(hours=23-i)).strftime('%H:00')
                    hours.append(hour)
                    # Mock data based on current stats
                    stats = mode_controller.get_mode_statistics()
                    base_attacks = stats.get('total_attacks', 0)
                    # Simulate hourly variation
                    hourly_attacks = max(0, base_attacks // 24 + (i % 3) - 1)
                    data.append(hourly_attacks)
                
                return jsonify({
                    'labels': hours,
                    'data': data
                })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/attack-types')
    def get_attack_types():
        """Get attack type distribution with STRICT mode filtering"""
        try:
            current_mode = mode_controller.get_current_mode()
            
            if current_mode == 'real':
                # REAL MODE: Only real attack types
                attacks = db.get_attacks(mode='real', limit=1000)
                
                if len(attacks) == 0:
                    # NO REAL ATTACKS = EMPTY CHART
                    return jsonify({'labels': [], 'data': []})
                
                # Count real attack types
                type_counts = {}
                for attack in attacks:
                    attack_type = attack['attack_type']
                    type_counts[attack_type] = type_counts.get(attack_type, 0) + 1
                
                return jsonify({
                    'labels': list(type_counts.keys()),
                    'data': list(type_counts.values())
                })
            else:
                # DEMO MODE: Use existing logic
                stats = mode_controller.get_mode_statistics()
                total_attacks = stats.get('total_attacks', 0)
                
                if total_attacks == 0:
                    return jsonify({'labels': [], 'data': []})
                
                # Mock distribution
                return jsonify({
                    'labels': ['Brute Force', 'Port Scan', 'Web Attack', 'Honeypot'],
                    'data': [total_attacks // 4, total_attacks // 3, total_attacks // 5, total_attacks // 6]
                })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/recent-activity')
    def get_recent_activity():
        """Get recent activity"""
        try:
            current_mode = mode_controller.get_current_mode()
            
            if current_mode == 'demo':
                attacks = db.get_attacks(mode='demo', limit=50)
            else:
                attacks = db.get_attacks(mode='real', limit=50)
            
            activity = []
            for attack in attacks:
                activity.append({
                    'type': 'attack',
                    'message': f"{attack['attack_type'].replace('_', ' ').title()} from {attack['source_ip']}",
                    'severity': attack.get('severity', 'MEDIUM'),
                    'timestamp': attack['created_at']
                })
            
            return jsonify(activity[:20])
        except Exception as e:
            return jsonify([])
    
    @app.route('/api/threat-globe')
    def get_threat_globe():
        """Get globe threat data with STRICT mode filtering"""
        try:
            current_mode = mode_controller.get_current_mode()
            
            if current_mode == 'real':
                # REAL MODE: Only real attacks
                attacks = db.get_attacks(mode='real', limit=200)
                
                if len(attacks) == 0:
                    # NO REAL ATTACKS = EMPTY GLOBE
                    return jsonify([])
                
                # Only show real attack markers
                globe_data = geoip_service.get_globe_data(attacks)
                return jsonify(globe_data)
            else:
                # DEMO MODE: Show demo attacks
                attacks = db.get_attacks(mode='demo', limit=200)
                globe_data = geoip_service.get_globe_data(attacks)
                return jsonify(globe_data)
        except Exception as e:
            return jsonify([])
    
    @app.route('/api/containers')
    def get_containers():
        """Get container status"""
        return jsonify([
            {'name': 'aegis-backend', 'status': 'running', 'port': 5000, 'type': 'API', 'id': 'abc123'},
            {'name': 'aegis-frontend', 'status': 'running', 'port': 80, 'type': 'Web', 'id': 'def456'},
            {'name': 'honeypot-ssh', 'status': 'running', 'port': 2222, 'type': 'Honeypot', 'id': 'ghi789'},
            {'name': 'honeypot-web', 'status': 'running', 'port': 8080, 'type': 'Honeypot', 'id': 'jkl012'}
        ])
    
    @app.route('/api/container-stats')
    def get_container_stats():
        """Get container statistics"""
        return jsonify([
            {'Name': 'aegis-backend', 'CPUPerc': '15.2%', 'MemPerc': '8.5%', 'NetIO': '1.2MB / 850KB'},
            {'Name': 'aegis-frontend', 'CPUPerc': '5.1%', 'MemPerc': '4.2%', 'NetIO': '450KB / 320KB'},
            {'Name': 'honeypot-ssh', 'CPUPerc': '2.3%', 'MemPerc': '2.1%', 'NetIO': '120KB / 80KB'},
            {'Name': 'honeypot-web', 'CPUPerc': '3.7%', 'MemPerc': '3.8%', 'NetIO': '200KB / 150KB'}
        ])
    
    @app.route('/api/blocked-ips')
    @app.route('/api/firewall/blocked')
    def get_blocked_ips():
        """Get blocked IPs with STRICT mode filtering"""
        try:
            current_mode = mode_controller.get_current_mode()
            blocked_ips = db.get_blocked_ips(active_only=True, mode=current_mode)
            return jsonify(blocked_ips)
        except Exception as e:
            print(f"Error getting blocked IPs: {e}")
            return jsonify([])
    
    @app.route('/api/firewall-rules')
    def get_firewall_rules():
        """Get firewall rules"""
        try:
            current_mode = mode_controller.get_current_mode()
            blocked_ips = db.get_blocked_ips(active_only=True, mode=current_mode)
            rules = []
            for ip_data in blocked_ips:
                rules.append({
                    'ip': ip_data['ip'],
                    'action': 'BLOCK',
                    'reason': ip_data['reason'],
                    'timestamp': ip_data['blocked_at']
                })
            return jsonify(rules)
        except Exception as e:
            return jsonify([])
    
    @app.route('/api/threat-intel')
    def get_threat_intel():
        """Get threat intelligence"""
        try:
            current_mode = mode_controller.get_current_mode()
            mode_filter = 'demo' if current_mode == 'demo' else 'real'
            stats = db.get_dashboard_stats(mode_filter)
            return jsonify({
                'top_threats': stats.get('top_attackers', []),
                'total_threats': stats.get('total_attacks', 0)
            })
        except Exception as e:
            return jsonify({'top_threats': [], 'total_threats': 0})
    
    @app.route('/api/attack-timeline')
    def get_attack_timeline():
        """Get attack timeline"""
        try:
            current_mode = mode_controller.get_current_mode()
            
            if current_mode == 'demo':
                attacks = db.get_attacks(mode='demo', limit=100)
            else:
                attacks = db.get_attacks(mode='real', limit=100)
            
            timeline = []
            for attack in attacks:
                timeline.append({
                    'ip': attack['source_ip'],
                    'attack_type': attack['attack_type'].replace('_', ' ').title(),
                    'status': 'blocked',
                    'timestamp': attack['created_at']
                })
            
            return jsonify(timeline)
        except Exception as e:
            return jsonify([])
    
    @app.route('/api/mutations')
    def get_mutations():
        """Get mutation history"""
        try:
            mutations = db.get_mutations(limit=20)
            return jsonify(mutations)
        except Exception as e:
            return jsonify([])
    
    @app.route('/api/honeypot/sessions')
    @app.route('/api/dashboard/honeypot-sessions')
    def get_honeypot_sessions():
        """Get honeypot sessions"""
        try:
            current_mode = mode_controller.get_current_mode()
            sessions = db.get_honeypot_sessions(limit=20, mode=current_mode)
            return jsonify(sessions)
        except Exception as e:
            return jsonify([])
    
    @app.route('/api/reports')
    def get_reports():
        """List generated report files"""
        try:
            return jsonify({
                'reports': list_saved_reports()
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/config')
    def get_config():
        """Get configuration"""
        return jsonify({
            'adaptive_mode': True,
            'auto_mutation': True
        })
    
    @app.route('/api/config/toggle/<setting>', methods=['POST'])
    def toggle_config(setting):
        """Toggle configuration setting"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        # Mock toggle - in real implementation would update config
        return jsonify({'setting': setting, 'value': True})
    
    @app.route('/api/report/generate', methods=['POST'])
    def generate_report():
        """Generate and save an incident report for the current mode."""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            current_mode = mode_controller.get_current_mode()
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f'aegis_incident_report_{current_mode}_{timestamp}.md'
            filepath = os.path.join(reports_dir, filename)

            content = build_report_content(current_mode)
            with open(filepath, 'w', encoding='utf-8') as report_file:
                report_file.write(content)

            return jsonify({
                'success': True,
                'filename': filename,
                'mode': current_mode,
                'download_url': f'/api/report/download/{filename}',
                'message': 'Report generated successfully'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500

    @app.route('/api/report/download/<path:filename>', methods=['GET'])
    def download_report(filename):
        """Download a generated incident report."""
        try:
            safe_name = os.path.basename(filename)
            file_path = os.path.join(reports_dir, safe_name)
            if not os.path.isfile(file_path):
                return jsonify({'error': 'Report not found'}), 404

            return send_from_directory(reports_dir, safe_name, as_attachment=True)
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/report/delete/<path:filename>', methods=['DELETE'])
    @app.route('/api/report/delete', methods=['POST'])
    def delete_report(filename=None):
        """Delete a generated incident report."""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            if filename is None:
                data = request.get_json() or {}
                filename = data.get('filename')

            if not filename:
                return jsonify({'success': False, 'error': 'Filename is required'}), 400

            safe_name = os.path.basename(filename)
            file_path = os.path.join(reports_dir, safe_name)
            if not os.path.isfile(file_path):
                return jsonify({'success': False, 'error': 'Report not found'}), 404

            os.remove(file_path)
            return jsonify({
                'success': True,
                'filename': safe_name,
                'message': 'Report deleted successfully'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/test/generate-attacks', methods=['POST'])
    def generate_test_attacks():
        """Generate test attack data"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            current_mode = mode_controller.get_current_mode()
            
            if current_mode == 'demo':
                count = demo_simulator.generate_burst_attacks(10)
                return jsonify({
                    'success': True,
                    'count': count,
                    'message': f'Generated {count} demo attacks'
                })
            elif current_mode == 'real':
                # Generate real mode test attacks
                from real_mode_generator import RealModeDataGenerator
                generator = RealModeDataGenerator(db)
                
                # Generate multiple test attacks
                attack_ids = []
                test_ips = ['45.142.212.61', '103.253.145.28', '185.220.101.32']
                for ip in test_ips:
                    attack_id = generator.simulate_live_attack(ip)
                    attack_ids.append(attack_id)
                
                return jsonify({
                    'success': True,
                    'count': len(attack_ids),
                    'attack_ids': attack_ids,
                    'message': f'Generated {len(attack_ids)} real mode test attacks'
                })
            else:
                return jsonify({
                    'success': False,
                    'message': 'Unknown mode for test data generation'
                })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    @app.route('/api/demo/initialize', methods=['POST'])
    def initialize_demo():
        """Initialize demo mode with sample data"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            # Switch to demo mode if not already
            mode_controller.set_mode('demo')

            # Add one fixed demo batch on each click instead of auto-resetting.
            attacks = demo_simulator.generate_burst_attacks(200)

            current_demo_blocked_ips = {
                record['ip'] for record in db.get_blocked_ips(active_only=True, limit=10000, mode='demo')
            }
            current_demo_blocks = len(current_demo_blocked_ips)
            next_demo_ip = next(
                (ip for ip in demo_simulator.demo_ips if ip not in current_demo_blocked_ips),
                demo_simulator.demo_ips[current_demo_blocks % len(demo_simulator.demo_ips)]
            )
            db.block_ip(
                next_demo_ip,
                f'Demo batch block threshold reached #{current_demo_blocks + 1}',
                'temporary'
            )
            blocked_ips = 1
            honeypot_hits = demo_simulator.generate_honeypot_sessions(2)

            conn = db.get_connection()
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO mutations (mutation_type, previous_value, new_value, reason)
                VALUES (?, ?, ?, ?)
            ''', (
                'service_port_rotation',
                f'web:{8080 + current_demo_blocks}',
                f'web:{8443 + current_demo_blocks}',
                f'Demo service mutation batch #{current_demo_blocks + 1}'
            ))
            conn.commit()
            conn.close()

            totals = db.get_dashboard_stats(mode='demo')
            
            return jsonify({
                'success': True,
                'attacks_added': attacks,
                'blocked_ips_added': blocked_ips,
                'honeypot_hits_added': honeypot_hits,
                'mutations_added': 1,
                'totals': {
                    'attacks': totals.get('total_attacks', 0),
                    'blocked_ips': totals.get('blocked_ips', 0),
                    'honeypot_hits': totals.get('honeypot_sessions', 0),
                    'mutations': totals.get('mutations', 0)
                },
                'message': 'Demo batch added successfully'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    @app.route('/api/demo/start', methods=['POST'])
    def start_demo():
        """Start demo attack simulation"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            if mode_controller.get_current_mode() != 'demo':
                return jsonify({
                    'success': False,
                    'message': 'Must be in demo mode to start simulation'
                })
            
            demo_simulator.start()
            return jsonify({
                'success': True,
                'message': 'Demo simulation started'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    @app.route('/api/demo/stop', methods=['POST'])
    def stop_demo():
        """Stop demo attack simulation"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            demo_simulator.stop()
            return jsonify({
                'success': True,
                'message': 'Demo simulation stopped'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    @app.route('/api/events/ingest', methods=['POST'])
    def ingest_event():
        """Ingest security event for processing"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            event_data = request.get_json()
            if not event_data:
                return jsonify({'error': 'No event data provided'}), 400
            
            # Process event through unified pipeline
            result = event_pipeline.ingest_event(event_data)
            
            if not result.get('success'):
                return jsonify({'success': False, 'error': result.get('error', 'Processing failed')}), 400
            
            return jsonify({
                'success': True,
                'event_id': result.get('event_id'),
                'mode': result.get('mode'),
                'risk_score': result.get('risk_score'),
                'message': 'Event processed successfully'
            })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)}), 500
    
    @app.route('/api/settings', methods=['GET'])
    def get_settings():
        """Get platform settings"""
        try:
            db = current_app.db
            settings = db.get_settings()
            
            return jsonify(settings)
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/demo/clear', methods=['POST'])
    def clear_demo_data():
        """Clear all demo data completely"""
        try:
            if mode_controller.get_current_mode() == 'real':
                # Clear demo data when switching to real mode
                success = db.clear_demo_data()
                
                if success:
                    return jsonify({
                        'success': True,
                        'message': 'Demo data cleared - Real mode is now clean'
                    })
                else:
                    return jsonify({
                        'success': False,
                        'message': 'Failed to clear demo data'
                    })
            else:
                return jsonify({
                    'success': False,
                    'message': 'Demo data clearing only available when switching to real mode'
                })
        except Exception as e:
            return jsonify({'success': False, 'error': str(e)})
    
    @app.route('/api/settings', methods=['POST'])
    def update_settings():
        """Update platform settings with fast mode switching"""
        admin_check = require_admin_api()
        if admin_check:
            return admin_check
        try:
            data = request.get_json()
            if not data:
                return jsonify({'error': 'Settings data required'}), 400
            
            # Handle mode change with immediate effect
            mode_changed = False
            if 'current_mode' in data:
                old_mode = mode_controller.get_current_mode()
                new_mode = data['current_mode']
                if old_mode != new_mode:
                    result = mode_controller.switch_mode(new_mode)
                    if result['success']:
                        mode_changed = True
                        print(f"🔄 Mode switched: {old_mode} -> {new_mode}")
                        
                        # Generate initial data for real mode
                        if new_mode == 'real':
                            try:
                                # First clear all demo data
                                print("🧹 Clearing demo data for real mode...")
                                db.clear_demo_data()
                                
                                # Then generate real mode data
                                print("Real mode starts empty until a real attack is detected")
                                print("✅ Real mode data generated")
                            except Exception as e:
                                print(f"Warning: Could not generate real mode data: {e}")
                    else:
                        return jsonify({'error': result.get('error', 'Failed to switch mode')}), 400
            
            # Update other settings in database
            success = db.update_settings(**data)
            
            if success:
                return jsonify({
                    'success': True,
                    'mode_changed': mode_changed,
                    'current_mode': mode_controller.get_current_mode(),
                    'message': f'Settings updated successfully{" - Mode switched to " + data.get("current_mode", "").upper() if mode_changed else ""}',
                    'timestamp': datetime.now().isoformat()
                })
            else:
                return jsonify({'error': 'Failed to update settings'}), 500
                
        except Exception as e:
            print(f"Settings update error: {e}")
            return jsonify({'error': str(e)}), 500

    @app.route('/api/auth/login', methods=['POST'])
    def auth_login():
        """Authenticate a user and create a session."""
        try:
            data = request.get_json() or {}
            identity = (data.get('identity') or '').strip()
            password = data.get('password') or ''

            if not identity or not password:
                return jsonify({'error': 'Username/email and password are required'}), 400

            user = db.verify_user_credentials(identity, password)
            if not user:
                return jsonify({'error': 'Invalid credentials'}), 401

            session.clear()
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            session.permanent = True

            return jsonify({
                'success': True,
                'user': user
            })
        except Exception as e:
            return jsonify({'error': str(e)}), 500

    @app.route('/api/auth/logout', methods=['POST'])
    def auth_logout():
        """Destroy the active session."""
        session.clear()
        return jsonify({'success': True})

    @app.route('/api/auth/me', methods=['GET'])
    def auth_me():
        """Return authenticated user info."""
        user = get_current_user()
        if not user:
            return jsonify({'authenticated': False}), 401

        return jsonify({
            'authenticated': True,
            'user': user
        })
    
    # Main routes
    @app.route('/login')
    @app.route('/login.html')
    def login_page():
        """Serve login page."""
        if is_authenticated():
            return redirect('/enterprise.html')
        response = send_from_directory('../frontend', 'login.html')
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        return response

    @app.route('/')
    def index():
        """Serve dashboard only for authenticated users."""
        if not is_authenticated():
            return redirect('/login.html')
        response = send_from_directory('../frontend', 'enterprise.html')
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        return response
    
    @app.route('/dashboard.html')
    def dashboard():
        """Redirect legacy dashboard to enterprise dashboard"""
        if not is_authenticated():
            return redirect('/login.html')
        return redirect('/enterprise.html')

    @app.route('/enterprise.html')
    def enterprise():
        """Serve enterprise dashboard"""
        if not is_authenticated():
            return redirect('/login.html')
        response = send_from_directory('../frontend', 'enterprise.html')
        response.headers['Cache-Control'] = 'no-store, no-cache, must-revalidate, max-age=0'
        return response

    @app.route('/settings')
    def settings():
        """Redirect settings to enterprise dashboard settings view"""
        if not is_authenticated():
            return redirect('/login.html')
        return redirect('/enterprise.html')

    @app.route('/api/health')
    def health_check():
        """Health check endpoint"""
        return jsonify({
            'status': 'healthy',
            'timestamp': datetime.now().isoformat()
        })
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        return jsonify({'error': 'Internal server error'}), 500
    
    return app

def start_background_services(app):
    """Start background services"""
    with app.app_context():
        # Start event pipeline
        app.event_pipeline.start()
        
        # Start demo simulator if in demo mode
        if app.mode_controller.is_demo_mode():
            app.demo_simulator.start()
        
        print("Background services started")

if __name__ == '__main__':
    # Create application
    app = create_app()
    
    # Start background services
    start_background_services(app)
    
    print("=" * 60)
    print(f"Dashboard: http://127.0.0.1:{Config.PORT}")
    print(f"Settings: http://127.0.0.1:{Config.PORT}/settings")
    print(f"API Status: http://127.0.0.1:{Config.PORT}/api/status")
    print("External access: use your server public IP or domain after deployment")
    print("")
    print("DEMO MODE: Realistic attack simulation")
    print("REAL MODE: Live attack detection & deception")
    print("")
    print("Press Ctrl+C to stop the platform")
    print("=" * 60)
    
    try:
        app.run(
            host=Config.HOST,
            port=Config.PORT,
            debug=Config.DEBUG,
            threaded=True
        )
    except KeyboardInterrupt:
        print("\nShutting down AegisMTD Platform...")
        app.event_pipeline.stop()
        app.demo_simulator.stop()
        print("Platform stopped")
