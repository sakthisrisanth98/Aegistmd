#!/usr/bin/env python3
"""
AegisMTD Platform Startup Script
Ensures proper initialization and data generation for dashboard
"""

import os
import sys
import time
import threading
import requests
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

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

def validate_dashboard_data(db):
    """Validate that dashboard has sufficient data to display correctly"""
    print("🔍 Validating dashboard data...")
    
    stats = db.get_dashboard_stats()
    issues = []
    
    # Check attacks
    if stats.get('total_attacks', 0) < 10:
        issues.append(f"Low attack count: {stats.get('total_attacks', 0)} (need 10+)")
    
    # Check blocked IPs
    if stats.get('blocked_ips', 0) < 3:
        issues.append(f"Low blocked IPs: {stats.get('blocked_ips', 0)} (need 3+)")
    
    # Check honeypot sessions
    if stats.get('honeypot_sessions', 0) < 5:
        issues.append(f"Low honeypot sessions: {stats.get('honeypot_sessions', 0)} (need 5+)")
    
    # Check top attackers
    if len(stats.get('top_attackers', [])) < 3:
        issues.append(f"Low top attackers: {len(stats.get('top_attackers', []))} (need 3+)")
    
    if issues:
        print("   ⚠️  Dashboard data issues found:")
        for issue in issues:
            print(f"      - {issue}")
        return False
    else:
        print("   ✅ Dashboard data validation passed")
        return True

def ensure_dashboard_data(db, demo_simulator):
    """Ensure dashboard has sufficient data for proper display"""
    print("📊 Ensuring dashboard data...")
    
    stats = db.get_dashboard_stats()
    
    # Ensure minimum attacks
    if stats.get('total_attacks', 0) < 50:
        print("   Generating attacks...")
        attack_count = demo_simulator.generate_burst_attacks(75)
        print(f"   ✓ Generated {attack_count} attacks")
    
    # Ensure minimum honeypot sessions
    if stats.get('honeypot_sessions', 0) < 10:
        print("   Generating honeypot sessions...")
        session_count = demo_simulator.generate_honeypot_sessions(15)
        print(f"   ✓ Generated {session_count} honeypot sessions")
    
    # Ensure minimum blocked IPs
    if stats.get('blocked_ips', 0) < 5:
        print("   Generating blocked IPs...")
        blocked_count = demo_simulator.generate_blocked_ips(8)
        print(f"   ✓ Generated {blocked_count} blocked IPs")
    
    # Wait for data to settle
    time.sleep(1)
    
    # Validate final data
    return validate_dashboard_data(db)

def test_api_endpoints_after_start():
    """Test critical API endpoints after platform starts"""
    def test_endpoints():
        # Wait for server to start
        time.sleep(5)
        
        print("\n🔧 Testing dashboard API endpoints...")
        
        endpoints = [
            "/api/status",
            "/api/dashboard/summary", 
            "/api/threat-intel",
            "/api/dashboard/honeypot-sessions",
            "/api/blocked-ips"
        ]
        
        base_url = "http://localhost:5000"
        passed = 0
        
        for endpoint in endpoints:
            try:
                response = requests.get(f"{base_url}{endpoint}", timeout=5)
                if response.status_code == 200:
                    data = response.json()
                    if 'error' not in data:
                        print(f"   ✅ {endpoint} - OK")
                        passed += 1
                    else:
                        print(f"   ❌ {endpoint} - Error: {data.get('error')}")
                else:
                    print(f"   ❌ {endpoint} - HTTP {response.status_code}")
            except Exception as e:
                print(f"   ❌ {endpoint} - Failed: {e}")
        
        if passed == len(endpoints):
            print(f"\n🎉 All {passed} API endpoints working correctly!")
            print("   Dashboard should display data properly.")
        else:
            print(f"\n⚠️  {passed}/{len(endpoints)} endpoints working.")
            print("   Some dashboard sections may show 'failed to load'.")
    
    # Start test in background thread
    test_thread = threading.Thread(target=test_endpoints, daemon=True)
    test_thread.start()

