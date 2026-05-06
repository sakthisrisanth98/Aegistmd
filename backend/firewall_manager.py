"""
AegisMTD - Firewall Manager
IP blocking and firewall rule management
"""

import subprocess
import platform
from datetime import datetime

class FirewallManager:
    """Manages IP blocking and firewall rules"""
    
    def __init__(self):
        self.blocked_ips = set()
        self.system = platform.system().lower()
        
    def block_ip(self, ip):
        """Block an IP address"""
        if ip in self.blocked_ips:
            return False
            
        try:
            if self.system == 'windows':
                self._block_ip_windows(ip)
            else:
                self._block_ip_linux(ip)
            
            self.blocked_ips.add(ip)
            print(f"[FirewallManager] Blocked IP: {ip}")
            return True
            
        except Exception as e:
            print(f"[FirewallManager] Error blocking {ip}: {e}")
            return False
    
    def unblock_ip(self, ip):
        """Unblock an IP address"""
        if ip not in self.blocked_ips:
            return False
            
        try:
            if self.system == 'windows':
                self._unblock_ip_windows(ip)
            else:
                self._unblock_ip_linux(ip)
            
            self.blocked_ips.remove(ip)
            print(f"[FirewallManager] Unblocked IP: {ip}")
            return True
            
        except Exception as e:
            print(f"[FirewallManager] Error unblocking {ip}: {e}")
            return False
    
    def _block_ip_windows(self, ip):
        """Block IP on Windows using netsh"""
        rule_name = f"AegisMTD_Block_{ip.replace('.', '_')}"
        cmd = f'netsh advfirewall firewall add rule name="{rule_name}" dir=in action=block remoteip={ip}'
        subprocess.run(cmd, shell=True, capture_output=True)
    
    def _unblock_ip_windows(self, ip):
        """Unblock IP on Windows"""
        rule_name = f"AegisMTD_Block_{ip.replace('.', '_')}"
        cmd = f'netsh advfirewall firewall delete rule name="{rule_name}"'
        subprocess.run(cmd, shell=True, capture_output=True)
    
    def _block_ip_linux(self, ip):
        """Block IP on Linux using iptables"""
        cmd = f'iptables -A INPUT -s {ip} -j DROP'
        subprocess.run(cmd, shell=True, capture_output=True)
    
    def _unblock_ip_linux(self, ip):
        """Unblock IP on Linux"""
        cmd = f'iptables -D INPUT -s {ip} -j DROP'
        subprocess.run(cmd, shell=True, capture_output=True)
    
    def get_blocked_ips(self):
        """Get list of blocked IPs"""
        return list(self.blocked_ips)
    
    def is_blocked(self, ip):
        """Check if IP is blocked"""
        return ip in self.blocked_ips