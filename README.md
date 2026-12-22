# SILENTVOICE

> *"Giving a Voice to Every Sign."*

**AI-Powered Two-Way Sign Language to Text & Emotion-Aware Speech Assistant**  
**Phase 11** &mdash; 50 Signs &bull; 70-Dimensional Invariant Features &bull; Dual-Hand + Facial Expression Emotion &bull; Web, PWA & Android (Capacitor)

---

## Key Features

- **50-Sign Real-Time Recognition (`CLASS_01`–`CLASS_50`)**: Client-side Softmax classifier (`model/sign_model.json`, **92.83%** test accuracy on seeded landmark set) with 70 palm-aligned 3D rotation/scale/translation-invariant features, separation margin check, 5-frame hysteresis, and out-of-distribution `UNCERTAIN SIGN` safety.
- **Dual-Hand Tracking**: MediaPipe Hands tracking displaying `NO HAND DETECTED`, `LEFT HAND DETECTED`, `RIGHT HAND DETECTED`, or `BOTH HANDS DETECTED`, enforcing two-hand gestures (`HELP`, `STOP`, `EMERGENCY`, etc.).
- **Facial Expression & AI Emotion**: Autonomous 15 FPS MediaPipe FaceMesh detection (`NEUTRAL`, `HAPPY`, `SAD`, `SURPRISED`, `ANGRY`, or `FACE NOT DETECTED`) combined independently with the recognized sign to derive vocal delivery (`NEUTRAL`, `FRIENDLY`, `WARM`, `GENTLE`, `URGENT`, `EXCITED`).
- **Bujji Communication Companion**: Structured communication intent summary, polite sentence expansion across all 50 signs (with full client-side fallback), and one-click vocalization.
- **Multilingual Output & Speech**: **English**, **Telugu (తెలుగు)**, **Tamil (தமிழ்)**, and **Hindi (हिन्दी)** with dynamic re-translation, Auto-Speak (ON/OFF with debounce), Male/Female preference, 3-tier TTS (Android Native → Capacitor plugin → Web Speech API), and two-way Speech-to-Text.
- **Authentication & Privacy**: Access Portal (Login, Create Account, Forgot Password, Continue as Guest) backed by Firebase Auth + Cloud Firestore (`users/{uid}`) when configured, with local dev fallback. Camera and facial expression analysis run locally in your browser — video frames are never uploaded.
- **Accessibility Suite**: Large-Text mode, High-Contrast (yellow on black), Simple 3-step mode, Reduced Motion, font scaling, keyboard navigation, Escape modal dismissal, and live spoken captions.
- **Progressive Web App (PWA)**: Installable web app manifest, service worker caching of app shell & `sign_model.json`, SEO/OpenGraph metadata, and security headers.

---

## Quick Start

### 1. Build the Standalone Website (Zero-Dependency `dist/` Output)
```bash
npm run build:web    # Exports clean static website bundle into dist/
```
*(Optional: if you install Vite via `npm install --save-dev vite`, `npm run dev:vite`, `npm run build:vite`, and `npm run preview:vite` are also pre-configured with tree-shaken Firebase bundling.)*

### 2. Run the Full-Stack Flask Dev Server (Includes Live `/api/train` & `/api/dataset/*`)
```bash
pip install -r requirements.txt
python run.py        # Opens http://127.0.0.1:5000
```
For production WSGI deployment (e.g., Cloud Run / Render / Railway):
```bash
gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4
```

### 3. Build the Android APK (Capacitor Wrapper Preserved)
```bash
npm run build:mobile
npx cap sync android
# Then build android/app/build/outputs/apk/debug/app-debug.apk via Gradle + JDK 21
```

---

## Firebase Configuration

Copy `.env.example` to `.env` and fill in your real Firebase Web App credentials (never commit `.env`):
- For **Vite web builds** (`npm run build:web`): `VITE_FIREBASE_*` (or `SILENTVOICE_FIREBASE_*`)
- For **Flask** (`app.py`) & **Capacitor** (`scripts/build_mobile.js`): `SILENTVOICE_FIREBASE_*` (or `firebase.config.json`)
- Optional hosted Python API for live retraining on a static website: `VITE_API_BASE_URL` / `API_BASE_URL`
- Security rules live in [firestore.rules](file:///c:/Users/mokav/OneDrive/Desktop/silentvoice/firestore.rules) (`users/{uid}` isolated per authenticated user).

---

## Deployment

Ready-to-use configs are included for:
- **Vercel**: [vercel.json](file:///c:/Users/mokav/OneDrive/Desktop/silentvoice/vercel.json) (builds `dist/` with security & camera/mic `Permissions-Policy` headers)
- **Firebase Hosting + Firestore**: [firebase.json](file:///c:/Users/mokav/OneDrive/Desktop/silentvoice/firebase.json)
- **Python API (Render / Railway / Heroku-style)**: [Procfile](file:///c:/Users/mokav/OneDrive/Desktop/silentvoice/Procfile)

> **Important:** Browsers require **HTTPS** (or `localhost`) for `getUserMedia` camera access and `SpeechRecognition` microphone access.

---

## Automated Tests

```bash
# JavaScript / Browser Verification
node scripts/test_js_modules.mjs
node scripts/test_hand_and_face.mjs
node scripts/test_advanced_system.mjs
node scripts/test_sign_stability.mjs
node scripts/test_navigation_flow.mjs

# Python / Backend Verification
python test_phase4.py
python test_predefined_sign_tester.py
```

---

## Dataset & Model Honesty Note

The current `model/sign_model.json` (50 classes, 70 features, 92.83% accuracy) is trained on 3,003 samples in `dataset/landmarks/`, most of which are synthetic geometric poses generated by `scripts/seed_dataset.py` (60 per class) plus manually recorded samples. In standalone static web mode, the Data Collector exports anonymized 21-landmark JSON files locally (zero video uploaded) so you can collect real multi-user data and retrain with `python train.py`.