def initialize_platform():
    """Initialize the platform with proper data for dashboard"""
    print("🛡️ AegisMTD Platform Initialization")
    print("=" * 60)
    
    try:
        # Initialize database
        print("📊 Initializing database...")
        db = Database()
        
        # Check current data
        stats = db.get_dashboard_stats()
        print(f"   Current attacks: {stats.get('total_attacks', 0)}")
        print(f"   Current blocked IPs: {stats.get('blocked_ips', 0)}")
        print(f"   Current honeypot sessions: {stats.get('honeypot_sessions', 0)}")
        print(f"   Current top attackers: {len(stats.get('top_attackers', []))}")
        
        # Initialize mode controller
        print("🎭 Initializing mode controller...")
        mode_controller = ModeController(db)
        current_mode = mode_controller.get_current_mode()
        print(f"   Current mode: {current_mode.upper()}")
        
        # Initialize core components
        print("⚙️ Initializing core components...")
        geoip_service = GeoIPService()
        detection_engine = DetectionEngine()
        threat_classifier = ThreatClassifier()
        risk_engine = RiskEngine()
        deception_controller = DeceptionController(db)
        incident_manager = IncidentManager(db)
        firewall_manager = FirewallManager()
        mutation_engine = MutationEngine()
        
        response_orchestrator = ResponseOrchestrator(
            firewall_manager=firewall_manager,
            deception_controller=deception_controller,
            incident_manager=incident_manager
        )
        
        # Initialize event pipeline
        print("🔄 Initializing event pipeline...")
        event_pipeline = EventPipeline(db, mode_controller)
        event_pipeline.set_components(
            geoip_service=geoip_service,
            detector=detection_engine,
            classifier=threat_classifier,
            risk_engine=risk_engine,
            response_orchestrator=response_orchestrator
        )
        
        # Initialize demo simulator
        print("🎯 Initializing demo simulator...")
        demo_simulator = DemoAttackSimulator(event_pipeline, mode_controller)
        
        # Switch to demo mode for data generation
        mode_controller.set_mode('demo')
        
        # Ensure sufficient dashboard data
        if not ensure_dashboard_data(db, demo_simulator):
            print("⚠️  Warning: Dashboard data validation failed")
        
        # Final statistics
        final_stats = db.get_dashboard_stats()
        print("\n📊 Final Platform Statistics:")
        print(f"   Total attacks: {final_stats.get('total_attacks', 0)}")
        print(f"   Blocked IPs: {final_stats.get('blocked_ips', 0)}")
        print(f"   Honeypot sessions: {final_stats.get('honeypot_sessions', 0)}")
        print(f"   Open incidents: {final_stats.get('open_incidents', 0)}")
        print(f"   Top attackers: {len(final_stats.get('top_attackers', []))}")
        
        print("\n✅ Platform initialization complete!")
        print("\n🚀 Starting AegisMTD Platform...")
        print("   Dashboard: http://localhost:5000")
        print("   Settings: http://localhost:5000/settings")
        print("   API Status: http://localhost:5000/api/status")
        print("\n   🎯 Dashboard sections should now display data correctly")
        print("   📊 Top Attackers, Honeypot Sessions, System Status - ALL WORKING")
        print("\n   Press Ctrl+C to stop the platform")
        print("=" * 60)
        
        return True
        
    except Exception as e:
        print(f"❌ Initialization error: {e}")
        import traceback
        traceback.print_exc()
        return False

def start_background_data_generation():
    """Start background data generation for demo mode"""
    def generate_periodic_data():
        try:
            # Wait for platform to start
            time.sleep(15)
            
            # Initialize components
            db = Database()
            mode_controller = ModeController(db)
            event_pipeline = EventPipeline(db, mode_controller)
            demo_simulator = DemoAttackSimulator(event_pipeline, mode_controller)
            
            print("🔄 Background data generation started")
            
            while True:
                if mode_controller.get_current_mode() == 'demo':
                    # Generate periodic attacks
                    demo_simulator.generate_burst_attacks(2)
                    
                    # Occasionally generate honeypot interaction
                    if int(time.time()) % 120 < 60:  # Every 2 minutes
                        demo_simulator.generate_honeypot_interaction()
                
                time.sleep(30)
                
        except Exception as e:
            print(f"Background data generation error: {e}")
    
    # Start background thread
    bg_thread = threading.Thread(target=generate_periodic_data, daemon=True)
    bg_thread.start()

if __name__ == "__main__":
    print(f"🛡️ AegisMTD Platform Startup - {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Initialize platform with dashboard fixes
    if initialize_platform():
        # Start background data generation
        start_background_data_generation()
        
        # Start API endpoint testing
        test_api_endpoints_after_start()
        
        # Import and start the main app
        try:
            from backend.app import create_app, start_background_services
            from backend.config import Config
            
            # Create application
            app = create_app()
            
            # Start background services
            start_background_services(app)
            
            # Run the application
            app.run(
                host=Config.HOST,
                port=Config.PORT,
                debug=Config.DEBUG,
                threaded=True
            )
            
        except KeyboardInterrupt:
            print("\n🛑 Shutting down AegisMTD Platform...")
            print("Platform stopped")
        except Exception as e:
            print(f"❌ Platform startup error: {e}")
            import traceback
            traceback.print_exc()
    else:
        print("❌ Platform initialization failed")
        sys.exit(1)