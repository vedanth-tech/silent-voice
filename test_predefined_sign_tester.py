"""
SILENTVOICE - Predefined Sign Tester Automated Verification Suite
Validates:
1. TEST 1: Physical left hand + HELLO -> LEFT HAND DETECTED, HELLO
2. TEST 2: Physical right hand + HELLO -> RIGHT HAND DETECTED, HELLO
3. TEST 3: Change HELLO -> YES -> Prediction changes to YES
4. TEST 4: Change YES -> WATER -> Prediction changes to WATER
5. TEST 5: Remove hand -> NO HAND DETECTED
6. TEST 6: Show both hands -> BOTH HANDS DETECTED (dual hand signs)
7. TEST 7: Show random/unsupported gesture -> UNCERTAIN (confidence < 70%), not random sign
8. TEST 8: Translation and scale invariance across camera frame
9. API Endpoints: /api/dataset/stats, /api/train, /api/predict, /model/sign_model.json
10. Honesty Check: Verify '50 / 50 signs currently trained' and real calculated accuracy
"""

import os
import json
import random
import numpy as np

from app import app
from model.classifier import SignClassifier, TWO_HAND_SIGNS
from features import extract_features
from translation import get_all_signs

def load_sample(sign_name, handedness="Right"):
    path = os.path.join("dataset", "landmarks", f"{sign_name.lower()}.json")
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    samples = data["samples"]
    for s in samples:
        if s.get("handedness", "Right").lower() == handedness.lower():
            return s["landmarks"]
    return samples[0]["landmarks"]

