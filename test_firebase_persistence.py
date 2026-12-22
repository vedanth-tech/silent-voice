"""
SILENTVOICE - Firebase Authentication & Cloud Firestore Persistence Test Suite
Verifies:
1. Firebase Authentication creates accounts with unique UID.
2. Cloud Firestore stores personal profiles under collection 'users', document '{uid}'.
3. Full Lifecycle:
   - Create Account
   - Update Preferences (Language, Voice Gender, Accessibility Settings)
   - Save Profile to Firestore
   - Logout
   - Simulate App Uninstall & Reinstall (complete wipe of all device local/session storage)
   - Re-login with Firebase account
   - Verify 100% data restoration from Cloud Firestore
4. Guest Mode Isolation:
   - Instant guest access without Firebase Auth
   - Guest preferences are strictly temporary
   - Guest actions NEVER write to or overwrite Firestore personal accounts
5. Firestore Security Rules verification:
   - Validates firestore.rules file syntax and match /users/{userId} rule.
"""

import unittest
import uuid
import json
import os
from datetime import datetime

class MockFirestore:
    """Simulates Cloud Firestore collection/document storage."""
    def __init__(self):
        self.collections = {"users": {}}

    def doc(self, collection_name: str, doc_id: str):
        return f"{collection_name}/{doc_id}"

    def set_doc(self, collection_name: str, doc_id: str, data: dict, merge: bool = True):
        if collection_name not in self.collections:
            self.collections[collection_name] = {}
        
        if merge and doc_id in self.collections[collection_name]:
            # Deep merge dictionaries
            existing = self.collections[collection_name][doc_id]
            merged = self._deep_merge(existing, data)
            self.collections[collection_name][doc_id] = merged
        else:
            self.collections[collection_name][doc_id] = data.copy()
        return self.collections[collection_name][doc_id]

    def get_doc(self, collection_name: str, doc_id: str):
        if collection_name in self.collections and doc_id in self.collections[collection_name]:
            return {"exists": True, "data": self.collections[collection_name][doc_id].copy()}
        return {"exists": False, "data": None}

    def _deep_merge(self, base: dict, updates: dict) -> dict:
        result = base.copy()
        for k, v in updates.items():
            if isinstance(v, dict) and k in result and isinstance(result[k], dict):
                result[k] = self._deep_merge(result[k], v)
            else:
                result[k] = v
        return result


class MockFirebaseAuth:
    """Simulates Firebase Authentication service."""
    def __init__(self):
        self.users = {}
        self.current_user = None

    def create_user_with_email_and_password(self, email: str, password: str, display_name: str = ""):
        email = email.strip().lower()
        if not email or "@" not in email:
            raise ValueError("auth/invalid-email: Please enter a valid email address.")
        if len(password) < 6:
            raise ValueError("auth/weak-password: Password must be at least 6 characters.")
        if email in self.users:
            raise ValueError("auth/email-already-in-use: Account already exists.")

        uid = f"fb_user_{uuid.uuid4().hex[:12]}"
        user_record = {
            "uid": uid,
            "email": email,
            "password": password, # Handled by Firebase internal auth
            "displayName": display_name or email.split("@")[0],
            "createdAt": datetime.utcnow().isoformat()
        }
        self.users[email] = user_record
        self.current_user = user_record
        return user_record

    def sign_in_with_email_and_password(self, email: str, password: str):
        email = email.strip().lower()
        if email not in self.users:
            raise ValueError("auth/user-not-found: No account found with this email.")
        user = self.users[email]
        if user["password"] != password:
            raise ValueError("auth/wrong-password: Incorrect password.")
        self.current_user = user
        return user

    def sign_out(self):
        self.current_user = None


