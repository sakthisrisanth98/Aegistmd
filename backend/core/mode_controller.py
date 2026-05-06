"""
AegisMTD Mode Controller
Manages Demo Mode and Real Attack Mode
"""

import threading
import time
from typing import Dict, Any
from datetime import datetime

from config import Config
from database.models import Database

class ModeController:
    """Controls platform operating mode and ensures proper isolation"""
    
    def __init__(self, database: Database):
        self.db = database
        self.current_mode = Config.DEFAULT_MODE
        self.mode_lock = threading.RLock()
        self.mode_listeners = []
        
        # Load current mode from database
        settings = self.db.get_settings()
        self.current_mode = settings.get('current_mode', Config.DEFAULT_MODE)
        
        print(f"Mode Controller initialized - Current mode: {self.current_mode.upper()}")
    
    def get_current_mode(self) -> str:
        """Get current operating mode"""
        with self.mode_lock:
            return self.current_mode
    
    def switch_mode(self, new_mode: str) -> Dict[str, Any]:
        """Switch between demo and real modes"""
        if new_mode not in ['demo', 'real']:
            return {
                'success': False,
                'error': 'Invalid mode. Must be "demo" or "real"'
            }
        
        with self.mode_lock:
            old_mode = self.current_mode
            self.current_mode = new_mode
            
            # Update database
            self.db.update_settings(current_mode=new_mode)
            
            # Notify listeners
            self._notify_mode_change(old_mode, new_mode)
            
            print(f"Mode switched: {old_mode.upper()} -> {new_mode.upper()}")
            
            return {
                'success': True,
                'old_mode': old_mode,
                'new_mode': new_mode,
                'message': f'Switched to {new_mode.upper()} mode',
                'timestamp': datetime.now().isoformat()
            }
    
    def is_demo_mode(self) -> bool:
        """Check if currently in demo mode"""
        return self.get_current_mode() == 'demo'
    
    def is_real_mode(self) -> bool:
        """Check if currently in real attack mode"""
        return self.get_current_mode() == 'real'
    
    def add_mode_listener(self, callback):
        """Add a callback to be notified of mode changes"""
        self.mode_listeners.append(callback)
    
    def remove_mode_listener(self, callback):
        """Remove a mode change listener"""
        if callback in self.mode_listeners:
            self.mode_listeners.remove(callback)
    
    def _notify_mode_change(self, old_mode: str, new_mode: str):
        """Notify all listeners of mode change"""
        for callback in self.mode_listeners:
            try:
                callback(old_mode, new_mode)
            except Exception as e:
                print(f"Mode listener error: {e}")
    
    def get_mode_info(self) -> Dict[str, Any]:
        """Get detailed mode information"""
        mode = self.get_current_mode()
        
        if mode == 'demo':
            return {
                'mode': 'demo',
                'title': 'Demo Mode Active',
                'description': 'Simulated attacks for demonstration and learning',
                'features': [
                    'Realistic attack simulation',
                    'Safe environment testing',
                    'Dashboard feature demonstration',
                    'No real network impact'
                ],
                'color': '#f59e0b',  # amber
                'icon': ''
            }
        else:
            return {
                'mode': 'real',
                'title': 'Real Attack Mode Active',
                'description': 'Live attack detection and deception-based defense',
                'features': [
                    'Real attacker detection',
                    'Honeypot deployment',
                    'Deception-based defense',
                    'Automated response'
                ],
                'color': '#dc2626',  # red
                'icon': ''
            }
    
    def validate_event_mode(self, event_mode: str) -> bool:
        """Validate that an event belongs to the current mode"""
        current = self.get_current_mode()
        
        # In demo mode, only accept demo events
        if current == 'demo' and event_mode != 'demo':
            return False
        
        # In real mode, accept real and honeypot events, but not demo
        if current == 'real' and event_mode == 'demo':
            return False
        
        return True
    
    def get_dashboard_filter(self) -> Dict[str, Any]:
        """Get filter parameters for dashboard queries"""
        mode = self.get_current_mode()
        
        if mode == 'demo':
            return {
                'mode_filter': 'demo',
                'show_simulated': True,
                'show_real': False,
                'show_honeypot': False
            }
        else:
            return {
                'mode_filter': ['real', 'honeypot'],
                'show_simulated': False,
                'show_real': True,
                'show_honeypot': True
            }
    
    def should_process_event(self, event_source: str) -> bool:
        """Determine if an event should be processed based on current mode"""
        current_mode = self.get_current_mode()
        
        # Demo mode: only process simulated events
        if current_mode == 'demo':
            return event_source in ['simulator', 'demo']
        
        # Real mode: process real and honeypot events, not simulated
        if current_mode == 'real':
            return event_source in ['real', 'honeypot', 'detection', 'deception']
        
        return False
    
    def get_mode_statistics(self) -> Dict[str, Any]:
        """Get statistics for the current mode"""
        mode = self.get_current_mode()

        if mode == 'demo':
            stats = self.db.get_dashboard_stats(mode='demo')
        else:
            real_stats = self.db.get_dashboard_stats(mode='real')
            honeypot_stats = self.db.get_dashboard_stats(mode='honeypot')
            stats = {
                'total_attacks': real_stats.get('total_attacks', 0) + honeypot_stats.get('total_attacks', 0),
                'blocked_ips': real_stats.get('blocked_ips', 0),
                'honeypot_sessions': honeypot_stats.get('honeypot_sessions', 0),
                'mutations': real_stats.get('mutations', 0),
                'top_attackers': real_stats.get('top_attackers', [])
            }

        # Add mode-specific context
        stats['current_mode'] = mode
        stats['mode_info'] = self.get_mode_info()
        
        if mode == 'demo':
            stats['data_source'] = 'Simulated attack data for demonstration'
        else:
            stats['data_source'] = 'Real attack detection and honeypot interactions'
        
        return stats
    
    def set_mode(self, mode: str) -> bool:
        """Set mode directly (used by other components)"""
        result = self.switch_mode(mode)
        return result['success']