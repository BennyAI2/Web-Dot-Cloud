import requests
import time

BASE_URL = "http://127.0.0.1:8001"

def test_source_flag():
    print("Testing is_source flag...")
    
    # Reset
    requests.delete(f"{BASE_URL}/reset")
    
    # Crawl
    start_url = "https://example.com"
    print(f"Crawling {start_url}...")
    requests.post(f"{BASE_URL}/crawl", json={"url": start_url, "duration": 2})
    time.sleep(3)
    
    # Get Graph
    r = requests.get(f"{BASE_URL}/graph")
    data = r.json()
    
    found = False
    for node in data['nodes']:
        if node['id'] == start_url:
            print(f"Found start node: {node}")
            found = True
            if node.get('is_source'):
                print("SUCCESS: is_source is True/1")
            else:
                print(f"FAILURE: is_source is {node.get('is_source')}")
            break
            
    if not found:
        print("FAILURE: Start node not found in graph.")

if __name__ == "__main__":
    test_source_flag()
