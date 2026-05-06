"""
Quick diagnostic test for AegisMTD platform
"""

import requests
import time
import subprocess
import sys
import os

def test_platform():
    print("=== AegisMTD Platform Diagnostic ===")
    
    # Test 1: Check if backend starts
    print("\n1. Testing Backend Startup...")
    try:
        # Start backend in background
        backend_dir = os.path.join(os.path.dirname(__file__), 'backend')
        os.chdir(backend_dir)
        
        # Try to import core modules
        sys.path.append(backend_dir)
        from config import Config
        from database.models import Database
        
        print("[OK] Core modules import successfully")
        
        # Test database
        db = Database()
        stats = db.get_dashboard_stats()
        print(f"[OK] Database works - {stats['total_attacks']} attacks found")
        
    except Exception as e:
        print(f"[ERROR] Backend startup error: {e}")
        return False
    
    # Test 2: Check API endpoints (if server is running)
    print("\n2. Testing API Endpoints...")
    base_url = "http://localhost:5000"
    
    endpoints_to_test = [
        "/api/status",
        "/api/threat-globe", 
        "/api/recent-activity",
        "/api/attack-trend",
        "/api/attack-types"
    ]
    
    for endpoint in endpoints_to_test:
        try:
            response = requests.get(f"{base_url}{endpoint}", timeout=5)
            if response.status_code == 200:
                print(f"[OK] {endpoint} - OK")
            else:
                print(f"[ERROR] {endpoint} - Status {response.status_code}")
        except requests.exceptions.ConnectionError:
            print(f"[WARN] {endpoint} - Server not running")
        except Exception as e:
            print(f"[ERROR] {endpoint} - Error: {e}")
    
    # Test 3: Check frontend files
    print("\n3. Testing Frontend Files...")
    frontend_dir = os.path.join(os.path.dirname(backend_dir), 'frontend')
    
    required_files = [
        "enterprise.html",
        "assets/js/globe.js",
        "assets/css/dashboard.css"
    ]
    
    for file_path in required_files:
        full_path = os.path.join(frontend_dir, file_path)
        if os.path.exists(full_path):
            print(f"[OK] {file_path} - Found")
        else:
            print(f"[ERROR] {file_path} - Missing")
    
    print("\n=== Diagnostic Complete ===")
    print("\nTo start the platform:")
    print("1. cd backend")
    print("2. python app.py")
    print("3. Open http://localhost:5000/enterprise.html")

if __name__ == "__main__":
    test_platform()