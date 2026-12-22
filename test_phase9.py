"""
SILENTVOICE - Phase 9 Automated Test Suite
Tests Bujji AI Communication Companion:
1. Friendly conversational assistant responses
2. Reactive assistance for all 5 signs across English, Telugu, Tamil, and Hindi
3. Natural polite phrase generation
4. Strict uncertainty safety enforcement (never guess or fabricate on low confidence)
5. Zero exposed API keys in client-side code
6. Regression verification across Phase 4, 6, 7, and 8
"""

import unittest
import json
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app import app, APP_INFO
from bujji_ai import get_bujji_assistance, BUJJI_NATURAL_COMMUNICATION, BUJJI_UNCERTAIN_RESPONSES

class TestPhase9BujjiCompanion(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.signs = ["HELLO", "YES", "NO", "HELP", "WATER"]
        cls.languages = ["en", "te", "ta", "hi"]

    # -------------------------------------------------------------
    # 1. Health & Phase 9 Status
    # -------------------------------------------------------------
    def test_01_health_and_status(self):
        """Verify /health and /api/status confirm Phase 9 and active Bujji assistant."""
        print("\n[1] Testing /health and /api/status for Phase 9...")
        res_h = self.client.get("/health")
        self.assertEqual(res_h.status_code, 200)
        data_h = json.loads(res_h.data.decode("utf-8"))
        self.assertGreaterEqual(data_h["phase"], 9)

        res_s = self.client.get("/api/status")
        self.assertEqual(res_s.status_code, 200)
        data_s = json.loads(res_s.data.decode("utf-8"))
        bujji_mod = data_s["modules"]["bujji_ai_assistant"]
        self.assertEqual(bujji_mod["status"], "active")
        self.assertEqual(bujji_mod["phase"], 9)
        self.assertEqual(bujji_mod["type"], "conversational_companion")
        self.assertIn("te", bujji_mod["supported_languages"])
        self.assertIn("ta", bujji_mod["supported_languages"])
        self.assertIn("hi", bujji_mod["supported_languages"])
        print("    -> Passed: /health and /api/status confirm Phase 9 Bujji active.")

    # -------------------------------------------------------------
    # 2. Bujji Assistance across 5 Signs in 4 Languages
    # -------------------------------------------------------------
    def test_02_bujji_assistance_vocabulary(self):
        """Verify natural communication responses for all 5 signs across all 4 languages."""
        print("\n[2] Testing Bujji Conversational Assistance across 5 Signs x 4 Languages...")
        for sign in self.signs:
            for lang in self.languages:
                res = get_bujji_assistance(sign_key=sign, language=lang, confidence=0.98, is_uncertain=False)
                self.assertEqual(res["status"], "success")
                self.assertEqual(res["assistant"], "Bujji")
                self.assertTrue(res["message"], f"Empty message for {sign} in {lang}")
                self.assertTrue(res["natural_phrase"], f"Empty natural phrase for {sign} in {lang}")
                self.assertEqual(res["action"], "suggest_speech")
                print(f"    -> [{lang}] {sign:<6} => Bujji: \"{res['message'][:40]}...\" | Phrase: \"{res['natural_phrase'][:30]}...\"")
        print("    -> Passed: All 20 sign-language pairs produce concise natural communication.")

    # -------------------------------------------------------------
    # 3. Strict Uncertainty & Low-Confidence Safety Enforcement
    # -------------------------------------------------------------
    def test_03_strict_uncertainty_handling(self):
        """
        Verify Bujji strictly enforces safety rules:
        - When confidence < 70% or is_uncertain, ask user to repeat.
        - NEVER pretend to understand.
        - NEVER fabricate or reveal a correct answer.
        """
        print("\n[3] Testing Strict Uncertainty Handling (Requirements 6, 7, 8, 9)...")
        
        # Scenario A: is_uncertain flag is True
        res_a = get_bujji_assistance(sign_key="HELP", language="en", confidence=0.95, is_uncertain=True)
        self.assertEqual(res_a["status"], "uncertain")
        self.assertEqual(res_a["action"], "repeat_sign")
        self.assertIsNone(res_a["natural_phrase"], "Must NOT fabricate or suggest phrase when uncertain")
        self.assertIn("repeat", res_a["message"].lower())
        print("    -> Sub-test A passed: is_uncertain=True triggers repeat prompt without guessing.")

        # Scenario B: Low confidence (e.g. 52% < 70%)
        res_b = get_bujji_assistance(sign_key="WATER", language="te", confidence=0.52, is_uncertain=False)
        self.assertEqual(res_b["status"], "uncertain")
        self.assertEqual(res_b["action"], "repeat_sign")
        self.assertIsNone(res_b["natural_phrase"], "Must NOT fabricate phrase on low confidence")
        self.assertIn("మళ్ళీ", res_b["message"])  # "again / repeat" in Telugu
        print("    -> Sub-test B passed: Low confidence (52%) triggers repeat prompt in Telugu without fabricating.")

        # Scenario C: Sign key is "Uncertain"
        for lang in self.languages:
            res_c = get_bujji_assistance(sign_key="Uncertain", language=lang, confidence=0.40)
            self.assertEqual(res_c["status"], "uncertain")
            self.assertIsNone(res_c["natural_phrase"])
        print("    -> Sub-test C passed: All languages handle 'Uncertain' cleanly.")

    # -------------------------------------------------------------
    # 4. /api/bujji/assist Endpoint Verification
    # -------------------------------------------------------------
    def test_04_api_bujji_assist_endpoint(self):
        """Verify POST /api/bujji/assist endpoint."""
        print("\n[4] Testing POST /api/bujji/assist endpoint...")
        # High confidence call
        req_payload = {
            "sign": "HELP",
            "language": "hi",
            "confidence": 0.98,
            "is_uncertain": False
        }
        res = self.client.post("/api/bujji/assist",
                               data=json.dumps(req_payload),
                               content_type="application/json")
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        result = data["result"]
        self.assertEqual(result["sign"], "HELP")
        self.assertEqual(result["language"], "hi")
        self.assertIn("मदद", result["message"])
        self.assertIn("मुझे मदद चाहिए", result["natural_phrase"])

        # Low confidence call
        low_payload = {
            "sign": "HELLO",
            "language": "en",
            "confidence": 0.45,
            "is_uncertain": True
        }
        res_low = self.client.post("/api/bujji/assist",
                                   data=json.dumps(low_payload),
                                   content_type="application/json")
        self.assertEqual(res_low.status_code, 200)
        d_low = json.loads(res_low.data.decode("utf-8"))
        self.assertEqual(d_low["result"]["status"], "uncertain")
        self.assertIsNone(d_low["result"]["natural_phrase"])
        print("    -> Passed: POST /api/bujji/assist behaves accurately for both valid and uncertain inputs.")

    # -------------------------------------------------------------
    # 5. UI Elements Verification
    # -------------------------------------------------------------
    def test_05_ui_bujji_elements(self):
        """Verify Bujji UI elements in index.html."""
        print("\n[5] Testing Bujji UI DOM elements in index.html...")
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.data.decode("utf-8")

        self.assertIn('id="bujjiPanelTitle"', html)
        self.assertIn('id="bujjiStatusBadge"', html)
        self.assertIn('id="bujjiDialogueText"', html)
        self.assertIn('id="bujjiSuggestionBox"', html)
        self.assertIn('id="bujjiSuggestionText"', html)
        self.assertIn('id="btnSpeakBujjiSuggestion"', html)
        self.assertIn('id="bujjiInput"', html)
        self.assertIn('id="bujjiSendBtn"', html)
        print("    -> Passed: All Bujji panel and suggestion DOM elements verified.")

    # -------------------------------------------------------------
    # 6. Security: Zero Client-Side API Keys
    # -------------------------------------------------------------
    def test_06_no_exposed_api_keys(self):
        """Verify no private API keys are exposed in client-side code."""
        print("\n[6] Checking client-side scripts for exposed API keys...")
        js_dir = os.path.join(app.root_path, "static", "js")
        for filename in os.listdir(js_dir):
            if filename.endswith(".js"):
                filepath = os.path.join(js_dir, filename)
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
                    self.assertNotIn("AIza", content, f"Potential Google API key in {filename}")
                    self.assertNotIn("sk-", content, f"Potential secret key in {filename}")
                    self.assertNotIn("API_KEY =", content, f"Exposed API_KEY in {filename}")
        print("    -> Passed: Zero API keys exposed in frontend code.")

    # -------------------------------------------------------------
    # 7. Regression Safety
    # -------------------------------------------------------------
    def test_07_regression_check(self):
        """Verify all previous phase assets remain healthy."""
        print("\n[7] Running Regression Check on all previous phase assets...")
        res_model = self.client.get("/model/sign_model.json")
        self.assertEqual(res_model.status_code, 200)
        model = json.loads(res_model.data.decode("utf-8"))
        self.assertGreaterEqual(len(model["classes"]), 5)

        for script in ["features.js", "sign_classifier.js", "speech.js", "language.js", "stt.js", "bujji.js", "app.js"]:
            r = self.client.get(f"/static/js/{script}")
            self.assertEqual(r.status_code, 200, f"Script {script} failed to load.")
        print("    -> Passed: All model and static assets intact and error-free.")

if __name__ == "__main__":
    print("=" * 60)
    print("  RUNNING SILENTVOICE PHASE 9 BUJJI COMPANION TEST SUITE")
    print("=" * 60)
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPhase9BujjiCompanion)
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("\n" + "=" * 60)
        print("  ALL PHASE 9 BUJJI TESTS PASSED! ZERO ERRORS.")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("  SOME PHASE 9 TESTS FAILED.")
        print("=" * 60)
        sys.exit(1)
