import requests

URL = "http://127.0.0.1:8001/"

try:
    r = requests.get(URL)
    if r.status_code == 200:
        print("SUCCESS: Frontend is serving.")
        if "<title>LOD Cloud Visualization</title>" in r.text:
            print("SUCCESS: Correct index.html served.")
        else:
            print("FAILURE: index.html content mismatch.")
    else:
        print(f"FAILURE: Server returned {r.status_code}")
except Exception as e:
    print(f"FAILURE: Connection error: {e}")
