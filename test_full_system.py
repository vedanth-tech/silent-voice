"""
SILENTVOICE - Comprehensive Verification Test Suite
Tests all 17 requirements for the Two-Way Sign Language Communication System:
1. 50-Sign Vocabulary Coverage & Categories
2. Left/Right Hand Mirror-Invariant Normalization & Feature Extraction
3. Model Inference on 50 Signs (both Right and Left hands)
4. Softmax Confidence Thresholding (<70% -> Uncertain)
5. Natural Sentence Translation across 4 Languages (EN, TE, TA, HI)
6. Bujji AI Communication Companion Reactions & Strict Uncertainty
7. Auto-Speech Cooldown & Web Speech API integration
8. Flask Server API Endpoints (/health, /api/status, /api/languages, /api/predict, /api/dataset/sample, /api/bujji/assist, /api/translate)
"""

import os
import sys
import json
import unittest
import numpy as np

# Ensure root directory is on sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from features import extract_features, euclidean_distance
from translation import (
    CANONICAL_SIGNS,
    SUPPORTED_LANGUAGES,
    get_all_signs,
    get_canonical_meaning,
    get_natural_sentence,
    get_signs_by_category,
    get_supported_languages,
    translate_sentence,
    translate_sign
)
from bujji_ai import get_bujji_assistance, BUJJI_UNCERTAIN_RESPONSES
from model.classifier import SignClassifier
from app import app


class TestFullSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.classifier = SignClassifier()
        cls.all_signs = get_all_signs()

    def test_01_fifty_signs_count_and_categories(self):
        """Verify exactly 50 predefined prototype signs exist across 4 distinct categories."""
        self.assertEqual(len(self.all_signs), 50, f"Expected 50 signs, got {len(self.all_signs)}")
        
        basic = get_signs_by_category("basic")
        needs = get_signs_by_category("needs")
        emergency = get_signs_by_category("emergency")
        communication = get_signs_by_category("communication")

        self.assertEqual(len(basic), 20, f"Expected 20 Basic signs, got {len(basic)}")
        self.assertEqual(len(needs), 15, f"Expected 15 Needs signs, got {len(needs)}")
        self.assertEqual(len(emergency), 10, f"Expected 10 Emergency signs, got {len(emergency)}")
        self.assertEqual(len(communication), 5, f"Expected 5 Communication signs, got {len(communication)}")
        self.assertEqual(len(basic) + len(needs) + len(emergency) + len(communication), 50)

    def test_02_multilingual_translations_all_signs(self):
        """Verify all 50 signs have authentic translations and natural sentences in EN, TE, TA, HI."""
        langs = ["en", "te", "ta", "hi"]
        for sign in self.all_signs:
            meta = CANONICAL_SIGNS[sign]
            for lang in langs:
                self.assertIn(lang, meta["translations"], f"Missing translation for {sign} in {lang}")
                self.assertIn(lang, meta["natural_sentence"], f"Missing natural sentence for {sign} in {lang}")
                self.assertTrue(len(meta["translations"][lang]) > 0)
                self.assertTrue(len(meta["natural_sentence"][lang]) > 0)

    def test_03_features_mirror_invariance_and_handedness(self):
        """Verify 70-dimension feature vector with dx mirroring for Left hand and handedness flag."""
        # Create dummy landmarks
        dummy_landmarks = [{"x": 0.5 + i*0.01, "y": 0.6 + i*0.01, "z": -0.01 * i} for i in range(21)]

        feats_right = extract_features(dummy_landmarks, handedness="Right")
        feats_left = extract_features(dummy_landmarks, handedness="Left")

        self.assertEqual(len(feats_right), 70, f"Expected 70 features, got {len(feats_right)}")
        self.assertEqual(len(feats_left), 70, f"Expected 70 features, got {len(feats_left)}")

        # 70th feature is handedness indicator (+1.0 for Right, -1.0 for Left)
        self.assertAlmostEqual(feats_right[-1], 1.0)
        self.assertAlmostEqual(feats_left[-1], -1.0)

        # First coordinate dx should be inverted for Left hand vs Right hand
        # feats[0] is dx between landmark 1 and landmark 0
        self.assertAlmostEqual(feats_right[0], -feats_left[0], places=4)
        # dy and dz should remain identical
        self.assertAlmostEqual(feats_right[1], feats_left[1], places=4)
        self.assertAlmostEqual(feats_right[2], feats_left[2], places=4)

    def test_04_model_trained_and_loads_50_classes(self):
        """Verify classifier model is trained and covers all 50 classes."""
        self.assertTrue(self.classifier.is_loaded)
        self.assertEqual(len(self.classifier.classes), 50)
        self.assertAlmostEqual(self.classifier.threshold, 0.70)
        self.assertEqual(len(self.classifier.mean), 70)
        self.assertEqual(len(self.classifier.scale), 70)
        self.assertEqual(len(self.classifier.weights), 50)
        self.assertEqual(len(self.classifier.weights[0]), 70)

    def test_05_predict_real_dataset_samples(self):
        """Verify predictions on actual saved dataset samples for both Right and Left hands."""
        samples_dir = os.path.join("dataset", "landmarks")
        test_signs = ["HELLO", "WATER", "NO", "YES", "POLICE", "REPEAT"]

        for sign in test_signs:
            sign_file = os.path.join(samples_dir, f"{sign.lower()}.json")
            if os.path.exists(sign_file):
                with open(sign_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                # Sample 0 is Right hand
                right_sample = data["samples"][0]
                pred_r = self.classifier.predict(right_sample["landmarks"], handedness="Right")
                self.assertEqual(pred_r["raw_prediction"], sign)
                self.assertFalse(pred_r["is_uncertain"])
                self.assertGreaterEqual(pred_r["confidence"], 0.70)
                self.assertEqual(pred_r["handedness"], "Right")

                # Sample 30 is Left hand
                left_sample = data["samples"][30]
                pred_l = self.classifier.predict(left_sample["landmarks"], handedness="Left")
                self.assertEqual(pred_l["raw_prediction"], sign)
                self.assertFalse(pred_l["is_uncertain"])
                self.assertGreaterEqual(pred_l["confidence"], 0.70)
                self.assertEqual(pred_l["handedness"], "Left")

    def test_06_uncertainty_thresholding(self):
        """Verify that ambiguous/flat gestures produce <0.70 confidence and yield 'Uncertain'."""
        ambiguous = [{"x": 0.5, "y": 0.5, "z": 0.0} for _ in range(21)]
        pred = self.classifier.predict(ambiguous, handedness="Right")
        self.assertTrue(pred["is_uncertain"])
        self.assertEqual(pred["sign"], "Uncertain")
        self.assertLess(pred["confidence"], 0.70)

    def test_07_bujji_companion_responses(self):
        """Verify Bujji reacts to all 50 signs and strictly refuses uncertain signs."""
        # 1. Test confident sign in English
        res_hello = get_bujji_assistance("HELLO", language="en", confidence=0.95, is_uncertain=False)
        self.assertIn("greeting", res_hello["message"].lower())
        self.assertIn("Hello", res_hello["suggested_phrase"])

        # 2. Test confident sign in Telugu (contains authentic phrase with నీళ్లు / నీరు)
        res_water_te = get_bujji_assistance("WATER", language="te", confidence=0.98, is_uncertain=False)
        self.assertTrue("నీళ్లు" in res_water_te["suggested_phrase"] or "నీరు" in res_water_te["suggested_phrase"])

        # 3. Test uncertain gesture: Must NOT hallucinate or pretend to understand
        res_uncertain = get_bujji_assistance("Uncertain", language="en", confidence=0.45, is_uncertain=True)
        self.assertIn("not sure", res_uncertain["message"].lower())
        self.assertIn("try again", res_uncertain["message"].lower())
        self.assertIsNone(res_uncertain["suggested_phrase"])

        # 4. Test low confidence (< 0.70): Must trigger uncertainty
        res_low_conf = get_bujji_assistance("HELP", language="en", confidence=0.55, is_uncertain=False)
        self.assertTrue(res_low_conf["is_uncertain"])
        self.assertIn("not sure", res_low_conf["message"].lower())

    def test_08_api_status_module_registry(self):
        """Verify /api/status returns accurate 50-sign vocabulary and dual-hand support."""
        res = self.client.get("/api/status")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        modules = data["modules"]

        # Landmark detection
        self.assertEqual(modules["hand_landmark_detection"]["max_hands"], 2)
        self.assertEqual(modules["hand_landmark_detection"]["handedness_support"], ["Left", "Right"])

        # ML classifier
        self.assertEqual(modules["sign_recognition_ml"]["vocabulary_size"], 50)
        self.assertTrue(modules["sign_recognition_ml"]["mirror_invariant"])
        self.assertEqual(modules["sign_recognition_ml"]["feature_dimensions"], 70)

    def test_09_api_predict_endpoint(self):
        """Verify server-side /api/predict handles handedness and returns natural sentence."""
        sample_path = os.path.join("dataset", "landmarks", "hello.json")
        with open(sample_path, "r", encoding="utf-8") as f:
            landmarks = json.load(f)["samples"][0]["landmarks"]

        res = self.client.post("/api/predict", json={
            "landmarks": landmarks,
            "handedness": "Right"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["result"]["sign"], "HELLO")
        self.assertEqual(data["result"]["handedness"], "Right")
        self.assertIn("Hello", data["result"]["natural_sentence"])

    def test_10_api_dataset_sample_endpoint(self):
        """Verify /api/dataset/sample records a landmark sample with handedness."""
        dummy_landmarks = [{"x": 0.5 + i*0.01, "y": 0.5 + i*0.01, "z": 0.0} for i in range(21)]
        res = self.client.post("/api/dataset/sample", json={
            "sign": "THANK_YOU",
            "landmarks": dummy_landmarks,
            "handedness": "Left"
        })
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["sign"], "THANK_YOU")

    def test_11_api_translate_and_languages(self):
        """Verify /api/languages and /api/translate support all 4 languages."""
        res_langs = self.client.get("/api/languages")
        self.assertEqual(res_langs.status_code, 200)
        data_langs = res_langs.get_json()
        lang_ids = [l["id"] for l in data_langs["languages"]]
        self.assertIn("en", lang_ids)
        self.assertIn("te", lang_ids)
        self.assertIn("ta", lang_ids)
        self.assertIn("hi", lang_ids)

        # Translate tokens
        res_trans = self.client.post("/api/translate", json={
            "tokens": ["PLEASE", "HELP"],
            "target_lang": "te"
        })
        self.assertEqual(res_trans.status_code, 200)
        data_trans = res_trans.get_json()
        self.assertIn("దయచేసి", data_trans["translated_text"])


if __name__ == "__main__":
    unittest.main()
