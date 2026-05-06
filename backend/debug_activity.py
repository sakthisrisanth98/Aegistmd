"""
Debug script to check recent activity issues
"""

import requests
import json
from database import Database

def test_database():
    print("=" * 50)
    print("🔍 TESTING DATABASE")
    print("=" * 50)
    
    try:
        db = Database()
        
        # Check attacks
        attacks = db.get_attacks(limit=5)
        print(f"📊 Attacks in database: {len(attacks)}")
        for i, attack in enumerate(attacks[:3]):
            print(f"   {i+1}. {attack['ip']} - {attack['type']} - {attack['time']}")
        
        # Check honeypot logs
        honeypot_logs = db.get_honeypot_logs(limit=5)
        print(f"🍯 Honeypot logs: {len(honeypot_logs)}")
        for i, log in enumerate(honeypot_logs[:3]):
            print(f"   {i+1}. {log['ip']} - {log['command']} - {log['time']}")
        
        # Check mutations
        mutations = db.get_mutations(limit=5)
        print(f"🔄 Mutations: {len(mutations)}")
        for i, mut in enumerate(mutations[:3]):
            print(f"   {i+1}. {mut['service']} - {mut['old_port']}→{mut['new_port']} - {mut['time']}")
        
        # Check stats
        stats = db.get_attack_stats()
        print(f"📈 Total stats: {stats}")
        
        return len(attacks) + len(honeypot_logs) + len(mutations)
        
    except Exception as e:
        print(f"❌ Database error: {e}")
        import traceback
        traceback.print_exc()
        return 0

def test_api():
    print("\n" + "=" * 50)
    print("🌐 TESTING API")
    print("=" * 50)
    
    try:
        # Test status endpoint
        print("Testing /api/status...")
        response = requests.get('http://localhost:5000/api/status', timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Active threats: {data.get('active_threats', 0)}")
            print(f"Mode: {data.get('mode', 'unknown')}")
        
        # Test recent activity endpoint
        print("\nTesting /api/recent-activity...")
        response = requests.get('http://localhost:5000/api/recent-activity', timeout=5)
        print(f"Status: {response.status_code}")
        if response.status_code == 200:
            data = response.json()
            print(f"Activity items: {len(data)}")
            for i, item in enumerate(data[:3]):
                print(f"   {i+1}. {item.get('type')} - {item.get('message')} - {item.get('timestamp')}")
        else:
            print(f"Error: {response.text}")
        
        return True
        
    except requests.exceptions.ConnectionError:
        print("❌ Cannot connect to API - is the server running?")
        return False
    except Exception as e:
        print(f"❌ API error: {e}")
        return False

def add_test_data():
    print("\n" + "=" * 50)
    print("➕ ADDING TEST DATA")
    print("=" * 50)
    
    try:
        db = Database()
        
        # Add test attacks
        test_ips = ['192.168.1.100', '10.0.0.50', '172.16.0.25']
        test_types = ['directory_scan', 'brute_force', 'sql_injection']
        
        for i in range(5):
            ip = test_ips[i % len(test_ips)]
            attack_type = test_types[i % len(test_types)]
            db.log_attack(ip, attack_type, 'MEDIUM', '/admin')
            print(f"   Added attack: {attack_type} from {ip}")
        
        # Add test honeypot logs
        commands = ['ls -la', 'cat /etc/passwd', 'whoami']
        for i in range(3):
            ip = test_ips[i % len(test_ips)]
            command = commands[i % len(commands)]
            db.log_honeypot_interaction(ip, command, 'ssh')
            print(f"   Added honeypot: {command} from {ip}")
        
        # Add test mutations
        for i in range(2):
            db.log_mutation(f'service-{i}', 8080+i, 9000+i, 'Test mutation')
            print(f"   Added mutation: service-{i} 808{i}→900{i}")
        
        print("✅ Test data added successfully")
        return True
        
    except Exception as e:
        print(f"❌ Failed to add test data: {e}")
        return False

if __name__ == '__main__':
    print("🛡️ AegisMTD - Recent Activity Debug")
    
    # Test database first
    data_count = test_database()
    
    # If no data, add some test data
    if data_count == 0:
        print("\n⚠️ No data found in database. Adding test data...")
        add_test_data()
        data_count = test_database()
    
    # Test API
    api_working = test_api()
    
    print("\n" + "=" * 50)
    print("📋 SUMMARY")
    print("=" * 50)
    print(f"Database items: {data_count}")
    print(f"API working: {'✅' if api_working else '❌'}")
    
    if data_count > 0 and api_working:
        print("✅ Everything should be working!")
        print("💡 Try refreshing your browser or check browser console (F12)")
    elif data_count == 0:
        print("❌ No data in database - click 'Initialize Demo' button")
    elif not api_working:
        print("❌ API not working - make sure server is running with: python app.py")
    
    input("\nPress Enter to continue...")