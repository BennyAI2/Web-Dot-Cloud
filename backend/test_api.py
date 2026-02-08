import requests
import time

BASE_URL = "http://127.0.0.1:8000"

def test_api():
    print("Testing API...")
    
    # 1. Initial Graph (should be empty or have previous data)
    try:
        r = requests.get(f"{BASE_URL}/graph")
        if r.status_code == 200:
            data = r.json()
            print(f"Initial Graph: {len(data['nodes'])} nodes, {len(data['links'])} links")
        else:
            print(f"Error getting graph: {r.status_code}")
            return
            
        # 2. Start Crawl
        # Use a reliable URL that is fast to crawl or just a dummy one if we want to test logic
        # Wikipedia is good but might result in many nodes quickly.
        # Let's use example.com for safety/speed.
        payload = {"url": "https://example.com", "duration": 5}
        r = requests.post(f"{BASE_URL}/crawl", json=payload)
        if r.status_code == 200:
            print("Crawl started successfully.")
        else:
            print(f"Error starting crawl: {r.status_code} - {r.text}")
            return
            
        # 3. Wait and Poll
        print("Waiting for crawl (5s)...")
        time.sleep(6)
        
        # 4. Check Graph again
        r = requests.get(f"{BASE_URL}/graph")
        if r.status_code == 200:
            data = r.json()
            print(f"Updated Graph: {len(data['nodes'])} nodes, {len(data['links'])} links")
            if len(data['nodes']) > 0:
                print("SUCCESS: Nodes added to graph.")
            else:
                print("WARNING: No nodes added. Crawler might be blocked or failed.")
        else:
            print(f"Error getting graph: {r.status_code}")

    except Exception as e:
        print(f"Exception during test: {e}")

if __name__ == "__main__":
    test_api()
