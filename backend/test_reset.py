import requests
import time

BASE_URL = "http://127.0.0.1:8001"

def test_reset():
    print("Testing /reset endpoint...")
    
    # Check current state
    r = requests.get(f"{BASE_URL}/graph")
    initial_count = len(r.json()['nodes'])
    print(f"Initial nodes: {initial_count}")
    
    if initial_count == 0:
        print("Database empty. Adding a node...")
        requests.post(f"{BASE_URL}/crawl", json={"url": "https://example.com", "duration": 1})
        time.sleep(2)
    
    # Reset
    print("Calling /reset...")
    r = requests.delete(f"{BASE_URL}/reset")
    print(f"Reset response: {r.status_code} - {r.text}")
    
    # Check again
    r = requests.get(f"{BASE_URL}/graph")
    final_count = len(r.json()['nodes'])
    print(f"Final nodes: {final_count}")
    
    if final_count == 0:
        print("SUCCESS: Database cleared.")
    else:
        print("FAILURE: Database not cleared.")

if __name__ == "__main__":
    test_reset()
