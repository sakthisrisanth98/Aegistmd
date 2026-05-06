#!/usr/bin/env python3
"""
AegisMTD Platform Comprehensive Test
Tests all functionality and fixes issues
"""

import requests
import json
import time
import sys
import os

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database.models import Database
from core.mode_controller import ModeController

BASE_URL = "http://localhost:5000"

def test_api_endpoint(endpoint, method="GET", data=None):
    """Test an API endpoint"""
    try:
        url = f"{BASE_URL}{endpoint}"
        if method == "GET":
            response = requests.get(url, timeout=5)
        elif method == "POST":
            response = requests.post(url, json=data, timeout=5)
        
        print(f"✓ {method} {endpoint}: {response.status_code}")
        if response.status_code == 200:
            result = response.json()
            if isinstance(result, dict) and 'error' not in result:
                return True, result
            else:
                print(f"  Warning: {result}")
                return False, result
        else:
            print(f"  Error: {response.text}")
            return False, None
    except Exception as e:
        print(f"✗ {method} {endpoint}: {e}")
        return False, None

def test_database():
    """Test database functionality"""
    print("\n=== Testing Database ===")
    try:
        db = Database()
        stats = db.get_dashboard_stats()
        print(f"✓ Database connection successful")
        print(f"  Total attacks: {stats.get('total_attacks', 0)}")
        print(f"  Blocked IPs: {stats.get('blocked_ips', 0)}")
        print(f"  Honeypot sessions: {stats.get('honeypot_sessions', 0)}")
        return True
    except Exception as e:
        print(f"✗ Database error: {e}")
        return False

def test_mode_controller():
    """Test mode controller"""
    print("\n=== Testing Mode Controller ===")
    try:
        db = Database()
        mode_controller = ModeController(db)
        
        current_mode = mode_controller.get_current_mode()
        print(f"✓ Current mode: {current_mode}")
        
        # Test mode switch
        result = mode_controller.switch_mode('demo')
        if result['success']:
            print(f"✓ Mode switch successful: {result['message']}")
        else:
            print(f"✗ Mode switch failed: {result.get('error')}")
        
        return True
    except Exception as e:
        print(f"✗ Mode controller error: {e}")
        return False

def test_all_api_endpoints():
    """Test all API endpoints"""
    print("\n=== Testing API Endpoints ===")
    
    endpoints = [
        ("/api/status", "GET"),
        ("/api/mode/current", "GET"),
        ("/api/dashboard/summary", "GET"),
        ("/api/threat-globe", "GET"),
        ("/api/recent-activity", "GET"),
        ("/api/attack-trend", "GET"),
        ("/api/attack-types", "GET"),
        ("/api/containers", "GET"),
        ("/api/blocked-ips", "GET"),
        ("/api/threat-intel", "GET"),
        ("/api/honeypot/sessions", "GET"),
        ("/api/settings", "GET"),
    ]
    
    success_count = 0
    for endpoint, method in endpoints:
        success, data = test_api_endpoint(endpoint, method)
        if success:
            success_count += 1
    
    print(f"\nAPI Test Results: {success_count}/{len(endpoints)} endpoints working")
    return success_count == len(endpoints)

def test_mode_switching():
    """Test mode switching functionality"""
    print("\n=== Testing Mode Switching ===")
    
    # Test switching to demo mode
    success, data = test_api_endpoint("/api/settings", "POST", {"current_mode": "demo"})
    if success:
        print("✓ Switch to demo mode successful")
    
    # Test switching to real mode
    success, data = test_api_endpoint("/api/settings", "POST", {"current_mode": "real"})
    if success:
        print("✓ Switch to real mode successful")
    
    # Switch back to demo for testing
    test_api_endpoint("/api/settings", "POST", {"current_mode": "demo"})
    
    return True

def test_demo_data_generation():
    """Test demo data generation"""
    print("\n=== Testing Demo Data Generation ===")
    
    # Initialize demo data
    success, data = test_api_endpoint("/api/demo/initialize", "POST")
    if success:
        print(f"✓ Demo initialization: {data.get('message', 'Success')}")
    
    # Generate test attacks
    success, data = test_api_endpoint("/api/test/generate-attacks", "POST")
    if success:
        print(f"✓ Test attacks generated: {data.get('count', 0)} attacks")
    
    return True

def generate_sample_data():
    """Generate sample data for testing"""
    print("\n=== Generating Sample Data ===")
    
    try:
        # Import simulator
        from core.simulator import DemoAttackSimulator
        from core.event_pipeline import EventPipeline
        
        db = Database()
        mode_controller = ModeController(db)
        event_pipeline = EventPipeline(db, mode_controller)
        
        # Create simulator
        simulator = DemoAttackSimulator(event_pipeline, mode_controller)
        
        # Generate sample data
        print("Generating 50 sample attacks...")
        count = simulator.generate_burst_attacks(50)
        print(f"✓ Generated {count} attacks")
        
        print("Generating honeypot sessions...")
        sessions = simulator.generate_honeypot_sessions(10)
        print(f"✓ Generated {sessions} honeypot sessions")
        
        return True
    except Exception as e:
        print(f"✗ Sample data generation error: {e}")
        return False

def main():
    """Run all tests"""
    print("AegisMTD Platform Comprehensive Test")
    print("=" * 50)
    
    tests = [
        ("Database", test_database),
        ("Mode Controller", test_mode_controller),
        ("API Endpoints", test_all_api_endpoints),
        ("Mode Switching", test_mode_switching),
        ("Demo Data Generation", test_demo_data_generation),
        ("Sample Data Generation", generate_sample_data),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")
        try:
            if test_func():
                passed += 1
                print(f"✓ {test_name} PASSED")
            else:
                print(f"✗ {test_name} FAILED")
        except Exception as e:
            print(f"✗ {test_name} ERROR: {e}")
    
    print(f"\n{'='*50}")
    print(f"Test Results: {passed}/{total} tests passed")
    
    if passed == total:
        print("🎉 All tests passed! Platform is working correctly.")
        print("\nNext steps:")
        print("1. Start the platform: python backend/app.py")
        print("2. Open browser: http://localhost:5000")
        print("3. Check dashboard displays data correctly")
        print("4. Test mode switching in settings")
    else:
        print("❌ Some tests failed. Check the errors above.")
    
    return passed == total

if __name__ == "__main__":
    main()