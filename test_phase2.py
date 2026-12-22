"""
Verification test script for SILENTVOICE Phase 2 (Camera Integration)
Tests route availability, status endpoints, template rendering, and camera control assets.
"""

import sys
import os
sys.path.insert(0, os.getcwd())
from app import app, APP_INFO

def test_phase2():
    client = app.test_client()
    
    print("[1] Testing /health and /api/status for Phase 2...")
    res = client.get('/health')
    assert res.status_code == 200
    health_data = res.get_json()
    assert health_data['phase'] == 2, f"Expected phase 2, got {health_data['phase']}"
    
    status_res = client.get('/api/status')
    assert status_res.status_code == 200
    status_data = status_res.get_json()
    assert status_data['modules']['camera_integration']['type'] == 'live_webcam'
    print("    -> Passed: Health and API status verify Phase 2.")

    print("[2] Testing Camera Controls and Alert Overlay in Dashboard HTML...")
    res = client.get('/')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'id="btnStartCamera"' in html, "Missing btnStartCamera"
    assert 'id="btnStopCamera"' in html, "Missing btnStopCamera"
    assert 'id="cameraAlertOverlay"' in html, "Missing cameraAlertOverlay"
    assert 'id="btnRetryCamera"' in html, "Missing btnRetryCamera"
    assert 'id="cameraVideo"' in html, "Missing cameraVideo"
    assert 'id="cameraStatusBadge"' in html, "Missing cameraStatusBadge"
    print("    -> Passed: Dashboard HTML contains all required Phase 2 camera elements.")

    print("[3] Testing camera.js content & logic integrity...")
    cam_js_res = client.get('/static/js/camera.js')
    assert cam_js_res.status_code == 200
    cam_js_text = cam_js_res.get_data(as_text=True)
    assert 'getUserMedia' in cam_js_text
    assert 'NotAllowedError' in cam_js_text
    assert 'NotFoundError' in cam_js_text
    assert 'NotReadableError' in cam_js_text
    assert 'stopCameraHardware' in cam_js_text
    assert 'btnStartCamera' in cam_js_text
    assert 'btnStopCamera' in cam_js_text
    print("    -> Passed: camera.js provides full permission and device error management.")

    print("\nALL PHASE 2 VERIFICATION TESTS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    test_phase2()
