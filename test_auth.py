"""
SILENTVOICE - Dual-Access Authentication & Session Unit Tests
Verifies:
1. Personal User Registration with PBKDF2 cryptographic hashing
2. Password security (no plaintext passwords stored)
3. Correct login verification & invalid password rejection
4. Preference isolation (Guest mode never overwrites Personal profile)
5. Session management & exit/sign-out state
"""

import unittest
import hashlib
import os
import json

class AuthSystemTest(unittest.TestCase):
    def setUp(self):
        self.accounts_db = {}
        self.active_session = None

    def hash_password_pbkdf2(self, password: str, salt: bytes, iterations: int = 100000) -> str:
        return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, iterations).hex()

    def register_user(self, email: str, password: str, display_name: str = ""):
        email = email.strip().lower()
        if not email or '@' not in email:
            raise ValueError("Invalid email")
        if len(password) < 6:
            raise ValueError("Password must be at least 6 characters")
        if email in self.accounts_db:
            raise ValueError("Account already exists")

        salt = os.urandom(16)
        pw_hash = self.hash_password_pbkdf2(password, salt)

        self.accounts_db[email] = {
            "email": email,
            "display_name": display_name or email.split('@')[0],
            "salt_hex": salt.hex(),
            "password_hash": pw_hash,
            "preferences": {
                "language": "en",
                "voiceGender": "female",
                "accessibility": {"largeText": False, "highContrast": False}
            }
        }
        return self.accounts_db[email]

    def login_user(self, email: str, password: str):
        email = email.strip().lower()
        if email not in self.accounts_db:
            raise ValueError("No account found")

        acc = self.accounts_db[email]
        salt = bytes.fromhex(acc["salt_hex"])
        computed = self.hash_password_pbkdf2(password, salt)

        if computed != acc["password_hash"]:
            raise ValueError("Incorrect password")

        self.active_session = {
            "mode": "personal",
            "email": email,
            "display_name": acc["display_name"],
            "preferences": acc["preferences"].copy()
        }
        return self.active_session

    def enter_guest_mode(self):
        self.active_session = {
            "mode": "guest",
            "email": None,
            "display_name": "Guest User",
            "preferences": {
                "language": "en",
                "voiceGender": "female",
                "accessibility": {"largeText": False, "highContrast": False}
            }
        }
        return self.active_session

    def update_preferences(self, new_prefs: dict):
        if not self.active_session:
            return
        self.active_session["preferences"].update(new_prefs)
        if self.active_session["mode"] == "personal":
            email = self.active_session["email"]
            self.accounts_db[email]["preferences"].update(new_prefs)

    def sign_out(self):
        self.active_session = None

    def test_registration_and_login_success(self):
        user = self.register_user("user@example.com", "securePass123", "Demo User")
        self.assertNotIn("securePass123", user["password_hash"])
        self.assertEqual(len(user["password_hash"]), 64) # sha256 hex length

        session = self.login_user("user@example.com", "securePass123")
        self.assertEqual(session["mode"], "personal")
        self.assertEqual(session["email"], "user@example.com")
        self.assertEqual(session["display_name"], "Demo User")

    def test_invalid_password_rejected(self):
        self.register_user("test@example.com", "mySecretPassword")
        with self.assertRaises(ValueError):
            self.login_user("test@example.com", "wrongPassword")

    def test_preference_preservation(self):
        self.register_user("pref@example.com", "pass123")
        self.login_user("pref@example.com", "pass123")

        self.update_preferences({"language": "te", "voiceGender": "male"})
        self.assertEqual(self.accounts_db["pref@example.com"]["preferences"]["language"], "te")
        self.assertEqual(self.accounts_db["pref@example.com"]["preferences"]["voiceGender"], "male")

        self.sign_out()
        self.assertIsNone(self.active_session)

        # Re-login should restore saved preferences
        new_session = self.login_user("pref@example.com", "pass123")
        self.assertEqual(new_session["preferences"]["language"], "te")
        self.assertEqual(new_session["preferences"]["voiceGender"], "male")

    def test_guest_mode_isolation(self):
        # Personal user exists with Telugu
        self.register_user("owner@example.com", "pass123")
        self.login_user("owner@example.com", "pass123")
        self.update_preferences({"language": "te", "voiceGender": "male"})
        self.sign_out()

        # Guest mode enters and sets Hindi and female
        guest = self.enter_guest_mode()
        self.assertEqual(guest["mode"], "guest")
        self.update_preferences({"language": "hi", "voiceGender": "female"})

        # Personal user preferences must remain unchanged
        self.assertEqual(self.accounts_db["owner@example.com"]["preferences"]["language"], "te")
        self.assertEqual(self.accounts_db["owner@example.com"]["preferences"]["voiceGender"], "male")

    def test_exit_navigation(self):
        self.enter_guest_mode()
        self.assertIsNotNone(self.active_session)
        self.sign_out()
        self.assertIsNone(self.active_session)

if __name__ == '__main__':
    unittest.main()