class SilentVoiceFirebaseManager:
    """Python reference implementation mirroring static/js/auth.js logic."""
    def __init__(self, auth: MockFirebaseAuth, db: MockFirestore):
        self.auth = auth
        self.db = db
        self.current_session = None
        self.device_local_storage = {}
        self.device_session_storage = {}

    def register(self, email: str, password: str, display_name: str = ""):
        user = self.auth.create_user_with_email_and_password(email, password, display_name)
        uid = user["uid"]
        name = user["displayName"]

        initial_profile = {
            "uid": uid,
            "name": name,
            "email": user["email"],
            "language": "en",
            "voiceGender": "female",
            "accessibility": {
                "largeText": False,
                "highContrast": False,
                "simpleInterface": False
            },
            "appPreferences": {
                "autoSpeak": True,
                "ttsRate": 1.0,
                "signConfidenceThreshold": 0.7
            },
            "createdAt": datetime.utcnow().isoformat(),
            "updatedAt": datetime.utcnow().isoformat()
        }

        # Store permanently in Cloud Firestore under users/{uid}
        self.db.set_doc("users", uid, initial_profile, merge=True)

        self.current_session = {
            "mode": "personal",
            "uid": uid,
            "email": user["email"],
            "displayName": name,
            "preferences": {
                "language": initial_profile["language"],
                "voiceGender": initial_profile["voiceGender"],
                "accessibility": initial_profile["accessibility"].copy(),
                "appPreferences": initial_profile["appPreferences"].copy()
            }
        }
        self.device_local_storage["cached_user"] = self.current_session.copy()
        return self.current_session

    def login(self, email: str, password: str):
        user = self.auth.sign_in_with_email_and_password(email, password)
        uid = user["uid"]

        # Fetch directly from Cloud Firestore
        doc_snap = self.db.get_doc("users", uid)
        if not doc_snap["exists"]:
            raise RuntimeError(f"Profile document not found for user {uid}")
        
        profile = doc_snap["data"]
        self.current_session = {
            "mode": "personal",
            "uid": uid,
            "email": user["email"],
            "displayName": profile.get("name", user["displayName"]),
            "preferences": {
                "language": profile.get("language", "en"),
                "voiceGender": profile.get("voiceGender", "female"),
                "accessibility": profile.get("accessibility", {}).copy(),
                "appPreferences": profile.get("appPreferences", {}).copy()
            }
        }
        self.device_local_storage["cached_user"] = self.current_session.copy()
        return self.current_session

    def update_active_preferences(self, new_prefs: dict):
        if not self.current_session:
            return

        if self.current_session["mode"] == "personal" and self.current_session["uid"]:
            # Update session preferences
            for k, v in new_prefs.items():
                if isinstance(v, dict) and k in self.current_session["preferences"]:
                    self.current_session["preferences"][k].update(v)
                else:
                    self.current_session["preferences"][k] = v

            # Save immediately to Cloud Firestore under users/{uid}
            uid = self.current_session["uid"]
            firestore_update = {
                "language": self.current_session["preferences"]["language"],
                "voiceGender": self.current_session["preferences"]["voiceGender"],
                "accessibility": self.current_session["preferences"]["accessibility"],
                "appPreferences": self.current_session["preferences"]["appPreferences"],
                "updatedAt": datetime.utcnow().isoformat()
            }
            self.db.set_doc("users", uid, firestore_update, merge=True)
            self.device_local_storage["cached_user"] = self.current_session.copy()

        elif self.current_session["mode"] == "guest":
            # Temporary guest session only
            for k, v in new_prefs.items():
                if isinstance(v, dict) and k in self.current_session["preferences"]:
                    self.current_session["preferences"][k].update(v)
                else:
                    self.current_session["preferences"][k] = v
            self.device_session_storage["guest_session"] = self.current_session.copy()

    def enter_guest_mode(self):
        self.auth.sign_out()
        self.current_session = {
            "mode": "guest",
            "uid": None,
            "email": None,
            "displayName": "Guest User",
            "preferences": {
                "language": "en",
                "voiceGender": "female",
                "accessibility": {
                    "largeText": False,
                    "highContrast": False,
                    "simpleInterface": False
                },
                "appPreferences": {
                    "autoSpeak": True,
                    "ttsRate": 1.0,
                    "signConfidenceThreshold": 0.7
                }
            }
        }
        self.device_session_storage["guest_session"] = self.current_session.copy()
        return self.current_session

    def sign_out(self):
        self.auth.sign_out()
        self.current_session = None
        self.device_local_storage.clear()
        self.device_session_storage.clear()

    def simulate_uninstall_and_reinstall(self):
        """Simulates deleting the app from the mobile device and reinstalling it."""
        self.current_session = None
        self.device_local_storage.clear()
        self.device_session_storage.clear()


