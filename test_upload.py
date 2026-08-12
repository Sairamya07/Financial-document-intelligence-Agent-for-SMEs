import requests
import sys

url = "http://127.0.0.1:8000/api/upload"
files = {'file': ('test.csv', 'Date,Revenue,Expenses\n2026-01-01,10000,8000', 'text/csv')}

try:
    r = requests.post(url, files=files)
    print("Status code:", r.status_code)
    print("Response:", r.json())
except Exception as e:
    print("Error:", e)
    sys.exit(1)
cls = 0 if r.status_code in [200, 201] else 1
sys.exit(cls)
