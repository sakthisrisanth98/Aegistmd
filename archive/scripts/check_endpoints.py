print('Testing app.py')
from app import create_app
app = create_app()
client = app.test_client()
endpoints = ['/api/dashboard/summary', '/api/summary', '/api/status', '/api/attack-trend', '/api/threat-globe']
for e in endpoints:
    res = client.get(e)
    print(f"app.py: {e} -> {res.status_code} -> {res.get_json()}")

print('\nTesting app_simple.py')
import app_simple
app2 = app_simple.app
client2 = app2.test_client()
for e in endpoints:
    res = client2.get(e)
    print(f"app_simple.py: {e} -> {res.status_code} -> {res.get_json()}")

print('\nTesting app_dual_mode.py')
import app_dual_mode
app3 = app_dual_mode.app
client3 = app3.test_client()
for e in endpoints:
    res = client3.get(e)
    print(f"app_dual_mode.py: {e} -> {res.status_code} -> {res.get_json()}")
