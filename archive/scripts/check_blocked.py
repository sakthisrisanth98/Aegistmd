import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from database.models import Database
db = Database()
blocked = db.get_blocked_ips()
print('Remaining blocked IPs:')
for ip in blocked:
    print(f"{ip['ip']}: {ip['reason']}")