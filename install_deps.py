import subprocess, sys

# Auto-fix missing deps for pymobiledevice3 remote tunneld
cmd = [sys.executable, '-m', 'pymobiledevice3', 'remote', 'tunneld']
max_attempts = 20
for attempt in range(max_attempts):
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=10)
    err = result.stderr
    if 'No module named' in err:
        mod = err.split("No module named '")[1].split("'")[0].split('.')[0]
        pkg_map = {'cv2': 'opencv-python', 'PIL': 'Pillow', 'yaml': 'pyyaml', 'usb': 'pyusb'}
        pkg = pkg_map.get(mod, mod)
        print(f"Fix {attempt+1}: Installing {pkg}")
        subprocess.run([sys.executable, '-m', 'pip', 'install', pkg, '-q'], capture_output=True)
    elif 'requires admin' in err.lower() or 'permission' in err.lower() or 'access' in err.lower():
        print(f"After {attempt} fixes: Admin/permission required!")
        print(err[-300:])
        break
    elif result.returncode == 0 or 'Traceback' not in err:
        print(f"After {attempt} fixes: tunneld ready!")
        print("STDOUT:", result.stdout[:300])
        print("STDERR:", result.stderr[:300])
        break
    else:
        print(f"After {attempt} fixes - other error:")
        print(err[-400:])
        break
