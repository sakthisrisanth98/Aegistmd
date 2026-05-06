#!/usr/bin/env python3
"""
AegisMTD Platform Quick Diagnostic
Checks platform health and identifies issues
"""

import os
import sys
import requests
import json

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def check_database():
    """Check database status"""
    try:
        from database.models import Database
        db = Database()
        stats = db.get_dashboard_stats()
        print(f"OK Database: {stats['total_attacks']} attacks, {stats['blocked_ips']} blocked IPs")
        return True
    except Exception as e:
        print(f"ERROR Database error: {e}")
        return False

def check_api_endpoints():
    """Check key API endpoints"""
    base_url = "http://localhost:5000"
    endpoints = [
        "/api/status",
        "/api/dashboard/summary", 
        "/api/mode/current",
        "/api/recent-activity",
        "/api/threat-globe"
    ]
    
    working = 0
    for endpoint in endpoints:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=3)
            if response.status_code == 200:
                print(f"OK {endpoint}")
                working += 1
            else:
                print(f"ERROR {endpoint}: {response.status_code}")
        except Exception as e:
            print(f"ERROR {endpoint}: Connection failed")
    
    print(f"API Status: {working}/{len(endpoints)} endpoints working")
    return working == len(endpoints)

def check_frontend_files():
    """Check frontend files exist"""
    files = [
        "frontend/dashboard.html",
        "frontend/assets/js/api.js",
        "frontend/assets/js/dashboard.js",
        "frontend/assets/js/globe.js",
        "frontend/assets/js/charts.js",
        "frontend/assets/css/dashboard.css"
    ]
    
    missing = []
    for file in files:
        if not os.path.exists(file):
            missing.append(file)
    
    if missing:
        print(f"ERROR Missing files: {missing}")
        return False
    else:
        print("OK All frontend files present")
        return True

def main():
    print("AegisMTD Platform Quick Diagnostic")
    print("=" * 40)
    
    checks = [
        ("Database", check_database),
        ("Frontend Files", check_frontend_files),
        ("API Endpoints", check_api_endpoints)
    ]
    
    passed = 0
    for name, check_func in checks:
        print(f"\n{name}:")
        if check_func():
            passed += 1
    
    print(f"\nDiagnostic Results: {passed}/{len(checks)} checks passed")
    
    if passed == len(checks):
        print("SUCCESS Platform is healthy!")
    else:
        print("WARNING Issues detected. Check the errors above.")

if __name__ == "__main__":
    main()