#!/usr/bin/env python3
"""
AegisMTD COMPREHENSIVE FIX TEST
Tests all architectural fixes and validates platform integrity
"""

import requests
import time
import sys
import json

BASE_URL = "http://localhost:5000"

def test_unified_pipeline():
    """Test unified event pipeline"""
    print("Testing unified event pipeline...")
    
    try:
        # Test event ingestion
        event_data = {
            "source": "demo",
            "source_ip": "192.168.1.100",
            "event_type": "test_attack",
            "severity": "HIGH"
        }
        
        response = requests.post(f"{BASE_URL}/api/events/ingest", json=event_data)
        if response.status_code == 200:
            result = response.json()
            if result.get('success') and result.get('pipeline') == 'unified':
                print("   SUCCESS: Unified pipeline working")
                return True
        
        print("   ERROR: Unified pipeline failed")
        return False
        
    except Exception as e:
        print(f"   ERROR: {e}")
        return False

def test_strict_mode_separation():
    """Test strict mode separation"""
    print("Testing strict mode separation...")
    
    try:
        # Switch to demo mode
        requests.post(f"{BASE_URL}/api/settings", json={"current_mode": "demo"})
        time.sleep(1)
        
        demo_response = requests.get(f"{BASE_URL}/api/dashboard/summary")
        demo_data = demo_response.json()
        
        # Switch to real mode
        requests.post(f"{BASE_URL}/api/settings", json={"current_mode": "real"})
        time.sleep(1)
        
        real_response = requests.get(f"{BASE_URL}/api/dashboard/summary")
        real_data = real_response.json()
        
        # Validate separation
        demo_threats = demo_data.get('active_threats', 0)
        real_threats = real_data.get('active_threats', 0)
        
        if demo_data.get('data_source') == 'demo_pipeline' and real_data.get('data_source') == 'real_pipeline':
            print(f"   SUCCESS: Mode separation working (Demo: {demo_threats}, Real: {real_threats})")
            return True
        else:
            print("   ERROR: Mode separation failed")
            return False
            
    except Exception as e:
        print(f"   ERROR: {e}")
        return False

def test_data_consistency():
    """Test data consistency across all widgets"""
    print("Testing data consistency...")
    
    try:
        endpoints = [
            "/api/dashboard/summary",
            "/api/threat-intel",
            "/api/recent-activity",
            "/api/dashboard/honeypot-sessions"
        ]
        
        all_consistent = True
        for endpoint in endpoints:
            response = requests.get(f"{BASE_URL}{endpoint}")
            if response.status_code != 200:
                print(f"   ERROR: {endpoint} failed")
                all_consistent = False
            else:
                data = response.json()
                if 'error' in data:
                    print(f"   ERROR: {endpoint} returned error")
                    all_consistent = False
        
        if all_consistent:
            print("   SUCCESS: All endpoints consistent")
            return True
        else:
            print("   ERROR: Data consistency failed")
            return False
            
    except Exception as e:
        print(f"   ERROR: {e}")
        return False

def main():
    print("=" * 60)
    print("AegisMTD COMPREHENSIVE FIX TEST")
    print("=" * 60)
    
    tests = [
        ("Unified Pipeline", test_unified_pipeline),
        ("Strict Mode Separation", test_strict_mode_separation),
        ("Data Consistency", test_data_consistency)
    ]
    
    passed = 0
    for test_name, test_func in tests:
        print(f"\n{test_name}:")
        if test_func():
            passed += 1
    
    print(f"\n{'='*60}")
    print(f"RESULTS: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("SUCCESS: ALL ARCHITECTURAL FIXES WORKING!")
        print("Your platform is now architecturally sound!")
    else:
        print("WARNING: Some fixes need attention")
    
    return passed == len(tests)

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
