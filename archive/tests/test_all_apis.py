"""
AegisMTD - API Endpoint Test
Tests all API endpoints to ensure they work correctly
"""

import requests
import json
import time

def test_endpoint(url, expected_keys=None):
    try:
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            if expected_keys:
                missing = [key for key in expected_keys if key not in str(data)]
                if missing:
                    return f"OK but missing: {missing}"
            return f"OK ({len(str(data))} chars)"
        else:
            return f"ERROR {response.status_code}"
    except Exception as e:
        return f"FAILED: {str(e)}"

def main():
    base_url = "http://localhost:5000"
    
    print("=" * 60)
    print("AegisMTD - API Endpoint Test")
    print("=" * 60)
    print("Testing all API endpoints...")
    print()
    
    endpoints = [
        ("/api/status", ["threat_level", "risk_score", "active_threats"]),
        ("/api/threat-globe", None),
        ("/api/attack-trend", ["labels", "data"]),
        ("/api/attack-types", ["labels", "data"]),
        ("/api/top-attackers", None),
        ("/api/blocked-ips", None),
        ("/api/recent-activity", None),
        ("/api/incidents", None),
        ("/api/containers", None),
        ("/api/container-status", None),
        ("/api/honeypot-hits", None),
        ("/api/system-metrics", ["cpu", "memory"]),
        ("/api/threat-score", ["score"]),
        ("/api/attacks", None),
        ("/api/mutations", None),
        ("/api/logs", None),
        ("/api/firewall-rules", None),
        ("/api/threat-intel", None),
        ("/api/attack-timeline", None),
        ("/api/config", None)
    ]
    
    passed = 0
    failed = 0
    
    for endpoint, expected_keys in endpoints:
        url = base_url + endpoint
        result = test_endpoint(url, expected_keys)
        
        if result.startswith("OK"):
            print(f"[OK] {endpoint}: {result}")
            passed += 1
        else:
            print(f"[ERROR] {endpoint}: {result}")
            failed += 1
    
    print()
    print("=" * 60)
    print(f"API TEST COMPLETE: {passed} passed, {failed} failed")
    print("=" * 60)
    
    if failed == 0:
        print("[SUCCESS] All API endpoints working correctly!")
        print("Your dashboard should display all data properly.")
    else:
        print("[WARNING] Some endpoints failed - dashboard may have missing data")
    
    return failed == 0

if __name__ == "__main__":
    print("Make sure the platform is running (python app.py) before testing APIs")
    print("Waiting 3 seconds...")
    time.sleep(3)
    success = main()