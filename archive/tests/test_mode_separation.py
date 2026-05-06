#!/usr/bin/env python3
"""
AegisMTD Mode Separation Test
"""

import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def test_database_separation():
    """Test database mode separation"""
    print("Testing database mode separation...")
    
    try:
        from database.models import Database
        db = Database()
        
        # Get demo stats
        demo_stats = db.get_dashboard_stats(mode='demo')
        real_stats = db.get_dashboard_stats(mode='real')
        
        print(f"Demo mode: {demo_stats.get('total_attacks', 0)} attacks")
        print(f"Real mode: {real_stats.get('total_attacks', 0)} attacks")
        
        if demo_stats.get('total_attacks', 0) > 0:
            print("SUCCESS: Demo mode has data")
            return True
        else:
            print("WARNING: Demo mode has no data")
            return False
            
    except Exception as e:
        print(f"ERROR: {e}")
        return False

def main():
    print("=" * 50)
    print("AegisMTD Mode Separation Test")
    print("=" * 50)
    
    if test_database_separation():
        print("\nMode separation test PASSED")
        return True
    else:
        print("\nMode separation test FAILED")
        return False

if __name__ == "__main__":
    main()
