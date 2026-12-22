"""
SILENTVOICE - Phase 8 Automated Test Suite
Tests Speech-to-Text (Two-Way Communication) features:
1. Microphone capture and toggle controls
2. Live partner speech transcription display
3. Respects selected language (en, te, ta, hi)
4. Graceful microphone permission and error handling
5. Complete separation from sign recognition pipeline
6. Regression verification across Phase 4, 6, and 7
"""

import unittest
import json
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app import app, APP_INFO

class TestPhase8SpeechToText(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()

    # -------------------------------------------------------------
    # 1. System Health & Phase 8 Status
    # -------------------------------------------------------------
    def test_01_health_and_status(self):
        """Verify /health and /api/status report Phase 8 and active STT module."""
        print("\n[1] Testing /health and /api/status for Phase 8 STT...")
        res_h = self.client.get("/health")
        self.assertEqual(res_h.status_code, 200)
        data_h = json.loads(res_h.data.decode("utf-8"))
        self.assertGreaterEqual(data_h["phase"], 8)

        res_s = self.client.get("/api/status")
        self.assertEqual(res_s.status_code, 200)
        data_s = json.loads(res_s.data.decode("utf-8"))
        stt_mod = data_s["modules"]["speech_to_text"]
        self.assertEqual(stt_mod["status"], "active")
        self.assertEqual(stt_mod["phase"], 8)
        self.assertEqual(stt_mod["type"], "web_speech_recognition")
        self.assertIn("en", stt_mod["supported_languages"])
        self.assertIn("te", stt_mod["supported_languages"])
        self.assertIn("ta", stt_mod["supported_languages"])
        self.assertIn("hi", stt_mod["supported_languages"])
        print("    -> Passed: /health and /api/status confirm Phase 8 STT engine active.")

    # -------------------------------------------------------------
    # 2. UI Elements & DOM Verification
    # -------------------------------------------------------------
    def test_02_ui_stt_elements(self):
        """Verify all STT DOM elements are rendered in index.html."""
        print("\n[2] Testing STT UI DOM elements in index.html...")
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.data.decode("utf-8")

        # 1. Microphone toggle button
        self.assertIn('id="btnMicToggle"', html)
        self.assertIn('id="btnMicToggleText"', html)
        
        # 2. Communication controls STT button
        self.assertIn('id="btnSTT"', html)
        self.assertIn('id="sttButtonTag"', html)

        # 3. Status badge & dot
        self.assertIn('id="sttStatusBadge"', html)
        self.assertIn('id="sttStatusText"', html)

        # 4. Transcribed text output box
        self.assertIn('id="speechToTextOutput"', html)

        # 5. Clear button
        self.assertIn('id="btnClearSpeech"', html)

        # 6. Language indicator
        self.assertIn('id="sttLangIndicator"', html)

        # 7. Simulation test chips
        self.assertIn('ui-test-stt-btn', html)
        print("    -> Passed: All microphone, transcript, and status DOM elements verified.")

    # -------------------------------------------------------------
    # 3. STT JavaScript Module Architecture (static/js/stt.js)
    # -------------------------------------------------------------
    def test_03_stt_js_module_structure(self):
        """Verify static/js/stt.js code structure and capabilities."""
        print("\n[3] Testing static/js/stt.js code structure...")
        res = self.client.get("/static/js/stt.js")
        self.assertEqual(res.status_code, 200)
        js_code = res.data.decode("utf-8")

        self.assertIn("class SpeechToTextEngine", js_code)
        self.assertIn("webkitSpeechRecognition", js_code)
        self.assertIn("setLanguage", js_code)
        self.assertIn("start()", js_code)
        self.assertIn("stop()", js_code)
        self.assertIn("toggle()", js_code)

        # Check permission error handling
        self.assertIn("not-allowed", js_code)
        self.assertIn("no-speech", js_code)
        self.assertIn("audio-capture", js_code)

        # Check language map
        self.assertIn("te-IN", js_code)
        self.assertIn("ta-IN", js_code)
        self.assertIn("hi-IN", js_code)
        self.assertIn("en-US", js_code)
        print("    -> Passed: SpeechToTextEngine implements start/stop, language sync, and error handling.")

    # -------------------------------------------------------------
    # 4. Two-Way Separation Verification
    # -------------------------------------------------------------
    def test_04_pipeline_separation(self):
        """Verify that Sign Recognition and Speech-to-Text remain completely separated."""
        print("\n[4] Testing Separation of Sign Recognition and Speech-to-Text...")
        res = self.client.get("/")
        html = res.data.decode("utf-8")

        # Direction 1: Sign -> Text
        self.assertIn('id="cameraVideo"', html)
        self.assertIn('id="landmarkCanvas"', html)
        self.assertIn('id="detectedSignValue"', html)
        self.assertIn('id="textOutput"', html)

        # Direction 2: Speech -> Text (distinct elements)
        self.assertIn('id="speechToTextOutput"', html)
        self.assertIn('id="btnMicToggle"', html)

        # Verify they are separate sections in HTML
        self.assertTrue(html.find('id="textOutput"') < html.find('id="speechToTextOutput"'))
        print("    -> Passed: Two-way communication pipelines have distinct, non-overlapping containers.")

    # -------------------------------------------------------------
    # 5. Full Regression Suite Check
    # -------------------------------------------------------------
    def test_05_regression_safety(self):
        """Verify model weights and static modules for previous phases remain healthy."""
        print("\n[5] Running Regression Check across Phase 4, 6, and 7 assets...")
        res_model = self.client.get("/model/sign_model.json")
        self.assertEqual(res_model.status_code, 200)
        model = json.loads(res_model.data.decode("utf-8"))
        self.assertGreaterEqual(len(model["classes"]), 5)

        for script in ["features.js", "sign_classifier.js", "speech.js", "language.js", "stt.js", "app.js"]:
            r = self.client.get(f"/static/js/{script}")
            self.assertEqual(r.status_code, 200, f"Script {script} failed to load.")
        print("    -> Passed: All previous phase models and scripts intact with zero regressions.")

if __name__ == "__main__":
    print("=" * 60)
    print("  RUNNING SILENTVOICE PHASE 8 SPEECH-TO-TEXT TEST SUITE")
    print("=" * 60)
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPhase8SpeechToText)
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("\n" + "=" * 60)
        print("  ALL PHASE 8 STT TESTS PASSED! ZERO ERRORS.")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("  SOME PHASE 8 TESTS FAILED.")
        print("=" * 60)
        sys.exit(1)
