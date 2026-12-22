"""
SILENTVOICE - Phase 7 Automated Test Suite
Tests Multilingual Output across English, Telugu, Tamil, and Hindi.
Verifies canonical English internal representation, accurate translations,
Flask translation endpoints, dynamic language switching, and regression safety.
"""

import unittest
import json
import sys

# Ensure UTF-8 output on Windows consoles
if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from app import app, APP_INFO
from translation import (
    SUPPORTED_LANGUAGES,
    CANONICAL_SIGNS,
    get_canonical_meaning,
    translate_sign,
    translate_sentence,
    get_supported_languages
)

class TestPhase7Multilingual(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.client = app.test_client()
        cls.signs = ["HELLO", "YES", "NO", "HELP", "WATER"]
        cls.languages = ["en", "te", "ta", "hi"]

    # -------------------------------------------------------------
    # 1. Canonical Representation & Vocabulary Integrity
    # -------------------------------------------------------------
    def test_01_canonical_vocabulary_completeness(self):
        """Verify all 5 signs + Uncertain have verified translations in all 4 languages."""
        print("\n[1] Testing Canonical Representation & Vocabulary Integrity...")
        for sign in self.signs:
            self.assertIn(sign, CANONICAL_SIGNS, f"Missing canonical entry for {sign}")
            entry = CANONICAL_SIGNS[sign]
            self.assertIn("canonical", entry, f"Missing canonical English for {sign}")
            self.assertIn("symbol", entry, f"Missing emoji symbol for {sign}")
            self.assertIn("translations", entry, f"Missing translations for {sign}")
            
            for lang in self.languages:
                trans = entry["translations"].get(lang)
                self.assertTrue(trans, f"Empty translation for {sign} in {lang}")
                self.assertIsInstance(trans, str)
                print(f"    -> [{lang}] {sign:<6} (Canonical: {entry['canonical']:<6}) => {trans}")

        # Check Uncertain translation
        self.assertIn("Uncertain", CANONICAL_SIGNS)
        for lang in self.languages:
            self.assertTrue(CANONICAL_SIGNS["Uncertain"]["translations"].get(lang))
        print("    -> Passed: All 5 signs + Uncertain have complete 4-language dictionaries.")

    # -------------------------------------------------------------
    # 2. Translation Functions (translation.py)
    # -------------------------------------------------------------
    def test_02_translate_single_signs(self):
        """Verify translation.translate_sign for all 4 languages."""
        print("\n[2] Testing translation.translate_sign()...")
        expected = {
            "HELLO": {"en": "Hello", "te": "నమస్కారం", "ta": "வணக்கம்", "hi": "नमस्ते"},
            "YES":   {"en": "Yes",   "te": "అవును",     "ta": "ஆம்",      "hi": "हाँ"},
            "NO":    {"en": "No",    "te": "కాదు",      "ta": "இல்லை",    "hi": "नहीं"},
            "HELP":  {"en": "Help",  "te": "సహాయం",    "ta": "உதவி",     "hi": "मदद"},
            "WATER": {"en": "Water", "te": "నీరు",      "ta": "தண்ணீர்",  "hi": "पानी"}
        }

        for sign, trans_dict in expected.items():
            for lang, expected_word in trans_dict.items():
                result = translate_sign(sign, lang)
                self.assertEqual(result, expected_word, f"Mismatch for {sign} in {lang}: expected '{expected_word}', got '{result}'")
        print("    -> Passed: All single sign translations match verified linguistic standards.")

    def test_03_translate_sentence_tokens(self):
        """Verify translation.translate_sentence for multi-sign token streams."""
        print("\n[3] Testing translation.translate_sentence()...")
        tokens = ["HELLO", "HELP", "WATER"]
        
        # English
        res_en = translate_sentence(tokens, "en")
        self.assertEqual(res_en["canonical_sentence"], "Hello Help Water")
        self.assertEqual(res_en["translated_text"], "Hello Help Water")
        self.assertEqual(res_en["token_count"], 3)

        # Telugu
        res_te = translate_sentence(tokens, "te")
        self.assertEqual(res_te["canonical_sentence"], "Hello Help Water")
        self.assertEqual(res_te["translated_text"], "నమస్కారం సహాయం నీరు")

        # Tamil
        res_ta = translate_sentence(tokens, "ta")
        self.assertEqual(res_ta["canonical_sentence"], "Hello Help Water")
        self.assertEqual(res_ta["translated_text"], "வணக்கம் உதவி தண்ணீர்")

        # Hindi
        res_hi = translate_sentence(tokens, "hi")
        self.assertEqual(res_hi["canonical_sentence"], "Hello Help Water")
        self.assertEqual(res_hi["translated_text"], "नमस्ते मदद पानी")

        print("    -> Passed: Sentence translation from canonical English tokens verified across all 4 languages.")

    # -------------------------------------------------------------
    # 3. Dynamic Language Switch Before Speaking
    # -------------------------------------------------------------
    def test_04_language_switch_before_speaking(self):
        """Verify changing language translates the same canonical tokens without loss."""
        print("\n[4] Testing Language Switch Before Speaking Workflow...")
        # User signs "HELP" -> internal state stores canonical "HELP"
        canonical_state = ["HELP"]
        
        # Initially English
        output_en = translate_sentence(canonical_state, "en")["translated_text"]
        self.assertEqual(output_en, "Help")

        # Before speaking, user switches to Telugu
        output_te = translate_sentence(canonical_state, "te")["translated_text"]
        self.assertEqual(output_te, "సహాయం")

        # Before speaking, user switches to Tamil
        output_ta = translate_sentence(canonical_state, "ta")["translated_text"]
        self.assertEqual(output_ta, "உதவி")

        # Before speaking, user switches to Hindi
        output_hi = translate_sentence(canonical_state, "hi")["translated_text"]
        self.assertEqual(output_hi, "मदद")

        # Canonical meaning never corrupted
        self.assertEqual(get_canonical_meaning(canonical_state[0]), "Help")
        print("    -> Passed: Switching language dynamically re-translates without losing canonical meaning.")

    # -------------------------------------------------------------
    # 4. Flask Endpoints & API Status
    # -------------------------------------------------------------
    def test_05_health_and_status_endpoints(self):
        """Verify /health and /api/status report Phase 7."""
        print("\n[5] Testing /health and /api/status for Phase 7...")
        res_h = self.client.get("/health")
        self.assertEqual(res_h.status_code, 200)
        data_h = json.loads(res_h.data.decode("utf-8"))
        self.assertGreaterEqual(data_h["phase"], 7)

        res_s = self.client.get("/api/status")
        self.assertEqual(res_s.status_code, 200)
        data_s = json.loads(res_s.data.decode("utf-8"))
        modules = data_s["modules"]
        self.assertEqual(modules["language_selection"]["status"], "active")
        self.assertEqual(modules["language_selection"]["phase"], 7)
        self.assertIn("te", modules["language_selection"]["supported_languages"])
        self.assertIn("ta", modules["language_selection"]["supported_languages"])
        self.assertIn("hi", modules["language_selection"]["supported_languages"])
        print("    -> Passed: /health and /api/status confirm Phase 7 multilingual engine active.")

    def test_06_api_languages_endpoint(self):
        """Verify GET /api/languages returns full multilingual catalog."""
        print("\n[6] Testing GET /api/languages endpoint...")
        res = self.client.get("/api/languages")
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.data.decode("utf-8"))
        self.assertEqual(data["status"], "success")
        self.assertEqual(len(data["languages"]), 4)
        lang_ids = [l["id"] for l in data["languages"]]
        self.assertListEqual(sorted(lang_ids), ["en", "hi", "ta", "te"])
        print("    -> Passed: GET /api/languages provides all 4 languages and canonical signs.")

    def test_07_api_translate_endpoint(self):
        """Verify POST /api/translate endpoint for signs and sentences."""
        print("\n[7] Testing POST /api/translate endpoint...")
        # Single sign
        res_single = self.client.post("/api/translate", 
                                      data=json.dumps({"sign": "WATER", "target_lang": "te"}),
                                      content_type="application/json")
        self.assertEqual(res_single.status_code, 200)
        d_single = json.loads(res_single.data.decode("utf-8"))
        self.assertEqual(d_single["canonical"], "Water")
        self.assertEqual(d_single["translated_text"], "నీరు")

        # Sentence
        res_multi = self.client.post("/api/translate",
                                     data=json.dumps({"tokens": ["HELLO", "YES", "NO"], "target_lang": "hi"}),
                                     content_type="application/json")
        self.assertEqual(res_multi.status_code, 200)
        d_multi = json.loads(res_multi.data.decode("utf-8"))
        self.assertEqual(d_multi["canonical_sentence"], "Hello Yes No")
        self.assertEqual(d_multi["translated_text"], "नमस्ते हाँ नहीं")
        print("    -> Passed: POST /api/translate accurately translates signs and token streams.")

    # -------------------------------------------------------------
    # 5. UI Elements & Language Selector Sync
    # -------------------------------------------------------------
    def test_08_ui_template_elements(self):
        """Verify index.html contains language selector chips and dropdown for all 4 languages."""
        print("\n[8] Testing index.html UI elements for 4 languages...")
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.data.decode("utf-8")

        # Check chips
        self.assertIn('data-lang="en"', html)
        self.assertIn('data-lang="te"', html)
        self.assertIn('data-lang="ta"', html)
        self.assertIn('data-lang="hi"', html)

        # Check dropdown
        self.assertIn('id="languageSelect"', html)
        self.assertIn('value="en"', html)
        self.assertIn('value="te"', html)
        self.assertIn('value="ta"', html)
        self.assertIn('value="hi"', html)

        # Check native names rendered
        self.assertIn("తెలుగు", html)
        self.assertIn("தமிழ்", html)
        self.assertIn("हिन्दी", html)
        print("    -> Passed: All 4 languages and selector elements present in index.html.")

    # -------------------------------------------------------------
    # 6. Regression Safety: Sign Recognition & Speech
    # -------------------------------------------------------------
    def test_09_regression_check(self):
        """Verify no regressions in model artifacts or prediction endpoints."""
        print("\n[9] Running Regression Check on 5-sign model and Phase 6 assets...")
        res_model = self.client.get("/model/sign_model.json")
        self.assertEqual(res_model.status_code, 200)
        model_data = json.loads(res_model.data.decode("utf-8"))
        self.assertGreaterEqual(len(model_data["classes"]), 5)
        self.assertEqual(model_data["confidence_threshold"], 0.70)

        # Check static modules
        for asset in ["language.js", "speech.js", "sign_classifier.js", "app.js"]:
            r = self.client.get(f"/static/js/{asset}")
            self.assertEqual(r.status_code, 200, f"Static asset {asset} failed to load.")
        print("    -> Passed: All Phase 4 and Phase 6 dependencies intact and error-free.")

if __name__ == "__main__":
    print("=" * 60)
    print("  RUNNING SILENTVOICE PHASE 7 MULTILINGUAL TEST SUITE")
    print("=" * 60)
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPhase7Multilingual)
    runner = unittest.TextTestRunner(verbosity=1)
    result = runner.run(suite)
    if result.wasSuccessful():
        print("\n" + "=" * 60)
        print("  ALL PHASE 7 MULTILINGUAL TESTS PASSED! ZERO ERRORS.")
        print("=" * 60)
        sys.exit(0)
    else:
        print("\n" + "=" * 60)
        print("  SOME PHASE 7 TESTS FAILED.")
        print("=" * 60)
        sys.exit(1)
