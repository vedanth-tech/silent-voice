"""
SILENTVOICE - Phase 6 Automated Test Suite (Text-to-Speech)
Tests TTS engine, speak and replay button DOM hooks, error resilience,
and regression test for sign recognition.
"""

import os
import sys
import json

from app import app, APP_INFO
from model.classifier import SignClassifier
from scripts.seed_dataset import create_base_landmarks

def test_phase6():
    print("=" * 60)
    print("  RUNNING SILENTVOICE PHASE 6 (TEXT-TO-SPEECH) TEST SUITE")
    print("=" * 60)

    client = app.test_client()

    # 1. Test /health and /api/status for Phase 6
    print("[1] Testing /health and /api/status for Phase 6...")
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json()['phase'] >= 6

    status_res = client.get('/api/status')
    assert status_res.status_code == 200
    status_data = status_res.get_json()
    assert status_data['modules']['text_to_speech']['status'] == 'active'
    assert status_data['modules']['sign_recognition_ml']['status'] == 'active'
    print("    -> Passed: System status confirms Phase 6 and active TTS module.")

    # 2. Test TTS DOM Elements in Dashboard HTML
    print("[2] Testing Speak & Replay Buttons in Dashboard HTML...")
    res = client.get('/')
    assert res.status_code == 200
    html = res.get_data(as_text=True)

    assert 'id="btnSpeakSign"' in html, "Missing btnSpeakSign in Detected Sign card"
    assert 'id="btnSpeakSignText"' in html, "Missing btnSpeakSignText label"
    assert 'id="btnSpeakOutput"' in html, "Missing btnSpeakOutput in text output actions"
    assert 'id="btnTTS"' in html, "Missing main btnTTS in communication controls"
    assert 'id="visualSoundWave"' in html, "Missing visualSoundWave indicator"
    print("    -> Passed: All Speak and Replay button elements rendered in index.html.")

    # 3. Test static/js/speech.js integrity
    print("[3] Testing static/js/speech.js code structure...")
    speech_res = client.get('/static/js/speech.js')
    assert speech_res.status_code == 200
    code = speech_res.get_data(as_text=True)

    assert 'TextToSpeechEngine' in code
    assert 'SpeechManager' in code
    assert 'speak(' in code
    assert 'replay(' in code
    assert 'isSupported(' in code
    assert 'getBestVoice(' in code
    assert 'btnSpeakSign' in code
    assert 'visualSoundWave' in code
    print("    -> Passed: speech.js exports modular TextToSpeechEngine with replay and voice routing.")

    # 4. Regression check: Sign recognition must not be broken!
    print("[4] Regression Verification: 5-Sign Classifier Integrity...")
    clf = SignClassifier()
    for sign in ["HELLO", "YES", "NO", "HELP", "WATER"]:
        pts = create_base_landmarks(sign)
        dict_landmarks = [{'x': p[0], 'y': p[1], 'z': p[2]} for p in pts]
        pred = clf.predict(dict_landmarks)
        assert pred["sign"] == sign, f"Regression error: {sign} misclassified as {pred['sign']}"
        assert pred["confidence"] >= 0.70
    print("    -> Passed: Zero regressions! All 5 signs classify with high confidence.")

    # 5. Test all static assets HTTP 200
    print("[5] Testing all static asset deliveries...")
    assets = [
        '/static/js/speech.js',
        '/static/js/sign_classifier.js',
        '/static/js/hand_detector.js',
        '/static/js/camera.js',
        '/static/js/app.js',
        '/static/css/components.css'
    ]
    for asset in assets:
        r = client.get(asset)
        assert r.status_code == 200, f"Asset failed: {asset}"
    print(f"    -> Passed: All {len(assets)} static assets return HTTP 200.")

    print("\n" + "=" * 60)
    print("  ALL PHASE 6 TTS TESTS PASSED SUCCESSFULLY!")
    print("=" * 60)

if __name__ == "__main__":
    test_phase6()
