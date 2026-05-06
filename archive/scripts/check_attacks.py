import sys, os
sys.path.append(os.path.join(os.getcwd(), 'backend'))
from database.models import Database
db = Database()
attacks = db.get_attacks()
demo_ips = ['45.142.212.61', '185.220.101.32', '103.253.145.28', '91.219.237.244', '194.67.93.18', '177.54.144.66', '23.129.64.218', '202.134.4.210', '41.77.136.250']
remaining_demo = [a for a in attacks if a['source_ip'] in demo_ips]
print(f'Total attacks: {len(attacks)}')
print(f'Attacks from demo IPs remaining: {len(remaining_demo)}')
if remaining_demo:
    print('Sample remaining demo attacks:')
    for a in remaining_demo[:3]:
        print(f'{a["source_ip"]}: {a["attack_type"]}')