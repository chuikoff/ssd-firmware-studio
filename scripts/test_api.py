import os
import sys

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, BASE_DIR)

import urllib.request
import json
import threading
import time
import uvicorn

def run_test(port=18089):
    base_url = f"http://127.0.0.1:{port}"
    print("\n--- 1. Testing GET /api/version & /api/disks ---")
    with urllib.request.urlopen(urllib.request.Request(f"{base_url}/api/version"), timeout=5) as r:
        ver = json.loads(r.read().decode('utf-8'))
        assert ver.get("version"), ver
        print(f"Version: {ver['version']}")

    req = urllib.request.Request(f"{base_url}/api/disks")
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read().decode('utf-8'))
        assert "disks" in data and isinstance(data["disks"], list), data
        print(f"Disks count: {len(data['disks'])}")
        for d in data['disks']:
            print(f"  * Disk {d['number']}: {d['name']} ({d['size_formatted']}, {d['bus_type']}) [System: {d['is_system']}]")

    print("\n--- 2. Testing POST /api/detect/manual & /api/firmwares ---")
    manual_payload = json.dumps({
        "raw_text": "Controller : MAS0902\nFlashID: 0xec,0x1e,0x98,0x3f\nNAND string : K9AFGD8H0M\n"
    }).encode('utf-8')
    req = urllib.request.Request(f"{base_url}/api/detect/manual", data=manual_payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=5) as r:
        manual = json.loads(r.read().decode('utf-8'))
        assert manual.get("success") and manual["data"]["vendor"] == "Maxio", manual

    payload = json.dumps({
        "detection": {
            "controller": "PS3111-S11",
            "flash_desc": "Toshiba BiCS3 64L TLC",
            "fw_version": "SBFG61.2"
        }
    }).encode('utf-8')
    req = urllib.request.Request(f"{base_url}/api/firmwares", data=payload, headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(req, timeout=10) as r:
        data = json.loads(r.read().decode('utf-8'))
        fw_list = data.get('firmwares', [])
        assert len(fw_list) > 0, data
        print(f"Matched firmwares count: {len(fw_list)}")
        for f in fw_list[:3]:
            print(f"  * [{f.get('badge')}] {f['filename']} ({f['size_str']}) -> {f.get('target_nand')}")

    print("\n--- 3. Testing Static UI Assets & Traversal Protection ---")
    for path in ["/", "/style.css", "/app.js"]:
        req = urllib.request.Request(f"{base_url}{path}")
        with urllib.request.urlopen(req, timeout=5) as r:
            body = r.read()
            assert r.status == 200 and len(body) > 0, path
            print(f"Asset {path}: HTTP {r.status}, Length: {len(body)}")

    with urllib.request.urlopen(urllib.request.Request(f"{base_url}/..%5cserver.py"), timeout=5) as r:
        body = r.read().decode('utf-8', errors='replace')
        assert "FastAPI" not in body and "<html" in body.lower(), "Path traversal leaked server.py!"

    print("\n[ALL TESTS PASSED SUCCESSFULLY!]")

if __name__ == "__main__":
    from server import app
    test_port = 18089
    config = uvicorn.Config(app, host="127.0.0.1", port=test_port, log_level="error")
    server = uvicorn.Server(config)
    
    t = threading.Thread(target=server.run, daemon=True)
    t.start()
    time.sleep(1.5)
    
    try:
        run_test(test_port)
    finally:
        server.should_exit = True
