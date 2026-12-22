"""
Verification test script for SILENTVOICE Phase 3 (MediaPipe Hand Landmark Detection)
Tests route availability, status endpoints, template rendering, and landmark detection assets.
"""

import sys
import os
sys.path.insert(0, os.getcwd())
from app import app, APP_INFO

def test_phase3():
    client = app.test_client()
    
    print("[1] Testing /health and /api/status for Phase 3...")
    res = client.get('/health')
    assert res.status_code == 200
    health_data = res.get_json()
    assert health_data['phase'] == 3, f"Expected phase 3, got {health_data['phase']}"
    
    status_res = client.get('/api/status')
    assert status_res.status_code == 200
    status_data = status_res.get_json()
    assert status_data['modules']['hand_landmark_detection']['status'] == 'active'
    assert status_data['modules']['hand_landmark_detection']['max_hands'] == 1
    assert status_data['modules']['sign_recognition_ml']['status'] == 'placeholder'
    print("    -> Passed: Health and API status verify Phase 3 (MediaPipe 1-Hand active, classifier placeholder).")

    print("[2] Testing MediaPipe Landmark Elements in Dashboard HTML...")
    res = client.get('/')
    assert res.status_code == 200
    html = res.get_data(as_text=True)
    assert 'id="landmarkCanvas"' in html, "Missing landmarkCanvas"
    assert 'id="handDetectionBadge"' in html, "Missing handDetectionBadge"
    assert 'id="handDetectionText"' in html, "Missing handDetectionText"
    assert 'mediapipe/hands/hands.js' in html, "Missing MediaPipe hands.js script tag"
    print("    -> Passed: Dashboard HTML contains all required Phase 3 elements.")

    print("[3] Testing hand_detector.js content & logic integrity...")
    detector_res = client.get('/static/js/hand_detector.js')
    assert detector_res.status_code == 200
    detector_text = detector_res.get_data(as_text=True)
    assert 'HandLandmarkDetector' in detector_text
    assert 'HAND_CONNECTIONS' in detector_text
    assert 'maxNumHands: 1' in detector_text
    assert 'onHandDetected' in detector_text
    assert 'onNoHandDetected' in detector_text
    assert 'onLandmarks' in detector_text  # Extension hook
    assert 'drawHand' in detector_text
    print("    -> Passed: hand_detector.js exports detection class and 21-point drawing routine.")

    print("[4] Testing static assets HTTP 200...")
    assets = [
        '/static/css/main.css',
        '/static/css/accessibility.css',
        '/static/css/components.css',
        '/static/js/app.js',
        '/static/js/camera.js',
        '/static/js/hand_detector.js',
        '/static/js/accessibility.js',
        '/static/js/language.js',
        '/static/js/speech.js',
        '/static/js/bujji.js',
        '/static/assets/logo.svg'
    ]
    for path in assets:
        r = client.get(path)
        assert r.status_code == 200, f"Failed to fetch {path}: status {r.status_code}"
    print(f"    -> Passed: All {len(assets)} static assets fetched with HTTP 200.")

    print("\nALL PHASE 3 VERIFICATION TESTS PASSED SUCCESSFULLY!")

if __name__ == '__main__':
    test_phase3()
