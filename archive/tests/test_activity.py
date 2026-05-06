"""
Test script to check recent activity database methods
"""

from database import Database

def test_recent_activity():
    print("🔍 Testing recent activity database methods...")
    
    try:
        db = Database()
        
        # Test attacks
        attacks = db.get_attacks(limit=10)
        print(f"📊 Attacks: {len(attacks)}")
        if attacks:
            print(f"   Sample: {attacks[0]}")
        
        # Test honeypot logs
        honeypot_logs = db.get_honeypot_logs(limit=10)
        print(f"🍯 Honeypot logs: {len(honeypot_logs)}")
        if honeypot_logs:
            print(f"   Sample: {honeypot_logs[0]}")
        
        # Test mutations
        mutations = db.get_mutations(limit=10)
        print(f"🔄 Mutations: {len(mutations)}")
        if mutations:
            print(f"   Sample: {mutations[0]}")
        
        # Test attack stats
        stats = db.get_attack_stats()
        print(f"📈 Stats: {stats}")
        
        print("✅ Database test completed")
        
    except Exception as e:
        print(f"❌ Database test failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    test_recent_activity()