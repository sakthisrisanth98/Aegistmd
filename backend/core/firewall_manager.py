"""
AegisMTD Firewall Manager
Manages IP blocking and firewall rules
"""

from typing import Dict, Any, List
from datetime import datetime, timedelta

class FirewallManager:
    """Manages firewall rules and IP blocking"""
    
    def __init__(self):
        self.blocked_ips = {}
        self.rate_limited_ips = {}
        
        print(" Firewall Manager initialized")
    
    def block_ip(self, ip: str, block_type: str = 'temporary', reason: str = 'Security threat') -> bool:
        """Block an IP address"""
        try:
            if block_type == 'permanent':
                expires_at = None
            else:
                expires_at = (datetime.now() + timedelta(hours=1)).isoformat()
            
            self.blocked_ips[ip] = {
                'ip': ip,
                'block_type': block_type,
                'reason': reason,
                'blocked_at': datetime.now().isoformat(),
                'expires_at': expires_at,
                'status': 'active'
            }
            
            print(f" Blocked IP {ip} ({block_type}): {reason}")
            return True
            
        except Exception as e:
            print(f" IP blocking error: {e}")
            return False
    
    def unblock_ip(self, ip: str) -> bool:
        """Unblock an IP address"""
        try:
            if ip in self.blocked_ips:
                del self.blocked_ips[ip]
                print(f" Unblocked IP {ip}")
                return True
            
            return False
            
        except Exception as e:
            print(f" IP unblocking error: {e}")
            return False
    
    def rate_limit_ip(self, ip: str, duration_minutes: int = 5) -> bool:
        """Apply rate limiting to an IP"""
        try:
            expires_at = (datetime.now() + timedelta(minutes=duration_minutes)).isoformat()
            
            self.rate_limited_ips[ip] = {
                'ip': ip,
                'limited_at': datetime.now().isoformat(),
                'expires_at': expires_at,
                'requests_allowed': 10  # per minute
            }
            
            print(f" Rate limited IP {ip} for {duration_minutes} minutes")
            return True
            
        except Exception as e:
            print(f" Rate limiting error: {e}")
            return False
    
    def is_ip_blocked(self, ip: str) -> bool:
        """Check if an IP is currently blocked"""
        if ip not in self.blocked_ips:
            return False
        
        block_info = self.blocked_ips[ip]
        
        # Check if temporary block has expired
        if block_info['block_type'] == 'temporary' and block_info['expires_at']:
            expires_at = datetime.fromisoformat(block_info['expires_at'])
            if datetime.now() > expires_at:
                del self.blocked_ips[ip]
                return False
        
        return True
    
    def is_ip_rate_limited(self, ip: str) -> bool:
        """Check if an IP is currently rate limited"""
        if ip not in self.rate_limited_ips:
            return False
        
        limit_info = self.rate_limited_ips[ip]
        expires_at = datetime.fromisoformat(limit_info['expires_at'])
        
        if datetime.now() > expires_at:
            del self.rate_limited_ips[ip]
            return False
        
        return True
    
    def get_blocked_ips(self) -> List[Dict[str, Any]]:
        """Get list of currently blocked IPs"""
        active_blocks = []
        
        for ip, block_info in list(self.blocked_ips.items()):
            if self.is_ip_blocked(ip):
                active_blocks.append(block_info)
        
        return active_blocks
    
    def get_firewall_stats(self) -> Dict[str, Any]:
        """Get firewall statistics"""
        return {
            'blocked_ips': len(self.get_blocked_ips()),
            'rate_limited_ips': len(self.rate_limited_ips),
            'permanent_blocks': len([b for b in self.blocked_ips.values() if b['block_type'] == 'permanent']),
            'temporary_blocks': len([b for b in self.blocked_ips.values() if b['block_type'] == 'temporary'])
        }