"""
AegisMTD - Real Honeypot System
Deploys actual honeypots that respond to real attackers
"""

import socket
import threading
import subprocess
import time
from datetime import datetime

class RealHoneypotSystem:
    def __init__(self, database, geoip_service):
        self.db = database
        self.geoip = geoip_service
        self.active_honeypots = {}
        self.running = False
    
    def start_honeypots(self):
        """Start real honeypots on various ports"""
        self.running = True
        
        # Start different honeypot services
        honeypots = [
            (2222, self._ssh_honeypot),      # Fake SSH
            (8080, self._web_honeypot),      # Fake web admin
            (2121, self._ftp_honeypot),      # Fake FTP
            (2323, self._telnet_honeypot),   # Fake Telnet
            (3306, self._mysql_honeypot),    # Fake MySQL
        ]
        
        for port, handler in honeypots:
            thread = threading.Thread(target=self._start_honeypot_service, 
                                    args=(port, handler), daemon=True)
            thread.start()
            print(f"[RealHoneypot] Started honeypot on port {port}")
    
    def _start_honeypot_service(self, port, handler):
        """Start a honeypot service on specified port"""
        try:
            server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            server_socket.bind(('0.0.0.0', port))
            server_socket.listen(5)
            
            self.active_honeypots[port] = server_socket
            
            while self.running:
                try:
                    client_socket, address = server_socket.accept()
                    client_ip = address[0]
                    
                    # Log honeypot hit
                    self._log_honeypot_hit(client_ip, port, f"Connection to port {port}")
                    
                    # Handle the connection
                    threading.Thread(target=handler, 
                                   args=(client_socket, client_ip), daemon=True).start()
                    
                except Exception as e:
                    if self.running:
                        print(f"[RealHoneypot] Port {port} error: {e}")
                        
        except Exception as e:
            print(f"[RealHoneypot] Failed to start honeypot on port {port}: {e}")
    
    def _ssh_honeypot(self, client_socket, client_ip):
        """Fake SSH honeypot"""
        try:
            # Send SSH banner
            client_socket.send(b"SSH-2.0-OpenSSH_7.4\\r\\n")
            
            # Wait for client response
            data = client_socket.recv(1024).decode('utf-8', errors='ignore')
            self._log_honeypot_hit(client_ip, 2222, f"SSH attempt: {data[:100]}")
            
            # Send fake login prompt
            client_socket.send(b"login: ")
            username = client_socket.recv(1024).decode('utf-8', errors='ignore').strip()
            
            client_socket.send(b"Password: ")
            password = client_socket.recv(1024).decode('utf-8', errors='ignore').strip()
            
            # Log credentials
            self._log_honeypot_hit(client_ip, 2222, f"SSH login attempt: {username}:{password}")
            
            # Send fake shell
            client_socket.send(b"\\r\\n$ ")
            
            # Capture commands
            while True:
                command = client_socket.recv(1024).decode('utf-8', errors='ignore').strip()
                if not command:
                    break
                    
                self._log_honeypot_hit(client_ip, 2222, f"SSH command: {command}")
                
                # Send fake responses
                if command == 'ls':
                    client_socket.send(b"bin  etc  home  usr  var\\r\\n$ ")
                elif command == 'whoami':
                    client_socket.send(b"root\\r\\n$ ")
                elif 'cat' in command:
                    client_socket.send(b"Permission denied\\r\\n$ ")
                else:
                    client_socket.send(b"Command not found\\r\\n$ ")
                    
        except Exception as e:
            pass
        finally:
            client_socket.close()
    
    def _web_honeypot(self, client_socket, client_ip):
        """Fake web admin honeypot"""
        try:
            # Receive HTTP request
            request = client_socket.recv(4096).decode('utf-8', errors='ignore')
            self._log_honeypot_hit(client_ip, 8080, f"HTTP request: {request[:200]}")
            
            # Send fake admin panel
            response = """HTTP/1.1 200 OK\\r
Content-Type: text/html\\r
\\r
<!DOCTYPE html>
<html>
<head><title>Admin Panel</title></head>
<body>
<h1>🚨 HONEYPOT DETECTED 🚨</h1>
<p>Your IP """ + client_ip + """ has been logged and blocked.</p>
<p>All activities are monitored by AegisMTD.</p>
<form>
<input type="text" placeholder="Username" name="user">
<input type="password" placeholder="Password" name="pass">
<button>Login</button>
</form>
</body>
</html>"""
            
            client_socket.send(response.encode())
            
        except Exception as e:
            pass
        finally:
            client_socket.close()
    
    def _ftp_honeypot(self, client_socket, client_ip):
        """Fake FTP honeypot"""
        try:
            # Send FTP welcome
            client_socket.send(b"220 FTP Server ready\\r\\n")
            
            while True:
                command = client_socket.recv(1024).decode('utf-8', errors='ignore').strip()
                if not command:
                    break
                    
                self._log_honeypot_hit(client_ip, 2121, f"FTP command: {command}")
                
                if command.startswith('USER'):
                    client_socket.send(b"331 Password required\\r\\n")
                elif command.startswith('PASS'):
                    client_socket.send(b"530 Login incorrect\\r\\n")
                elif command.startswith('QUIT'):
                    client_socket.send(b"221 Goodbye\\r\\n")
                    break
                else:
                    client_socket.send(b"500 Unknown command\\r\\n")
                    
        except Exception as e:
            pass
        finally:
            client_socket.close()
    
    def _telnet_honeypot(self, client_socket, client_ip):
        """Fake Telnet honeypot"""
        try:
            client_socket.send(b"\\r\\nUbuntu 20.04 LTS\\r\\nlogin: ")
            
            username = client_socket.recv(1024).decode('utf-8', errors='ignore').strip()
            client_socket.send(b"Password: ")
            password = client_socket.recv(1024).decode('utf-8', errors='ignore').strip()
            
            self._log_honeypot_hit(client_ip, 2323, f"Telnet login: {username}:{password}")
            
            client_socket.send(b"Login incorrect\\r\\nlogin: ")
            
        except Exception as e:
            pass
        finally:
            client_socket.close()
    
    def _mysql_honeypot(self, client_socket, client_ip):
        """Fake MySQL honeypot"""
        try:
            # Send MySQL handshake
            handshake = b"\\x0a5.7.0-honeypot\\x00\\x01\\x00\\x00\\x00"
            client_socket.send(handshake)
            
            # Wait for login attempt
            data = client_socket.recv(1024)
            self._log_honeypot_hit(client_ip, 3306, f"MySQL connection attempt")
            
            # Send access denied
            client_socket.send(b"\\x17\\x00\\x00\\x02\\xff\\x15\\x04Access denied")
            
        except Exception as e:
            pass
        finally:
            client_socket.close()
    
    def _log_honeypot_hit(self, ip, port, details):
        """Log honeypot interaction"""
        try:
            geo = self.geoip.lookup(ip)
            
            # Log to database
            self.db.log_honeypot_interaction(ip, details, f'port_{port}')
            self.db.log_attack(ip, 'honeypot_hit', 'HIGH', f'port_{port}')
            
            print(f"🍯 REAL HONEYPOT HIT: {ip} ({geo.get('country', 'Unknown')}) -> Port {port}: {details[:50]}")
            
        except Exception as e:
            print(f"[RealHoneypot] Logging error: {e}")
    
    def stop_honeypots(self):
        """Stop all honeypots"""
        self.running = False
        for port, socket in self.active_honeypots.items():
            try:
                socket.close()
                print(f"[RealHoneypot] Stopped honeypot on port {port}")
            except:
                pass
        self.active_honeypots.clear()
    
    def get_honeypot_stats(self):
        """Get honeypot statistics"""
        try:
            logs = self.db.get_honeypot_logs(limit=1000)
            return {
                'total_hits': len(logs),
                'unique_ips': len(set([log['ip'] for log in logs])),
                'active_honeypots': len(self.active_honeypots)
            }
        except Exception as e:
            print(f"[RealHoneypot] Stats error: {e}")
            return {'total_hits': 0, 'unique_ips': 0, 'active_honeypots': 0}