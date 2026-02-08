import requests

URL = "http://127.0.0.1:8001"

files = ["style.css", "app.js"]

for f in files:
    try:
        r = requests.get(f"{URL}/{f}")
        if r.status_code == 200:
            print(f"SUCCESS: {f} served.")
        else:
            print(f"FAILURE: {f} returned {r.status_code}")
    except Exception as e:
        print(f"FAILURE: Connection error for {f}: {e}")
