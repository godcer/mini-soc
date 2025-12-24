import httpx
import time
import os
import subprocess
import sys

BASE_URL = "http://127.0.0.1:8000"
LOG_FILE = "logs/auth.log"

def wait_for_api():
    for _ in range(10):
        try:
            httpx.get(f"{BASE_URL}/api/stats")
            return True
        except:
            time.sleep(1)
    return False

def simulate_attack():
    print("Simulating Brute Force Attack...")
    with open(LOG_FILE, "a") as f:
        # 6 failures (Threshold is 5)
        for i in range(6):
            f.write(f"Failed password for invalid user hacker from 192.168.1.100 port {1000+i} ssh2\n")
            f.flush()
            time.sleep(0.1)

def verify_results():
    print("Checking for Alerts...")
    time.sleep(2) # Allow processing time
    
    try:
        resp = httpx.get(f"{BASE_URL}/api/alerts")
        alerts = resp.json()
        print(f"Alerts Found: {len(alerts)}")
        
        brute_force = next((a for a in alerts if a['rule_id'] == 'AUTH_01'), None)
        
        if brute_force:
            print("PASS: Brute Force Alert Detected!")
            print(f"Details: {brute_force['description']}")
        else:
            print("FAIL: Brute Force Alert NOT found.")
            
    except Exception as e:
        print(f"Error checking API: {e}")

if __name__ == "__main__":
    # Ensure log dir exists
    if not os.path.exists("logs"):
        os.makedirs("logs")
        
    print("Starting Server...")
    # Start server in separate process
    server = subprocess.Popen([sys.executable, "-m", "uvicorn", "src.main:app", "--port", "8000"],
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    
    try:
        if wait_for_api():
            print("Server is UP.")
            simulate_attack()
            verify_results()
        else:
            print("Server failed to start.")
            out, err = server.communicate(timeout=1)
            print(out.decode(), err.decode())
            
    finally:
        server.terminate()
        server.wait()
