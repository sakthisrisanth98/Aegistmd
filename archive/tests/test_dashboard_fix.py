#!/usr/bin/env python3
"""
AegisMTD Dashboard Fix Test
Tests all API endpoints and data generation
"""

import requests
import json
import time
import sys
from datetime import datetime

BASE_URL = "http://localhost:5000"

def test_api_endpoint(endpoint, description):
    """Test a single API endpoint"""
    try:
        print(f"Testing {endpoint}... ", end="")
        response = requests.get(f"{BASE_URL}{endpoint}", timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if isinstance(data, list):
                print(f"✓ SUCCESS - {len(data)} items")
            elif isinstance(data, dict):
                if 'error' in data:
                    print(f"✗ ERROR - {data['error']}")
                    return False
                else:
                    print(f"✓ SUCCESS - {description}")
            else:
                print(f"✓ SUCCESS - {type(data)}")
            return True
        else:
            print(f"✗ FAILED - HTTP {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"✗ CONNECTION ERROR - {e}")
        return False
    except Exception as e:
        print(f"✗ ERROR - {e}")
        return False

def test_all_endpoints():
    """Test all critical API endpoints"""
    print("=" * 60)
    print("AegisMTD Dashboard API Test")
    print("=" * 60)
    
    endpoints = [
        ("/api/status", "Platform status"),
        ("/api/dashboard/summary", "Dashboard summary"),
        ("/api/summary", "Summary fallback"),
        ("/api/mode/current", "Current mode"),
        ("/api/threat-intel", "Threat intelligence"),
        ("/api/dashboard/honeypot-sessions", "Honeypot sessions"),
        ("/api/honeypot/sessions", "Honeypot sessions fallback"),
        ("/api/blocked-ips", "Blocked IPs"),
        ("/api/firewall/blocked", "Firewall blocked IPs"),
        ("/api/recent-activity", "Recent activity"),
        ("/api/threat-globe", "Globe data"),
        ("/api/attack-trend", "Attack trends"),
        ("/api/attack-types", "Attack types"),
        ("/api/containers", "Container status"),
        ("/api/mutations", "Mutations"),
    ]
    
    passed = 0
    total = len(endpoints)
    
    for endpoint, description in endpoints:
        if test_api_endpoint(endpoint, description):
            passed += 1
        time.sleep(0.5)
    
    print("\n" + "=" * 60)
    print(f"Test Results: {passed}/{total} endpoints passed")
    
    if passed == total:
        print("🎉 ALL TESTS PASSED! Dashboard should work correctly.")
    else:
        print("⚠️  Some endpoints failed. Check the server logs.")
    
    return passed == total

def test_data_generation():
    """Test data generation endpoints"""
    print("\n" + "=" * 60)
    print("Testing Data Generation")
    print("=" * 60)
    
    try:
        # Test demo initialization
        print("Testing demo initialization... ", end="")
        response = requests.post(f"{BASE_URL}/api/demo/initialize", timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✓ SUCCESS - {data.get('message', 'Demo initialized')}")
            else:
                print(f"✗ FAILED - {data.get('message', 'Unknown error')}")
        else:
            print(f"✗ FAILED - HTTP {response.status_code}")
        
        time.sleep(2)
        
        # Test attack generation
        print("Testing attack generation... ", end="")
        response = requests.post(f"{BASE_URL}/api/test/generate-attacks", timeout=15)
        if response.status_code == 200:
            data = response.json()
            if data.get('success'):
                print(f"✓ SUCCESS - Generated {data.get('count', 0)} attacks")
            else:
                print(f"✗ FAILED - {data.get('message', 'Unknown error')}")
        else:
            print(f"✗ FAILED - HTTP {response.status_code}")
            
    except Exception as e:
        print(f"✗ ERROR - {e}")

def check_data_counts():
    """Check actual data counts in database"""
    print("\n" + "=" * 60)
    print("Checking Data Counts")
    print("=" * 60)
    
    try:
        # Check threat intel
        response = requests.get(f"{BASE_URL}/api/threat-intel")
        if response.status_code == 200:
            data = response.json()
            top_threats = data.get('top_threats', [])
            print(f"Top Attackers: {len(top_threats)} entries")
            if top_threats:
                for i, threat in enumerate(top_threats[:3]):
                    print(f"  #{i+1}: {threat.get('ip')} ({threat.get('count')} attacks)")
        
        # Check honeypot sessions
        response = requests.get(f"{BASE_URL}/api/dashboard/honeypot-sessions")
        if response.status_code == 200:
            sessions = response.json()
            print(f"Honeypot Sessions: {len(sessions)} entries")
            if sessions:
                for i, session in enumerate(sessions[:3]):
                    print(f"  #{i+1}: {session.get('source_ip')} ({session.get('session_type')})")
        
        # Check blocked IPs
        response = requests.get(f"{BASE_URL}/api/blocked-ips")
        if response.status_code == 200:
            blocked = response.json()
            print(f"Blocked IPs: {len(blocked)} entries")
            if blocked:
                for i, ip_data in enumerate(blocked[:3]):
                    print(f"  #{i+1}: {ip_data.get('ip')} ({ip_data.get('reason')})")
        
        # Check recent activity
        response = requests.get(f"{BASE_URL}/api/recent-activity")
        if response.status_code == 200:
            activity = response.json()
            print(f"Recent Activity: {len(activity)} entries")
            
    except Exception as e:
        print(f"Error checking data counts: {e}")

def main():
    """Main test function"""
    print(f"Starting AegisMTD Dashboard Fix Test at {datetime.now()}")
    
    # Test all endpoints
    endpoints_passed = test_all_endpoints()
    
    # Test data generation
    test_data_generation()
    
    # Check data counts
    check_data_counts()
    
    print("\n" + "=" * 60)
    if endpoints_passed:
        print("✅ DASHBOARD FIX SUCCESSFUL!")
        print("The dashboard should now display data correctly.")
        print("\nNext steps:")
        print("1. Start the platform: python backend/app.py")
        print("2. Open browser to: http://localhost:5000")
        print("3. Check that all sections show data")
    else:
        print("❌ SOME ISSUES REMAIN")
        print("Check the server logs for detailed error messages.")
    
    print("=" * 60)

if __name__ == "__main__":
    main()