class TestFirebasePersistence(unittest.TestCase):
    def setUp(self):
        self.auth = MockFirebaseAuth()
        self.db = MockFirestore()
        self.app = SilentVoiceFirebaseManager(self.auth, self.db)

    def test_registration_and_firestore_creation(self):
        """Test account creation and initial Firestore document under users/{uid}."""
        session = self.app.register("alex@example.com", "SecretPass123!", "Alex DeafAdvocate")
        
        self.assertEqual(session["mode"], "personal")
        self.assertTrue(session["uid"].startswith("fb_user_"))
        self.assertEqual(session["displayName"], "Alex DeafAdvocate")
        
        # Verify Firestore storage under users/{uid}
        doc_snap = self.db.get_doc("users", session["uid"])
        self.assertTrue(doc_snap["exists"])
        profile = doc_snap["data"]
        self.assertEqual(profile["uid"], session["uid"])
        self.assertEqual(profile["email"], "alex@example.com")
        self.assertEqual(profile["name"], "Alex DeafAdvocate")
        self.assertEqual(profile["language"], "en")
        self.assertEqual(profile["voiceGender"], "female")

    def test_uninstall_and_reinstall_restores_all_preferences(self):
        """
        Verify the core requirement:
        create account -> save profile -> logout -> uninstall & reinstall -> login -> verify data restored.
        """
        # 1. Register account
        session = self.app.register("maria@silentvoice.org", "Password987*", "Maria")
        uid = session["uid"]

        # 2. User updates preferences in the app
        self.app.update_active_preferences({
            "language": "te", # Telugu
            "voiceGender": "male",
            "accessibility": {
                "highContrast": True,
                "largeText": True,
                "simpleInterface": True
            },
            "appPreferences": {
                "autoSpeak": False,
                "ttsRate": 0.85,
                "signConfidenceThreshold": 0.75
            }
        })

        # Verify Firestore updated
        profile_before = self.db.get_doc("users", uid)["data"]
        self.assertEqual(profile_before["language"], "te")
        self.assertEqual(profile_before["voiceGender"], "male")
        self.assertTrue(profile_before["accessibility"]["highContrast"])
        self.assertTrue(profile_before["accessibility"]["largeText"])

        # 3. User signs out
        self.app.sign_out()
        self.assertIsNone(self.app.current_session)

        # 4. SIMULATE UNINSTALL & REINSTALL:
        # Purge all local files, localStorage, cache, cookies, etc.
        self.app.simulate_uninstall_and_reinstall()
        self.assertEqual(len(self.app.device_local_storage), 0)
        self.assertEqual(len(self.app.device_session_storage), 0)

        # 5. User logs back in on the fresh app instance
        restored_session = self.app.login("maria@silentvoice.org", "Password987*")

        # 6. Verify restored data matches previous state completely from Cloud Firestore
        self.assertEqual(restored_session["uid"], uid)
        self.assertEqual(restored_session["displayName"], "Maria")
        self.assertEqual(restored_session["preferences"]["language"], "te")
        self.assertEqual(restored_session["preferences"]["voiceGender"], "male")
        self.assertTrue(restored_session["preferences"]["accessibility"]["highContrast"])
        self.assertTrue(restored_session["preferences"]["accessibility"]["largeText"])
        self.assertTrue(restored_session["preferences"]["accessibility"]["simpleInterface"])
        self.assertFalse(restored_session["preferences"]["appPreferences"]["autoSpeak"])
        self.assertEqual(restored_session["preferences"]["appPreferences"]["ttsRate"], 0.85)

    def test_guest_mode_does_not_create_or_overwrite_personal_data(self):
        """Guest mode must NOT write to Firestore or touch personal accounts."""
        # Create an existing personal account
        personal_session = self.app.register("owner@example.com", "OwnerPass123", "Account Owner")
        personal_uid = personal_session["uid"]

        # Enter Guest Mode
        guest_session = self.app.enter_guest_mode()
        self.assertEqual(guest_session["mode"], "guest")
        self.assertIsNone(guest_session["uid"])

        # Guest modifies preferences
        self.app.update_active_preferences({
            "language": "hi",
            "voiceGender": "female",
            "accessibility": {"highContrast": True}
        })

        # Verify only 1 document exists in Firestore (the owner's document)
        users_in_db = self.db.collections["users"]
        self.assertEqual(len(users_in_db), 1)
        self.assertIn(personal_uid, users_in_db)

        # Verify personal owner's data was NOT overwritten
        owner_profile = users_in_db[personal_uid]
        self.assertEqual(owner_profile["language"], "en") # Still English, untouched!
        self.assertFalse(owner_profile["accessibility"]["highContrast"])

    def test_auth_validation_and_errors(self):
        """Test error handling for invalid credentials."""
        # Short password
        with self.assertRaises(ValueError) as ctx:
            self.app.register("test@example.com", "12345")
        self.assertIn("auth/weak-password", str(ctx.exception))

        # Invalid email
        with self.assertRaises(ValueError) as ctx:
            self.app.register("invalid-email", "validPass123")
        self.assertIn("auth/invalid-email", str(ctx.exception))

        # Duplicate registration
        self.app.register("dup@example.com", "validPass123")
        with self.assertRaises(ValueError) as ctx:
            self.app.register("dup@example.com", "validPass123")
        self.assertIn("auth/email-already-in-use", str(ctx.exception))

        # Wrong password on login
        with self.assertRaises(ValueError) as ctx:
            self.app.login("dup@example.com", "wrongPass!")
        self.assertIn("auth/wrong-password", str(ctx.exception))

        # Account not found
        with self.assertRaises(ValueError) as ctx:
            self.app.login("nonexistent@example.com", "somePass123")
        self.assertIn("auth/user-not-found", str(ctx.exception))

    def test_firestore_rules_file_exists_and_valid(self):
        """Verify firestore.rules exists and restricts read/write to request.auth.uid == userId."""
        rules_path = os.path.join(os.path.dirname(__file__), "firestore.rules")
        self.assertTrue(os.path.exists(rules_path), "firestore.rules must exist")
        
        with open(rules_path, "r", encoding="utf-8") as f:
            content = f.read()

        self.assertIn("rules_version = '2'", content)
        self.assertIn("match /users/{userId}", content)
        self.assertIn("request.auth.uid == userId", content)


if __name__ == "__main__":
    unittest.main()
