#!/usr/bin/env python3
"""
AegisMTD Honeypot Startup Script
Starts the appropriate honeypot service based on environment variable
"""

import os
import sys
import time
from honeypots.web_honeypot import WebHoneypot
from honeypots.shell_honeypot import ShellHoneypot
from database.models import Database

def main():
    honeypot_type = os.environ.get('HONEYPOT_TYPE', 'web').lower()
    
    print(f"🍯 Starting {honeypot_type} honeypot...")
    
    # Initialize database connection
    try:
        db = Database()
        print("✅ Database connection established")
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        db = None
    
    if honeypot_type == 'web':
        # Start web honeypot
        honeypot = WebHoneypot(database=db)
        try:
            honeypot.run(host='0.0.0.0', port=8080, debug=False)
        except KeyboardInterrupt:
            print("\n🛑 Web honeypot stopped")
    
    elif honeypot_type == 'ssh':
        # Start SSH honeypot
        honeypot = ShellHoneypot(database=db, port=2222)
        try:
            honeypot.start_server()
        except KeyboardInterrupt:
            print("\n🛑 SSH honeypot stopped")
            honeypot.stop_server()
    
    else:
        print(f"❌ Unknown honeypot type: {honeypot_type}")
        sys.exit(1)

if __name__ == '__main__':
    main()