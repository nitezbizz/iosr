"""
Test if tidevice relay works for port forwarding (doesn't need developer images).
This just forwards a local port to a port on the device.
"""
import subprocess
import sys
import time
import urllib.request

# Test: can tidevice relay forward ports?
print("Testing tidevice relay...")
proc = subprocess.Popen(
    [sys.executable, '-m', 'tidevice', 'relay', '8100', '8100'],
    stdout=subprocess.PIPE, stderr=subprocess.PIPE
)
time.sleep(3)

# Check if process is still running
if proc.poll() is not None:
    print(f"tidevice relay exited with code: {proc.poll()}")
    print("STDERR:", proc.stderr.read().decode()[:500])
else:
    print("tidevice relay is running! Port forwarding works.")
    
    # Try to connect to WDA
    try:
        resp = urllib.request.urlopen('http://127.0.0.1:8100/status', timeout=5)
        print(f"WDA Status: {resp.read().decode()[:300]}")
    except Exception as e:
        print(f"Could not connect to WDA: {e}")
        print("(WDA may not be running on the device)")
    
    proc.terminate()
