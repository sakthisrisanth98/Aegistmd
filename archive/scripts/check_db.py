import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'backend'))

from database.models import Database
from datetime import datetime

db = Database()
attacks = db.get_attacks(limit=10)
print('Sample attacks with timestamps:')
for a in attacks:
    created = datetime.fromisoformat(a['created_at'].replace('Z', '+00:00'))
    print(f"{a['mode']}: {a['attack_type']} from {a['source_ip']} at {created}")

print('\nMode counts:')
modes = {}
for a in attacks:
    mode = a['mode']
    modes[mode] = modes.get(mode, 0) + 1

for mode, count in modes.items():
    print(f"{mode}: {count}")

print('\nBlocked IPs:')
blocked = db.get_blocked_ips()
for ip in blocked[:10]:
    print(f"{ip['ip']}: {ip['reason']}")

demo_ips = [
    '45.142.212.61', '185.220.101.32', '103.253.145.28',
    '91.219.237.244', '194.67.93.18', '177.54.144.66',
    '23.129.64.218'
]

print(f'\nDemo IPs found in attacks: {len([a for a in attacks if a["source_ip"] in demo_ips])}')
print(f'Demo IPs found in blocked: {len([ip for ip in blocked if ip["ip"] in demo_ips])}')

# Check if honeypots are running
print('\nChecking honeypot status...')
try:
    from core.deception_controller import DeceptionController
    dc = DeceptionController(db)
    print(f'Honeypots running: {len(dc.active_honeypots)}')
except Exception as e:
    print(f'Error checking honeypots: {e}')