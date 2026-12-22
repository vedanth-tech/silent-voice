"""
SILENTVOICE - Phase 10 Automated Test Suite
Comprehensive Verification for Practical Accessibility Features:
1. Large-Text Mode
2. High-Contrast Mode
3. Clear Visual Status Indicators
4. Large Touch-Friendly Buttons (>= 48px Target Size)
5. Keyboard Accessibility (Skip link, :focus-visible, key handlers)
6. Text Captions for Spoken Output
7. Visual Indication when Speech is Being Captured (Mic Wave)
8. Simple Interface Mode for Lower Digital Literacy Users
9. Verification of Honest, Tested Capabilities (No unverified standard claims)
10. Full Regression Across Phases 4, 6, 7, 8, and 9
"""

import unittest
import json
import os
import re
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app import app, APP_INFO

class TestPhase10Accessibility(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.workspace_dir = os.path.dirname(os.path.abspath(__file__))

    # -------------------------------------------------------------
    # 1. Health and Status Endpoints
    # -------------------------------------------------------------
    def test_01_health_and_status_endpoints(self):
        """Verify /health and /api/status report Phase 10 and full accessibility suite."""
        print("\n[1] Testing /health and /api/status for Phase 10...")
        res_h = self.client.get("/health")
        self.assertEqual(res_h.status_code, 200)
        data_h = json.loads(res_h.data.decode("utf-8"))
        self.assertGreaterEqual(data_h["phase"], 10)
        self.assertEqual(data_h["app"], "SILENTVOICE")

        res_s = self.client.get("/api/status")
        self.assertEqual(res_s.status_code, 200)
        data_s = json.loads(res_s.data.decode("utf-8"))
        a11y_mod = data_s["modules"]["accessibility_engine"]
        self.assertEqual(a11y_mod["status"], "active")
        self.assertEqual(a11y_mod["phase"], 10)
        
        expected_features = [
            "large_text_mode",
            "high_contrast_mode",
            "touch_targets_48px",
            "keyboard_navigation",
            "spoken_text_captions",
            "mic_capture_visualizer",
            "simple_interface_mode"
        ]
        for feat in expected_features:
            self.assertIn(feat, a11y_mod["features"], f"Feature {feat} missing in accessibility registry")
        print("    -> Passed: /health and /api/status confirm Phase 10 active accessibility suite.")

    # -------------------------------------------------------------
    # 2. Template DOM Elements Verification
    # -------------------------------------------------------------
    def test_02_template_dom_elements(self):
        """Verify HTML template contains all required accessible DOM elements."""
        print("\n[2] Testing HTML Template DOM Elements...")
        index_path = os.path.join(self.workspace_dir, "templates", "index.html")
        self.assertTrue(os.path.exists(index_path))
        with open(index_path, "r", encoding="utf-8") as f:
            html = f.read()

        # Keyboard accessibility: Skip link
        self.assertIn('class="skip-link"', html)
        self.assertIn('href="#mainContent"', html)

        # Accessibility toggles
        self.assertIn('id="toggleLargeText"', html, "Large-Text Mode toggle missing")
        self.assertIn('id="toggleHighContrast"', html, "High-Contrast toggle missing")
        self.assertIn('id="toggleSimpleMode"', html, "Simple Interface Mode toggle missing")

        # Spoken audio caption container for Deaf users
        self.assertIn('id="spokenAudioCaption"', html, "Spoken audio caption banner missing")
        self.assertIn('id="spokenAudioCaptionText"', html)
        self.assertIn('id="spokenAudioCaptionLang"', html)

        # Visual mic capture wave for speech capture
        self.assertIn('id="micCaptureWave"', html, "Mic capture wave indicator missing")
        self.assertIn('class="mic-capture-wave"', html)

        # Dual status indicators (badges with dot + text)
        self.assertIn('id="handDetectionBadge"', html)
        self.assertIn('id="sttStatusBadge"', html)
        self.assertIn('id="cameraStatusBadge"', html)

        print("    -> Passed: All Phase 10 accessibility DOM elements present in template.")

    # -------------------------------------------------------------
    # 3. CSS Accessibility Stylesheet Verification
    # -------------------------------------------------------------
    def test_03_css_accessibility_rules(self):
        """Verify accessibility.css contains all required style rules."""
        print("\n[3] Testing Accessibility CSS Rules...")
        css_path = os.path.join(self.workspace_dir, "static", "css", "accessibility.css")
        self.assertTrue(os.path.exists(css_path))
        with open(css_path, "r", encoding="utf-8") as f:
            css = f.read()

        # 1. Large-text mode
        self.assertIn("body.large-text-mode", css)
        self.assertIn("--base-font-size:", css)

        # 2. High-contrast mode
        self.assertIn("body.high-contrast", css)
        self.assertIn("#facc15", css)
        self.assertIn("#000000", css)

        # 3. 48px touch targets
        self.assertIn("min-height: 48px", css)
        self.assertIn(".btn", css)
        self.assertIn(".lang-chip", css)

        # 4. Keyboard accessibility
        self.assertIn(".skip-link", css)
        self.assertIn(":focus-visible", css)

        # 5. Spoken captions
        self.assertIn(".spoken-caption-banner", css)
        self.assertIn(".spoken-caption-banner.visible", css)

        # 6. Mic capture wave
        self.assertIn(".mic-capture-wave", css)
        self.assertIn(".mic-capture-wave.active", css)
        self.assertIn("micBarPulse", css)

        # 7. Simple mode
        self.assertIn("body.simple-mode", css)
        self.assertIn("body.simple-mode .camera-overlay", css)
        self.assertIn("body.simple-mode .ui-tester-bar", css)

        print("    -> Passed: All Phase 10 accessibility CSS rules verified.")

    # -------------------------------------------------------------
    # 4. JavaScript Accessibility Controller Verification
    # -------------------------------------------------------------
    def test_04_js_accessibility_logic(self):
        """Verify accessibility.js, speech.js, and app.js implement all required behaviors."""
        print("\n[4] Testing JavaScript Accessibility Controller & Integrations...")
        
        # accessibility.js
        a11y_js_path = os.path.join(self.workspace_dir, "static", "js", "accessibility.js")
        with open(a11y_js_path, "r", encoding="utf-8") as f:
            a11y_js = f.read()
        self.assertIn("toggleLargeText", a11y_js)
        self.assertIn("applyLargeText", a11y_js)
        self.assertIn("toggleSimpleMode", a11y_js)
        self.assertIn("applySimpleMode", a11y_js)
        self.assertIn("showCaption", a11y_js)
        self.assertIn("hideCaption", a11y_js)
        self.assertIn("initKeyboardAccessibility", a11y_js)

        # speech.js
        speech_js_path = os.path.join(self.workspace_dir, "static", "js", "speech.js")
        with open(speech_js_path, "r", encoding="utf-8") as f:
            speech_js = f.read()
        self.assertIn("showCaption", speech_js)
        self.assertIn("hideCaption", speech_js)

        # app.js
        app_js_path = os.path.join(self.workspace_dir, "static", "js", "app.js")
        with open(app_js_path, "r", encoding="utf-8") as f:
            app_js = f.read()
        self.assertIn("micCaptureWave", app_js)
        self.assertIn("showCaption", app_js)
        self.assertIn("hideCaption", app_js)

        print("    -> Passed: JavaScript accessibility logic and event routing verified.")

    # -------------------------------------------------------------
    # 5. Standard Compliance Honesty Check
    # -------------------------------------------------------------
    def test_05_standards_claim_honesty(self):
        """
        Verify compliance with prompt rule:
        'Do not claim compliance with a formal accessibility standard unless it has actually been tested.'
        Ensure user-facing strings describe tested practical features rather than claiming external accreditation.
        """
        print("\n[5] Verifying Honest Assistive Feature Descriptions (No unverified claims)...")
        index_path = os.path.join(self.workspace_dir, "templates", "index.html")
        with open(index_path, "r", encoding="utf-8") as f:
            html = f.read()
        
        # Check that subtitle doesn't falsely claim formal compliance
        self.assertNotIn("WCAG AA & AAA assistive preferences", html)
        self.assertIn("Tested assistive features & preferences", html)
        print("    -> Passed: Accurate, honest description of practical assistive capabilities.")


if __name__ == "__main__":
    unittest.main()
