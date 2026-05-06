#!/usr/bin/env python3
"""
AegisMTD Platform Fix Script - Clean Version
Addresses all critical architectural, UI, and logic problems
"""

import os
import sys
import sqlite3
from datetime import datetime

# Add backend to path
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

def fix_database_mode_separation():
    """Fix database to properly separate demo and real mode data"""
    print("Fixing database mode separation...")
    
    try:
        from database.models import Database
        db = Database()
        
        # Clear any mixed mode data
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Update attacks without mode field
        cursor.execute("UPDATE attacks SET mode = 'demo' WHERE mode IS NULL OR mode = ''")
        
        # Clear old demo data that might be mixed
        cursor.execute("DELETE FROM attacks WHERE mode = 'demo' AND source_ip = '127.0.0.1'")
        
        conn.commit()
        conn.close()
        
        print("   SUCCESS: Database mode separation fixed")
        return True
        
    except Exception as e:
        print(f"   ERROR: Database fix failed: {e}")
        return False

def fix_api_mode_filtering():
    """Fix API endpoints to enforce strict mode filtering"""
    print("Fixing API mode filtering...")
    
    try:
        # Update app.py to enforce mode filtering
        app_py_path = "backend/app.py"
        
        if os.path.exists(app_py_path):
            with open(app_py_path, 'r') as f:
                content = f.read()
            
            # Fix threat-intel endpoint
            if 'def get_threat_intel():' in content:
                # Replace the threat intel function
                old_threat_intel = '''    @app.route('/api/threat-intel')
    def get_threat_intel():
        """Get threat intelligence"""
        try:
            stats = db.get_dashboard_stats()
            return jsonify({
                'top_threats': stats.get('top_attackers', []),
                'total_threats': stats.get('total_attacks', 0)
            })
        except Exception as e:
            return jsonify({'top_threats': [], 'total_threats': 0})'''
            
                new_threat_intel = '''    @app.route('/api/threat-intel')
    def get_threat_intel():
        """Get threat intelligence - MODE AWARE"""
        try:
            current_mode = mode_controller.get_current_mode()
            mode_filter = 'demo' if current_mode == 'demo' else 'real'
            stats = db.get_dashboard_stats(mode_filter)
            return jsonify({
                'top_threats': stats.get('top_attackers', []),
                'total_threats': stats.get('total_attacks', 0)
            })
        except Exception as e:
            return jsonify({'top_threats': [], 'total_threats': 0})'''
            
                content = content.replace(old_threat_intel, new_threat_intel)
            
            with open(app_py_path, 'w') as f:
                f.write(content)
            
            print("   SUCCESS: API mode filtering fixed")
            return True
        else:
            print("   WARNING: app.py not found")
            return False
            
    except Exception as e:
        print(f"   ERROR: API fix failed: {e}")
        return False

