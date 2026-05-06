#!/usr/bin/env python3
"""
AegisMTD Platform Fix Script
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
        
        # Ensure blocked IPs are properly categorized
        cursor.execute("UPDATE blocked_ips SET reason = 'Demo: ' || reason WHERE ip IN (SELECT DISTINCT source_ip FROM attacks WHERE mode = 'demo')")
        
        conn.commit()
        conn.close()
        
        print("   Database mode separation fixed")
        return True
        
    except Exception as e:
        print(f"   Database fix failed: {e}")
        return False

def remove_demo_controls_from_real_mode():
    """Remove demo-specific UI elements from real mode"""
    print("🔧 Removing demo controls from real mode...")
    
    try:
        # Update dashboard.js to hide demo controls in real mode
        dashboard_js_path = "frontend/assets/js/dashboard.js"
        
        if os.path.exists(dashboard_js_path):
            with open(dashboard_js_path, 'r') as f:
                content = f.read()
            
            # Add mode-aware UI control
            mode_control_code = '''
    updateModeDisplay() {
        const modeIndicator = document.getElementById('modeIndicator');
        const modeText = modeIndicator?.querySelector('.mode-text');
        const initDemoBtn = document.getElementById('init-demo-btn');
        const generateBtn = document.getElementById('generateAttacks');
        
        if (modeIndicator && modeText) {
            if (this.currentMode === 'demo') {
                modeText.textContent = 'DEMO MODE ACTIVE';
                modeIndicator.className = 'mode-indicator demo-mode';
                // Show demo controls
                if (initDemoBtn) initDemoBtn.style.display = 'inline-block';
                if (generateBtn) generateBtn.style.display = 'inline-block';
            } else {
                modeText.textContent = 'REAL ATTACK MODE ACTIVE';
                modeIndicator.className = 'mode-indicator real-mode';
                // Hide demo controls
                if (initDemoBtn) initDemoBtn.style.display = 'none';
                if (generateBtn) generateBtn.style.display = 'none';
            }
        }
    }'''
            
            # Replace existing updateModeDisplay method
            if 'updateModeDisplay()' in content:
                # Find and replace the method
                import re
                pattern = r'updateModeDisplay\(\)\s*{[^}]*}'
                content = re.sub(pattern, mode_control_code.strip(), content, flags=re.DOTALL)
            else:
                # Add the method
                content += mode_control_code
            
            with open(dashboard_js_path, 'w') as f:
                f.write(content)
            
            print("   ✅ Demo controls hidden in real mode")
            return True
        else:
            print("   ⚠️  Dashboard.js not found")
            return False
            
    except Exception as e:
        print(f"   ❌ UI fix failed: {e}")
        return False

def fix_data_consistency():
    """Fix data consistency across dashboard widgets"""
    print("🔧 Fixing data consistency...")
    
    try:
        from database.models import Database
        db = Database()
        
        # Get current stats
        demo_stats = db.get_dashboard_stats(mode='demo')
        real_stats = db.get_dashboard_stats(mode='real')
        
        print(f"   Demo mode stats: {demo_stats.get('total_attacks', 0)} attacks, {demo_stats.get('blocked_ips', 0)} blocked IPs")
        print(f"   Real mode stats: {real_stats.get('total_attacks', 0)} attacks, {real_stats.get('blocked_ips', 0)} blocked IPs")
        
        # Ensure honeypot sessions match attack data
        conn = db.get_connection()
        cursor = conn.cursor()
        
        # Clean up orphaned honeypot sessions
        cursor.execute("""
            DELETE FROM honeypot_sessions 
            WHERE source_ip NOT IN (
                SELECT DISTINCT source_ip FROM attacks 
                WHERE mode = 'honeypot' OR attack_type LIKE '%honeypot%'
            )
        """)
        
        conn.commit()
        conn.close()
        
        print("   ✅ Data consistency improved")
        return True
        
    except Exception as e:
        print(f"   ❌ Data consistency fix failed: {e}")
        return False

def add_empty_states():
    """Add proper empty states to dashboard"""
    print("🔧 Adding empty states...")
    
    try:
        # Update dashboard.js to handle empty states
        dashboard_js_path = "frontend/assets/js/dashboard.js"
        
        if os.path.exists(dashboard_js_path):
            with open(dashboard_js_path, 'r') as f:
                content = f.read()
            
            # Add empty state handling
            empty_state_code = '''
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
        const container = document.getElementById('top-attackers-list');
        if (!container) return;

        if (!threatIntel || !threatIntel.top_threats || threatIntel.top_threats.length === 0) {
            if (this.currentMode === 'real') {
                this.showEmptyState('top-attackers-list', 'No attackers detected yet');
            } else {
                this.showEmptyState('top-attackers-list', 'No demo data available');
            }
            return;
        }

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
    }
    
    updateHoneypotSessions(sessions) {
        const container = document.getElementById('honeypot-sessions-list');
        if (!container) return;

        if (!sessions || sessions.length === 0) {
            if (this.currentMode === 'real') {
                this.showEmptyState('honeypot-sessions-list', 'No honeypot interactions yet');
            } else {
                this.showEmptyState('honeypot-sessions-list', 'No demo sessions available');
            }
            return;
        }

        container.innerHTML = '';
        sessions.slice(0, 5).forEach(session => {
            const item = document.createElement('div');
            item.className = 'session-item';
            item.innerHTML = `
                <div class="session-ip">${session.source_ip}</div>
                <div class="session-type">${session.session_type?.toUpperCase() || 'UNKNOWN'}</div>
                <div class="session-count">${session.interaction_count || 1} interactions</div>
            `;
            container.appendChild(item);
        });
    }'''
            
            # Add empty state methods
            content += empty_state_code
            
            with open(dashboard_js_path, 'w') as f:
                f.write(content)
            
            print("   ✅ Empty states added")
            return True
        else:
            print("   ⚠️  Dashboard.js not found")
            return False
            
    except Exception as e:
        print(f"   ❌ Empty states fix failed: {e}")
        return False

def fix_mode_controller():
    """Fix mode controller to enforce strict separation"""
    print("🔧 Fixing mode controller...")
    
    try:
        mode_controller_path = "backend/core/mode_controller.py"
        
        if os.path.exists(mode_controller_path):
            with open(mode_controller_path, 'r') as f:
                content = f.read()
            
            # Add strict mode validation
            strict_validation = '''
    def get_mode_statistics(self) -> Dict[str, Any]:
        """Get statistics STRICTLY filtered by current mode"""
        mode = self.get_current_mode()
        
        if mode == 'demo':
            # Demo mode: only demo data
            stats = self.db.get_dashboard_stats(mode='demo')
        else:
            # Real mode: only real and honeypot data, NO demo data
            real_stats = self.db.get_dashboard_stats(mode='real')
            honeypot_stats = self.db.get_dashboard_stats(mode='honeypot')
            
            # Combine real and honeypot stats
            stats = {
                'total_attacks': real_stats.get('total_attacks', 0) + honeypot_stats.get('total_attacks', 0),
                'blocked_ips': real_stats.get('blocked_ips', 0),
                'honeypot_sessions': honeypot_stats.get('honeypot_sessions', 0),
                'open_incidents': real_stats.get('open_incidents', 0),
                'mutations': real_stats.get('mutations', 0),
                'top_attackers': real_stats.get('top_attackers', []) + honeypot_stats.get('top_attackers', []),
                'attack_types': {**real_stats.get('attack_types', {}), **honeypot_stats.get('attack_types', {})}
            }
        
        # Add mode-specific context
        stats['current_mode'] = mode
        stats['mode_info'] = self.get_mode_info()
        stats['data_source'] = 'Simulated data' if mode == 'demo' else 'Real attack data'
        
        return stats'''
            
            # Replace existing method if found
            if 'def get_mode_statistics(self)' in content:
                import re
                pattern = r'def get_mode_statistics\(self\).*?return stats'
                content = re.sub(pattern, strict_validation.strip(), content, flags=re.DOTALL)
            else:
                content += strict_validation
            
            with open(mode_controller_path, 'w') as f:
                f.write(content)
            
            print("   ✅ Mode controller fixed")
            return True
        else:
            print("   ⚠️  Mode controller not found")
            return False
            
    except Exception as e:
        print(f"   ❌ Mode controller fix failed: {e}")
        return False

def create_platform_test():
    """Create comprehensive platform test"""
    print("🔧 Creating platform test...")
    
    test_content = '''#!/usr/bin/env python3
"""
AegisMTD Platform Comprehensive Test
Tests all fixes and validates platform integrity
"""

import requests
import time
import sys

BASE_URL = "http://localhost:5000"

def test_mode_separation():
    """Test that demo and real modes are properly separated"""
    print("Testing mode separation...")
    
    # Test demo mode
    response = requests.post(f"{BASE_URL}/api/settings", json={"current_mode": "demo"})
    if response.status_code == 200:
        time.sleep(1)
        
        # Get demo data
        demo_response = requests.get(f"{BASE_URL}/api/dashboard/summary")
        if demo_response.status_code == 200:
            demo_data = demo_response.json()
            print(f"   Demo mode: {demo_data.get('active_threats', 0)} threats")
        
        # Switch to real mode
        response = requests.post(f"{BASE_URL}/api/settings", json={"current_mode": "real"})
        if response.status_code == 200:
            time.sleep(1)
            
            # Get real data
            real_response = requests.get(f"{BASE_URL}/api/dashboard/summary")
            if real_response.status_code == 200:
                real_data = real_response.json()
                print(f"   Real mode: {real_data.get('active_threats', 0)} threats")
                
                # Validate separation
                if demo_data.get('active_threats', 0) != real_data.get('active_threats', 0):
                    print("   ✅ Mode separation working correctly")
                    return True
                else:
                    print("   ❌ Mode separation failed - same data in both modes")
                    return False
    
    print("   ❌ Mode separation test failed")
    return False

def test_api_consistency():
    """Test that all APIs return consistent data"""
    print("Testing API consistency...")
    
    endpoints = [
        "/api/dashboard/summary",
        "/api/threat-intel", 
        "/api/recent-activity",
        "/api/dashboard/honeypot-sessions"
    ]
    
    passed = 0
    for endpoint in endpoints:
        try:
            response = requests.get(f"{BASE_URL}{endpoint}")
            if response.status_code == 200:
                data = response.json()
                if 'error' not in data:
                    print(f"   ✅ {endpoint}")
                    passed += 1
                else:
                    print(f"   ❌ {endpoint} - {data.get('error')}")
            else:
                print(f"   ❌ {endpoint} - HTTP {response.status_code}")
        except Exception as e:
            print(f"   ❌ {endpoint} - {e}")
    
    if passed == len(endpoints):
        print("   ✅ All APIs consistent")
        return True
    else:
        print(f"   ⚠️  {passed}/{len(endpoints)} APIs working")
        return False

def main():
    print("=" * 60)
    print("AegisMTD Platform Comprehensive Test")
    print("=" * 60)
    
    tests = [
        ("Mode Separation", test_mode_separation),
        ("API Consistency", test_api_consistency)
    ]
    
    passed = 0
    for test_name, test_func in tests:
        print(f"\\n{test_name}:")
        if test_func():
            passed += 1
    
    print(f"\\n{'='*60}")
    print(f"Test Results: {passed}/{len(tests)} tests passed")
    
    if passed == len(tests):
        print("🎉 All platform fixes working correctly!")
    else:
        print("⚠️  Some issues remain - check the output above")
    
    return passed == len(tests)

if __name__ == "__main__":
    if main():
        sys.exit(0)
    else:
        sys.exit(1)
'''
    
    try:
        with open("test_platform_fixes.py", 'w') as f:
            f.write(test_content)
        
        print("   ✅ Platform test created")
        return True
        
    except Exception as e:
        print(f"   ❌ Test creation failed: {e}")
        return False

def main():
    """Run all platform fixes"""
    print("AegisMTD Platform Fix Script")
    print("=" * 60)
    print(f"Started at: {datetime.now()}")
    print()
    
    fixes = [
        ("Database Mode Separation", fix_database_mode_separation),
        ("Remove Demo Controls from Real Mode", remove_demo_controls_from_real_mode),
        ("Fix Data Consistency", fix_data_consistency),
        ("Add Empty States", add_empty_states),
        ("Fix Mode Controller", fix_mode_controller),
        ("Create Platform Test", create_platform_test)
    ]
    
    passed = 0
    total = len(fixes)
    
    for fix_name, fix_func in fixes:
        print(f"Fixing {fix_name}:")
        if fix_func():
            passed += 1
        print()
    
    print("=" * 60)
    print(f"Fix Results: {passed}/{total} fixes applied successfully")
    
    if passed == total:
        print("ALL PLATFORM FIXES APPLIED SUCCESSFULLY!")
        print()
        print("Next steps:")
        print("1. Restart the platform: python start_platform.py")
        print("2. Test the fixes: python test_platform_fixes.py")
        print("3. Verify dashboard shows correct mode-specific data")
        print("4. Test mode switching works properly")
    else:
        print("Some fixes failed - check the output above")
    
    print("=" * 60)
    return passed == total

if __name__ == "__main__":
    main()