import sys, os
sys.path.insert(0, os.path.abspath('.'))
from app import app

client = app.test_client()
res = client.get('/location/talasa?partial=1')
print("Status:", res.status_code)
html = res.data.decode('utf-8')
# Print the section with loc-personnel-list
start = html.find('loc-personnel-list')
if start != -1:
    print(html[start-50:start+2000])