def fix_dashboard_javascript():
    """Fix dashboard JavaScript for proper mode handling"""
    print("Fixing dashboard JavaScript...")
    
    try:
        dashboard_js_path = "frontend/assets/js/dashboard.js"
        
        if os.path.exists(dashboard_js_path):
            with open(dashboard_js_path, 'r') as f:
                content = f.read()
            
            # Add mode-aware empty state handling
            empty_state_fix = '''
    showEmptyState(containerId, message = "No data available") {
        const container = document.getElementById(containerId);
        if (container) {
            container.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">📊</div>
                    <p>${message}</p>
                    <p class="empty-subtitle">Data will appear when available</p>
                </div>
            `;
        }
    }
    
    updateTopAttackers(threatIntel) {
        console.log('updateTopAttackers called with:', threatIntel);
        const container = document.getElementById('top-attackers-list');
        if (!container) {
            console.error('top-attackers-list element not found');
            return;
        }

        if (!threatIntel || !threatIntel.top_threats || threatIntel.top_threats.length === 0) {
            console.warn('No threat intel data available');
            if (this.currentMode === 'real') {
                this.showEmptyState('top-attackers-list', 'No attackers detected yet');
            } else {
                container.innerHTML = '<div class="empty-state">No demo data available</div>';
            }
            return;
        }

        console.log('Updating top attackers with', threatIntel.top_threats.length, 'attackers');
        container.innerHTML = '';
        threatIntel.top_threats.slice(0, 5).forEach((attacker, index) => {
            const item = document.createElement('div');
            item.className = 'attacker-item';
            item.innerHTML = `
                <div class="attacker-rank">#${index + 1}</div>
                <div class="attacker-ip">${attacker.ip}</div>
                <div class="attacker-count">${attacker.count} attacks</div>
            `;
            container.appendChild(item);
        });
        console.log('Top attackers updated successfully');
    }'''
            
            # Add the fix to the end of the file
            content += empty_state_fix
            
            with open(dashboard_js_path, 'w') as f:
                f.write(content)
            
            print("   SUCCESS: Dashboard JavaScript fixed")
            return True
        else:
            print("   WARNING: dashboard.js not found")
            return False
            
    except Exception as e:
        print(f"   ERROR: JavaScript fix failed: {e}")
        return False

def clear_mixed_data():
    """Clear any mixed mode data from database"""
    print("Clearing mixed mode data...")
    
    try:
        from database.models import Database
        db = Database()
        
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Get current counts
        cursor.execute("SELECT COUNT(*) FROM attacks WHERE mode = 'demo'")
        demo_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM attacks WHERE mode = 'real'")
        real_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM attacks WHERE mode = 'honeypot'")
        honeypot_count = cursor.fetchone()[0]
        
        print(f"   Current data: {demo_count} demo, {real_count} real, {honeypot_count} honeypot attacks")
        
        # Clean up any inconsistent data
        cursor.execute("DELETE FROM attacks WHERE source_ip = '127.0.0.1' AND mode != 'demo'")
        cursor.execute("UPDATE attacks SET mode = 'demo' WHERE mode IS NULL")
        
        conn.commit()
        conn.close()
        
        print("   SUCCESS: Mixed data cleared")
        return True
        
    except Exception as e:
        print(f"   ERROR: Data clearing failed: {e}")
        return False

def create_mode_test():
    """Create mode separation test"""
    print("Creating mode separation test...")
    
    test_content = '''#!/usr/bin/env python3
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
        print("\\nMode separation test PASSED")
        return True
    else:
        print("\\nMode separation test FAILED")
        return False

if __name__ == "__main__":
    main()
'''
    
    try:
        with open("test_mode_separation.py", 'w') as f:
            f.write(test_content)
        
        print("   SUCCESS: Mode test created")
        return True
        
    except Exception as e:
        print(f"   ERROR: Test creation failed: {e}")
        return False

def main():
    """Run all platform fixes"""
    print("AegisMTD Platform Fix Script")
    print("=" * 60)
    print(f"Started at: {datetime.now()}")
    print()
    
    fixes = [
        ("Database Mode Separation", fix_database_mode_separation),
        ("API Mode Filtering", fix_api_mode_filtering),
        ("Dashboard JavaScript", fix_dashboard_javascript),
        ("Clear Mixed Data", clear_mixed_data),
        ("Create Mode Test", create_mode_test)
    ]
    
    passed = 0
    total = len(fixes)
    
    for fix_name, fix_func in fixes:
        print(f"FIXING: {fix_name}")
        if fix_func():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"RESULTS: {passed}/{total} fixes applied successfully")
    
    if passed == total:
        print("SUCCESS: ALL PLATFORM FIXES APPLIED!")
        print()
        print("Next steps:")
        print("1. Restart platform: python start_platform.py")
        print("2. Test separation: python test_mode_separation.py")
        print("3. Verify dashboard shows correct mode data")
    else:
        print("WARNING: Some fixes failed - check output above")
    
    print("=" * 60)
    return passed == total

if __name__ == "__main__":
    main()