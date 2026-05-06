"""
Quick API Test - Check if all endpoints work
"""

import requests
import json

def test_api():
    base_url = "http://localhost:5000"
    
    endpoints = [
        "/api/status",
        "/api/threat-globe", 
        "/api/attack-trend",
        "/api/attack-types",
        "/api/top-attackers",
        "/api/blocked-ips",
        "/api/recent-activity",
        "/api/incidents"
    ]
    
    print("Testing API endpoints...")
    
    for endpoint in endpoints:
        try:
            response = requests.get(base_url + endpoint, timeout=5)
            if response.status_code == 200:
                data = response.json()
                print(f"✓ {endpoint} - OK ({len(str(data))} chars)")
            else:
                print(f"✗ {endpoint} - Error {response.status_code}")
        except Exception as e:
            print(f"✗ {endpoint} - Failed: {e}")

if __name__ == "__main__":
    test_api()