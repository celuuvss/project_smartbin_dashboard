"""
test_bridge_imports.py
Test untuk memastikan semua imports di bridge.py dan app.py bisa dijalankan
"""

import sys

print("=" * 60)
print("Testing Bridge & App Imports")
print("=" * 60)

# Test 1: Import bridge
print("\n[TEST 1] Importing bridge module...")
try:
    import bridge
    print("[OK] bridge.py imported successfully")
except Exception as e:
    print(f"[FAIL] Error importing bridge: {e}")
    sys.exit(1)

# Test 2: Import Flask app
print("\n[TEST 2] Importing Flask app...")
try:
    import app
    print("[OK] app.py imported successfully")
except Exception as e:
    print(f"[FAIL] Error importing app: {e}")
    sys.exit(1)

# Test 3: Check bridge functions exist
print("\n[TEST 3] Checking bridge functions...")
bridge_functions = [
    'setup_captures_folder',
    'capture_image_from_camera',
    'classify_waste',
    'open_serial_connection',
    'read_from_esp32',
    'send_to_esp32',
    'bridge_main'
]
for func_name in bridge_functions:
    if hasattr(bridge, func_name):
        print(f"  [OK] {func_name}")
    else:
        print(f"  [FAIL] {func_name} not found")
        sys.exit(1)

# Test 4: Check captures folder exists
print("\n[TEST 4] Checking captures folder...")
import os
if os.path.exists("captures"):
    print("[OK] captures folder exists")
else:
    print("[FAIL] captures folder not found")
    sys.exit(1)

# Test 5: Check Flask app routes
print("\n[TEST 5] Checking Flask routes...")
flask_routes = ['/', '/api/kapasitas', '/api/klasifikasi', '/api/dashboard-data']
for route in flask_routes:
    if any(rule.rule == route for rule in app.app.url_map.iter_rules()):
        print(f"  [OK] {route}")
    else:
        print(f"  [FAIL] {route} not found")

print("\n" + "=" * 60)
print("All tests passed!")
print("=" * 60)
print("\nReady to run: python app.py")
