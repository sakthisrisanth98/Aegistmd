import sys
import os
sys.path.append(os.path.join(os.getcwd(), 'backend'))

from database.models import Database

db = Database()
settings = db.get_settings()
print('Current settings:', settings)

# Check recent attacks
attacks = db.get_attacks(limit=5)
print('\nRecent attacks:')
for a in attacks:
    print(f"{a['created_at']}: {a['mode']} - {a['attack_type']} from {a['source_ip']}")