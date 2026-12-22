"""
SILENTVOICE - Phase 4 Comprehensive Automated Verification Test
Tests feature extraction, dataset structure, model weights, classifier thresholding ('Uncertain'),
and Flask endpoints for real-time inference and data collection.
"""

import os
import sys
import json
import numpy as np

from features import extract_features
from model.classifier import SignClassifier, TWO_HAND_SIGNS
from scripts.seed_dataset import create_base_landmarks
from app import app, APP_INFO

def test_phase4():
    print("=" * 60)
    print("  RUNNING SILENTVOICE PHASE 4 TEST SUITE")
    print("=" * 60)

    # 1. Test Feature Extraction (features.py)
    print("[1] Testing Feature Extraction (features.py)...")
    mock_landmarks = [{'x': 0.5, 'y': 0.8, 'z': 0.0} for _ in range(21)]
    mock_landmarks[9] = {'x': 0.5, 'y': 0.5, 'z': 0.0}  # Add palm distance
    features = extract_features(mock_landmarks)
    assert len(features) in (69, 70), f"Expected 69 or 70 features, got {len(features)}"
    print(f"    -> Passed: {len(features)}-dimensional invariant geometric features extracted.")

    # 2. Test Model File Integrity (model/sign_model.json)
    print("[2] Testing Model File Integrity (model/sign_model.json)...")
    model_path = os.path.join("model", "sign_model.json")
    assert os.path.exists(model_path), f"Missing model file: {model_path}"
    with open(model_path, "r", encoding="utf-8") as f:
        model_data = json.load(f)
    assert all(s in model_data["classes"] for s in ["HELLO", "YES", "NO", "HELP", "WATER"])
    assert model_data["feature_dim"] in (69, 70)
    assert model_data["confidence_threshold"] == 0.70
    assert len(model_data["weights"]) >= 5
    assert len(model_data["weights"][0]) in (69, 70)
    print("    -> Passed: Trained model JSON structure valid.")

    # 3. Test Classifier on Canonical Signs & 'Uncertain' Thresholding
    print("[3] Testing SignClassifier Predictions & 'Uncertain' Handling...")
    clf = SignClassifier(model_path)
    SIGNS = ["HELLO", "YES", "NO", "HELP", "WATER"]

    for sign in SIGNS:
        base_coords = create_base_landmarks(sign)
        dict_landmarks = [{'x': pt[0], 'y': pt[1], 'z': pt[2]} for pt in base_coords]
        if sign in TWO_HAND_SIGNS:
            left_landmarks = [{'x': 1.0 - pt[0], 'y': pt[1], 'z': pt[2]} for pt in base_coords]
            res = clf.predict(left_landmarks, handedness="Both", right_landmarks=dict_landmarks)
        else:
            res = clf.predict(dict_landmarks, handedness="Right")
        assert res["sign"] == sign, f"Expected {sign}, got {res['sign']}"
        assert res["confidence"] >= 0.70, f"Expected confidence >= 0.70 for canonical {sign}, got {res['confidence']}"
        assert res["is_uncertain"] is False
        print(f"    -> {sign:<6} detected correctly ({res['confidence_percent']} confidence, uncertain={res['is_uncertain']})")

    # Test ambiguous / intermediate landmark &rarr; test thresholding
    # Set high threshold to test that below-threshold outputs 'Uncertain'
    orig_thresh = clf.threshold
    clf.threshold = 1.01
    res_thresh = clf.predict(dict_landmarks)
    assert res_thresh["is_uncertain"] is True and res_thresh["sign"] == "Uncertain", "Thresholding to 'Uncertain' failed"
    clf.threshold = orig_thresh
    print(f"    -> Thresholding test passed: when confidence < threshold &rarr; 'Uncertain' (is_uncertain=True)")

    # 4. Test Flask Endpoints
    print("[4] Testing Flask Endpoints for Phase 4...")
    client = app.test_client()

    # /health
    res = client.get('/health')
    assert res.status_code == 200
    assert res.get_json()['phase'] >= 4

    # /api/status
    res = client.get('/api/status')
    assert res.status_code == 200
    status_data = res.get_json()
    assert status_data['modules']['sign_recognition_ml']['status'] == 'active'
    assert all(s in status_data['modules']['sign_recognition_ml']['vocabulary'] for s in SIGNS)

    # /model/sign_model.json
    res = client.get('/model/sign_model.json')
    assert res.status_code == 200
    assert 'softmax_classifier' in res.get_data(as_text=True)

    # /api/predict
    hello_landmarks = [{'x': pt[0], 'y': pt[1], 'z': pt[2]} for pt in create_base_landmarks("HELLO")]
    res = client.post('/api/predict', json={"landmarks": hello_landmarks})
    assert res.status_code == 200
    pred_data = res.get_json()
    assert pred_data['status'] == 'success'
    assert pred_data['result']['sign'] == 'HELLO'

    # /api/dataset/sample (Data Collection Endpoint)
    res = client.post('/api/dataset/sample', json={"sign": "HELLO", "landmarks": hello_landmarks})
    assert res.status_code == 200
    sample_data = res.get_json()
    assert sample_data['status'] == 'success'
    print("    -> Passed: All Phase 4 endpoints (/health, /api/status, /model/sign_model.json, /api/predict, /api/dataset/sample) OK.")

    # 5. Test Static Assets
    print("[5] Testing Static Assets...")
    assets = [
        '/static/js/features.js',
        '/static/js/sign_classifier.js',
        '/static/js/collector.js',
        '/static/js/hand_detector.js',
        '/static/js/app.js',
        '/static/css/components.css'
    ]
    for path in assets:
        r = client.get(path)
        assert r.status_code == 200, f"Asset {path} failed with {r.status_code}"
    print(f"    -> Passed: All {len(assets)} Phase 4 static scripts load with HTTP 200.")

    print("\n" + "=" * 60)
    print("  ALL PHASE 4 TESTS PASSED! ZERO ERRORS.")
    print("=" * 60)

if __name__ == "__main__":
    test_phase4()
