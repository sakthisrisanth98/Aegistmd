"""
AegisMTD - Complete System Diagnostic
Tests all components and identifies issues
"""

import sys
import os
import traceback

def test_component(name, test_func):
    try:
        result = test_func()
        print(f"[OK] {name}: {result}")
        return True
    except Exception as e:
        print(f"[ERROR] {name}: {str(e)}")
        traceback.print_exc()
        return False

def test_database():
    from database import Database
    db = Database()
    stats = db.get_attack_stats()
    return f"OK - {stats['total_attacks']} attacks, {stats['total_blocked']} blocked IPs"

def test_geoip():
    from geoip_service import GeoIPService
    geoip = GeoIPService()
    result = geoip.lookup('8.8.8.8')
    return f"OK - Located: {result.get('country', 'Unknown')}"

def test_attack_simulator():
    from attack_simulator import AttackSimulator
    from database import Database
    from geoip_service import GeoIPService
    db = Database()
    geoip = GeoIPService()
    simulator = AttackSimulator(db, geoip)
    return "OK - Simulator initialized"

def test_threat_engine():
    from threat_engine import ThreatEngine
    from database import Database
    db = Database()
    engine = ThreatEngine(db)
    level, score = engine.get_threat_level()
    return f"OK - Threat Level: {level}, Risk Score: {score}"

def test_web_detector():
    from web_attack_detector import WebAttackDetector
    from database import Database
    from geoip_service import GeoIPService
    db = Database()
    geoip = GeoIPService()
    detector = WebAttackDetector(db, geoip)
    return "OK - Web detector initialized"

def test_honeypot():
    from honeypot_system import HoneypotSystem
    from database import Database
    from geoip_service import GeoIPService
    db = Database()
    geoip = GeoIPService()
    honeypot = HoneypotSystem(db, geoip)
    return f"OK - Honeypot hits: {honeypot.get_hit_count()}"

def test_system_monitor():
    from system_monitor import SystemMonitor
    monitor = SystemMonitor()
    stats = monitor.get_system_stats()
    return f"OK - CPU: {stats['cpu_usage']}%, Memory: {stats['memory_usage']}%"

def test_detection_engine():
    from detection_engine import DetectionEngine
    engine = DetectionEngine()
    return "OK - Detection engine initialized"

def test_mutation_engine():
    from mutation_engine import MutationEngine
    engine = MutationEngine()
    return "OK - Mutation engine initialized"

def test_firewall_manager():
    from firewall_manager import FirewallManager
    firewall = FirewallManager()
    return f"OK - {len(firewall.get_blocked_ips())} IPs blocked"

def test_docker_controller():
    from docker_controller import DockerController
    docker = DockerController()
    containers = docker.list_containers()
    return f"OK - {len(containers)} containers"

def test_flask_app():
    from app import app
    return f"OK - Flask app created with {len(app.url_map._rules)} routes"

def main():
    print("=" * 60)
    print("AegisMTD - Complete System Diagnostic")
    print("=" * 60)
    
    tests = [
        ("Database", test_database),
        ("GeoIP Service", test_geoip),
        ("Attack Simulator", test_attack_simulator),
        ("Threat Engine", test_threat_engine),
        ("Web Attack Detector", test_web_detector),
        ("Honeypot System", test_honeypot),
        ("System Monitor", test_system_monitor),
        ("Detection Engine", test_detection_engine),
        ("Mutation Engine", test_mutation_engine),
        ("Firewall Manager", test_firewall_manager),
        ("Docker Controller", test_docker_controller),
        ("Flask Application", test_flask_app)
    ]
    
    passed = 0
    failed = 0
    
    for name, test_func in tests:
        if test_component(name, test_func):
            passed += 1
        else:
            failed += 1
        print()
    
    print("=" * 60)
    print(f"DIAGNOSTIC COMPLETE: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed == 0:
        print("[SUCCESS] ALL SYSTEMS OPERATIONAL - Platform ready to start!")
        print("Run: python app.py")
    else:
        print("[FAILURE] ISSUES FOUND - Check errors above")
    
    return failed == 0

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)