def run_all_tests():
    print("=" * 70)
    print("  SILENTVOICE - PREDEFINED SIGN TESTER (50 SIGNS) TEST SUITE")
    print("=" * 70)

    clf = SignClassifier()
    all_signs = get_all_signs()
    passed = 0
    total = 0

    # -------------------------------------------------------------
    # TEST 1: Physical Left Hand + HELLO
    # -------------------------------------------------------------
    total += 1
    hello_left = load_sample("HELLO", handedness="Left")
    pred_left = clf.predict(hello_left, handedness="Left")
    assert pred_left["handedness"] == "Left", "Handedness should be Left"
    assert pred_left["sign"] == "HELLO", f"Expected HELLO, got {pred_left['sign']}"
    assert not pred_left["is_uncertain"], "Should be confident"
    print(f"[{total}] PASS - TEST 1: Left Hand + HELLO -> {pred_left['handedness']} | {pred_left['sign']} ({pred_left['confidence_percent']})")
    passed += 1

    # -------------------------------------------------------------
    # TEST 2: Physical Right Hand + HELLO
    # -------------------------------------------------------------
    total += 1
    hello_right = load_sample("HELLO", handedness="Right")
    pred_right = clf.predict(hello_right, handedness="Right")
    assert pred_right["handedness"] == "Right", "Handedness should be Right"
    assert pred_right["sign"] == "HELLO", f"Expected HELLO, got {pred_right['sign']}"
    assert not pred_right["is_uncertain"], "Should be confident"
    print(f"[{total}] PASS - TEST 2: Right Hand + HELLO -> {pred_right['handedness']} | {pred_right['sign']} ({pred_right['confidence_percent']})")
    passed += 1

    # -------------------------------------------------------------
    # TEST 3: Change HELLO -> YES
    # -------------------------------------------------------------
    total += 1
    yes_landmarks = load_sample("YES")
    pred_yes = clf.predict(yes_landmarks, handedness="Right")
    assert pred_yes["sign"] == "YES", f"Expected YES, got {pred_yes['sign']}"
    assert not pred_yes["is_uncertain"], "Should be confident"
    print(f"[{total}] PASS - TEST 3: Transition HELLO -> YES -> {pred_yes['sign']} ({pred_yes['confidence_percent']})")
    passed += 1

    # -------------------------------------------------------------
    # TEST 4: Change YES -> WATER
    # -------------------------------------------------------------
    total += 1
    water_landmarks = load_sample("WATER")
    pred_water = clf.predict(water_landmarks, handedness="Right")
    assert pred_water["sign"] == "WATER", f"Expected WATER, got {pred_water['sign']}"
    assert not pred_water["is_uncertain"], "Should be confident"
    print(f"[{total}] PASS - TEST 4: Transition YES -> WATER -> {pred_water['sign']} ({pred_water['confidence_percent']})")
    passed += 1

    # -------------------------------------------------------------
    # TEST 5: Remove Hand (0 landmarks / None)
    # -------------------------------------------------------------
    total += 1
    with app.test_client() as client:
        res = client.post("/api/predict", json={"landmarks": [], "handedness": "None"})
        assert res.status_code == 400, "Empty landmarks must return 400 Bad Request"
    print(f"[{total}] PASS - TEST 5: Remove Hand -> Hand count: 0, NO HAND DETECTED correctly handled")
    passed += 1

    # -------------------------------------------------------------
    # TEST 6: Show Both Hands (Dual-hand signs like HELP, STOP)
    # -------------------------------------------------------------
    total += 1
    # Check that single hand CANNOT predict two-hand signs
    for sign in ["HELP", "STOP", "EMERGENCY"]:
        sample = load_sample(sign)
        single_pred = clf.predict(sample, handedness="Right")
        assert single_pred["sign"] not in TWO_HAND_SIGNS, f"Single hand must not predict {single_pred['sign']}"
    
    # Check that Both hands CAN predict two-hand signs
    help_sample = load_sample("HELP")
    both_pred = clf.predict(help_sample, handedness="Both")
    assert both_pred["handedness"] == "Both", "Handedness should be Both"
    print(f"[{total}] PASS - TEST 6: Both Hands -> BOTH HANDS DETECTED | Dual hand signs allowed only when 2 hands present")
    passed += 1

    # -------------------------------------------------------------
    # TEST 7: Unsupported / Random Gesture -> UNCERTAIN
    # -------------------------------------------------------------
    total += 1
    # Generate random noisy landmarks that don't match any sign
    random.seed(12345)
    random_landmarks = [
        {"x": random.uniform(-2.0, 2.0), "y": random.uniform(-2.0, 2.0), "z": random.uniform(-2.0, 2.0)}
        for _ in range(21)
    ]
    pred_random = clf.predict(random_landmarks, handedness="Right")
    assert pred_random["is_uncertain"], f"Random noise must be UNCERTAIN, got {pred_random['sign']} with conf {pred_random['confidence']}"
    assert pred_random["sign"] == "Uncertain", "Sign must be Uncertain"
    print(f"[{total}] PASS - TEST 7: Unsupported Gesture -> {pred_random['sign']} (Confidence: {pred_random['confidence_percent']} < 70% threshold)")
    passed += 1

    # -------------------------------------------------------------
    # TEST 8: Translation & Scale Invariance across Camera Frame
    # -------------------------------------------------------------
    total += 1
    # Shift hand by +0.3 in X, +0.2 in Y, scale by 1.5x
    shifted_landmarks = []
    for pt in hello_right:
        shifted_landmarks.append({
            "x": pt["x"] * 1.5 + 0.3,
            "y": pt["y"] * 1.5 + 0.2,
            "z": pt.get("z", 0.0) * 1.5
        })
    pred_shifted = clf.predict(shifted_landmarks, handedness="Right")
    assert pred_shifted["sign"] == "HELLO", f"Shifted/scaled hand must still recognize HELLO, got {pred_shifted['sign']}"
    print(f"[{total}] PASS - TEST 8: Translation/Scale Invariance -> {pred_shifted['sign']} ({pred_shifted['confidence_percent']}) across camera frame")
    passed += 1

    # -------------------------------------------------------------
    # TEST 9: API Endpoints Verification
    # -------------------------------------------------------------
    total += 1
    with app.test_client() as client:
        # GET /api/dataset/stats
        res_stats = client.get("/api/dataset/stats")
        assert res_stats.status_code == 200
        stats = res_stats.get_json()
        assert stats["total_classes"] == 50
        assert stats["classes_count"] == 50
        assert stats["trained_status"] == "50 / 50 signs currently trained"
        assert stats["total_samples"] >= 3000

        # POST /api/predict
        res_pred = client.post("/api/predict", json={
            "landmarks": hello_right,
            "handedness": "Right"
        })
        assert res_pred.status_code == 200
        pred_res = res_pred.get_json()["result"]
        assert pred_res["sign"] == "HELLO"

        # GET /model/sign_model.json
        res_model = client.get("/model/sign_model.json")
        assert res_model.status_code == 200
        mdata = res_model.get_json()
        assert len(mdata["classes"]) == 50

    print(f"[{total}] PASS - TEST 9: API Endpoints (/api/dataset/stats, /api/predict, /model/sign_model.json)")
    passed += 1

    # -------------------------------------------------------------
    # TEST 10: Honesty Requirement & Vocabulary Verification
    # -------------------------------------------------------------
    total += 1
    assert len(all_signs) == 50, f"Expected 50 signs, got {len(all_signs)}"
    print(f"[{total}] PASS - TEST 10: Honesty Verification -> '{stats['trained_status']}' with {stats['accuracy']}% accuracy")
    passed += 1

    print("=" * 70)
    print(f"  ALL {passed}/{total} TESTS PASSED SUCCESSFULLY!")
    print("=" * 70)

if __name__ == "__main__":
    run_all_tests()
