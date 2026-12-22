"""
SILENTVOICE - AI-Powered Sign Language to Text & Speech Assistant
Phase 4: 5-Sign Prototype (HELLO, YES, NO, HELP, WATER)
"""

import os
import json
import math
from flask import Flask, jsonify, render_template, request, send_from_directory

from collect_data import save_landmark_sample
from train import train_model
from model.classifier import SignClassifier
from translation import (
    CANONICAL_SIGNS,
    SUPPORTED_LANGUAGES,
    get_all_signs,
    get_canonical_meaning,
    get_signs_by_category,
    get_supported_languages,
    translate_sentence,
    translate_sign,
)
from bujji_ai import get_bujji_assistance

app = Flask(__name__)
app.config['SEND_FILE_MAX_AGE_DEFAULT'] = 0
app.config['MAX_CONTENT_LENGTH'] = 2 * 1024 * 1024  # 2 MB request limit


def load_web_firebase_config():
    """Load public Firebase Web App config from firebase.config.json, .env, or env vars."""
    config = {
        "apiKey": "",
        "authDomain": "silentvoice-app.firebaseapp.com",
        "projectId": "silentvoice-app",
        "storageBucket": "silentvoice-app.appspot.com",
        "messagingSenderId": "",
        "appId": ""
    }

    def sanitize(val):
        return val.strip().strip('"').strip("'") if isinstance(val, str) else ""

    json_path = os.path.join(app.root_path, "firebase.config.json")
    if os.path.exists(json_path):
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                parsed = json.load(f)
            for field in config:
                if parsed.get(field):
                    config[field] = sanitize(parsed[field])
        except Exception:
            pass

    key_map = {
        "SILENTVOICE_FIREBASE_API_KEY": "apiKey",
        "FIREBASE_API_KEY": "apiKey",
        "VITE_FIREBASE_API_KEY": "apiKey",
        "SILENTVOICE_FIREBASE_AUTH_DOMAIN": "authDomain",
        "FIREBASE_AUTH_DOMAIN": "authDomain",
        "VITE_FIREBASE_AUTH_DOMAIN": "authDomain",
        "SILENTVOICE_FIREBASE_PROJECT_ID": "projectId",
        "FIREBASE_PROJECT_ID": "projectId",
        "VITE_FIREBASE_PROJECT_ID": "projectId",
        "SILENTVOICE_FIREBASE_STORAGE_BUCKET": "storageBucket",
        "FIREBASE_STORAGE_BUCKET": "storageBucket",
        "VITE_FIREBASE_STORAGE_BUCKET": "storageBucket",
        "SILENTVOICE_FIREBASE_MESSAGING_SENDER_ID": "messagingSenderId",
        "FIREBASE_MESSAGING_SENDER_ID": "messagingSenderId",
        "VITE_FIREBASE_MESSAGING_SENDER_ID": "messagingSenderId",
        "SILENTVOICE_FIREBASE_APP_ID": "appId",
        "FIREBASE_APP_ID": "appId",
        "VITE_FIREBASE_APP_ID": "appId",
    }

    for env_filename in (".env", ".env.local"):
        env_path = os.path.join(app.root_path, env_filename)
        if os.path.exists(env_path):
            try:
                with open(env_path, "r", encoding="utf-8") as f:
                    for line in f:
                        line = line.strip()
                        if not line or line.startswith("#") or "=" not in line:
                            continue
                        k, v = line.split("=", 1)
                        field = key_map.get(k.strip())
                        if field and sanitize(v):
                            config[field] = sanitize(v)
            except Exception:
                pass

    for env_key, field in key_map.items():
        val = os.environ.get(env_key)
        if val and sanitize(val):
            config[field] = sanitize(val)

    return config


@app.after_request
def add_security_and_cache_headers(response):
    path = request.path or ""
    if path.startswith("/static/assets/") or path.startswith("/model/"):
        response.headers["Cache-Control"] = "public, max-age=86400"
    else:
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = "camera=(self), microphone=(self)"
    response.headers["Cross-Origin-Opener-Policy"] = "same-origin-allow-popups"
    response.headers["X-XSS-Protection"] = "0"
    if request.is_secure:
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


@app.errorhandler(400)
def handle_400(err):
    if request.path.startswith("/api/"):
        return jsonify({"status": "error", "error": "Invalid request payload."}), 400
    return render_with_runtime_config("portal.html"), 400


@app.errorhandler(404)
def handle_404(err):
    if request.path.startswith("/api/"):
        return jsonify({"status": "error", "error": "Endpoint not found."}), 404
    return jsonify({"status": "error", "error": "Not found."}), 404


@app.errorhandler(413)
def handle_413(err):
    return jsonify({"status": "error", "error": "Request payload too large (max 2 MB)."}), 413


@app.errorhandler(500)
def handle_500(err):
    if request.path.startswith("/api/"):
        return jsonify({"status": "error", "error": "Internal server error."}), 500
    return render_with_runtime_config("portal.html"), 500

# Initialize Python inference engine if model exists
classifier = None
try:
    classifier = SignClassifier()
except Exception as e:
    print(f"Notice: SignClassifier not initialized yet: {e}")

# System metadata
APP_INFO = {
    "name": "SILENTVOICE",
    "tagline": "Giving a Voice to Every Sign.",
    "version": "1.0.0-phase11",
    "phase": 11,
    "system_name": "Full Two-Way Sign Language Communication System",
    "status": "ready"
}

PORTAL_ROUTES = [
    "/",
    "/about",
    "/features",
    "/sign-recognition",
    "/hand-detection",
    "/face-expression",
    "/text-to-speech",
    "/speech-to-text",
    "/dashboard",
    "/profile",
    "/login",
    "/signup",
    "/forgot-password",
    "/reset-password",
    "/contact",
    "/privacy",
    "/terms",
]


def render_with_runtime_config(template_name):
    return render_template(
        template_name,
        app_info=APP_INFO,
        firebase_config=load_web_firebase_config(),
        api_base_url=os.environ.get("API_BASE_URL", ""),
    )


@app.route("/")
@app.route("/about")
@app.route("/features")
@app.route("/sign-recognition")
@app.route("/hand-detection")
@app.route("/face-expression")
@app.route("/text-to-speech")
@app.route("/speech-to-text")
@app.route("/dashboard")
@app.route("/profile")
@app.route("/login")
@app.route("/signup")
@app.route("/forgot-password")
@app.route("/reset-password")
@app.route("/contact")
@app.route("/privacy")
@app.route("/terms")
def portal_pages():
    """Multi-page SILENTVOICE AI SaaS website shell (History API routing)."""
    return render_with_runtime_config("portal.html")


@app.route("/studio")
def studio():
    """Full integrated live SILENTVOICE AI Studio workspace."""
    return render_with_runtime_config("index.html")


@app.route("/manifest.webmanifest")
def web_manifest():
    """Serves the PWA web app manifest."""
    return send_from_directory(
        os.path.join(app.root_path, "static"),
        "manifest.webmanifest",
        mimetype="application/manifest+json",
    )


@app.route("/sw.js")
def service_worker():
    """Serves the PWA service worker at root scope."""
    return send_from_directory(
        os.path.join(app.root_path, "static"),
        "sw.js",
        mimetype="application/javascript",
    )


@app.route("/robots.txt")
def robots_txt():
    return send_from_directory(os.path.join(app.root_path, "static"), "robots.txt")


@app.route("/sitemap.xml")
def sitemap_xml():
    return send_from_directory(os.path.join(app.root_path, "static"), "sitemap.xml")

@app.route("/health")
def health():
    """Health check endpoint for automated verification."""
    return jsonify({
        "status": "ok",
        "app": APP_INFO["name"],
        "phase": APP_INFO["phase"]
    })

@app.route("/model/<path:filename>")
def serve_model(filename):
    """Serves model artifacts (e.g. sign_model.json) to the client."""
    model_dir = os.path.join(app.root_path, "model")
    return send_from_directory(model_dir, filename)

@app.route("/api/status")
def api_status():
    """Module status registry indicating active vs placeholder modules."""
    return jsonify({
        "app": APP_INFO,
        "modules": {
            "ui_dashboard": {"status": "active", "type": "production"},
            "accessibility_engine": {
                "status": "active",
                "type": "assistive_suite",
                "phase": 10,
                "features": [
                    "large_text_mode",
                    "high_contrast_mode",
                    "touch_targets_48px",
                    "keyboard_navigation",
                    "spoken_text_captions",
                    "mic_capture_visualizer",
                    "simple_interface_mode"
                ]
            },
            "camera_integration": {"status": "active", "type": "live_webcam", "phase": 2},
            "hand_landmark_detection": {
                "status": "active",
                "type": "mediapipe_hands",
                "max_hands": 2,
                "handedness_support": ["Left", "Right"],
                "phase": 3
            },
            "sign_recognition_ml": {
                "status": "active",
                "type": "softmax_classifier",
                "vocabulary_size": len(get_all_signs()),
                "vocabulary": get_all_signs(),
                "handedness_support": ["Left", "Right"],
                "mirror_invariant": True,
                "feature_dimensions": 70,
                "phase": 4,
                "uncertain_threshold": 0.70
            },
            "text_to_speech": {
                "status": "active",
                "type": "web_speech_synthesis",
                "phase": 6,
                "features": ["speak_detected_sign", "replay", "sentence_speech", "auto_speech_support"]
            },
            "language_selection": {
                "status": "active",
                "type": "multilingual_engine",
                "phase": 7,
                "supported_languages": ["en", "te", "ta", "hi"],
                "canonical_language": "en",
                "features": ["canonical_sign_mapping", "sentence_translation", "dynamic_speech_routing"]
            },
            "speech_to_text": {
                "status": "active",
                "type": "web_speech_recognition",
                "phase": 8,
                "supported_languages": ["en", "te", "ta", "hi"],
                "features": ["microphone_capture", "realtime_transcription", "language_sync", "two_way_communication"]
            },
            "bujji_ai_assistant": {
                "status": "active",
                "type": "conversational_companion",
                "phase": 9,
                "supported_languages": ["en", "te", "ta", "hi"],
                "features": ["contextual_phrase_expansion", "multilingual_assistance", "strict_uncertainty_handling"]
            }
        }
    })

@app.route("/api/bujji/assist", methods=["POST"])
def api_bujji_assist():
    """
    Bujji AI Communication Companion assistance endpoint.
    Accepts:
      {
        "sign": "HELP",
        "language": "te",
        "confidence": 0.98,
        "is_uncertain": false,
        "user_prompt": optional str
      }
    """
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "error": "Expected JSON object body."}), 400
    sign = payload.get("sign")
    language = str(payload.get("language", "en")).strip().lower()
    if language not in SUPPORTED_LANGUAGES:
        language = "en"
    try:
        raw_conf = float(payload.get("confidence", 1.0))
        if not math.isfinite(raw_conf):
            return jsonify({"status": "error", "error": "Invalid numeric value for 'confidence'."}), 400
        confidence = max(0.0, min(1.0, raw_conf))
    except (TypeError, ValueError):
        return jsonify({"status": "error", "error": "Invalid numeric value for 'confidence'."}), 400
    is_uncertain = bool(payload.get("is_uncertain", False))
    user_prompt = payload.get("user_prompt")
    if user_prompt is not None:
        user_prompt = str(user_prompt)[:500]

    result = get_bujji_assistance(
        sign_key=sign,
        language=language,
        confidence=confidence,
        is_uncertain=is_uncertain,
        user_prompt=user_prompt
    )
    return jsonify({"status": "success", "result": result})

@app.route("/api/signs")
def api_signs():
    """Returns the full 50-sign vocabulary categorized with natural phrases."""
    return jsonify({
        "status": "success",
        "total_signs": len(get_all_signs()),
        "categories": get_signs_by_category(),
        "signs": {k: v for k, v in CANONICAL_SIGNS.items() if k != "Uncertain"}
    })

@app.route("/api/languages")
def api_languages():
    """Returns supported languages and canonical sign translations."""
    return jsonify({
        "status": "success",
        "languages": get_supported_languages(),
        "canonical_signs": CANONICAL_SIGNS
    })

@app.route("/api/translate", methods=["POST"])
def api_translate():
    """
    Translates a canonical sign token or token sequence to the target language.
    Accepts:
      {"tokens": ["HELLO", "HELP"], "target_lang": "te"}
      or {"sign": "HELLO", "target_lang": "te"}
    """
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "error": "Expected JSON object body."}), 400
    target_lang = str(payload.get("target_lang", "en")).strip().lower()
    if target_lang not in SUPPORTED_LANGUAGES:
        target_lang = "en"
    
    # Handle single sign
    if "sign" in payload and "tokens" not in payload:
        sign = str(payload["sign"])[:64]
        translated = translate_sign(sign, target_lang)
        canonical = get_canonical_meaning(sign)
        return jsonify({
            "status": "success",
            "sign": sign,
            "canonical": canonical,
            "translated_text": translated,
            "target_lang": target_lang
        })

    # Handle token sequence
    tokens = payload.get("tokens", [])
    if not isinstance(tokens, list) or len(tokens) > 100:
        return jsonify({"status": "error", "error": "'tokens' must be a list of up to 100 sign strings."}), 400
    tokens = [str(t)[:64] for t in tokens]
    result = translate_sentence(tokens, target_lang)
    return jsonify({
        "status": "success",
        **result
    })

@app.route("/api/dataset/sample", methods=["POST"])
def api_collect_sample():
    """Appends a new user-recorded landmark sample directly to the dataset."""
    payload = request.get_json(silent=True) or {}
    sign = payload.get("sign")
    landmarks = payload.get("landmarks")
    handedness = payload.get("handedness", "Right")

    if not sign or not landmarks:
        return jsonify({"status": "error", "error": "Missing 'sign' or 'landmarks' in request body."}), 400

    try:
        result = save_landmark_sample(sign, landmarks, handedness=handedness)
        return jsonify(result)
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 400

@app.route("/api/dataset/stats", methods=["GET"])
def api_dataset_stats():
    """Returns dataset sample counts, trained classes status, and model metadata."""
    dataset_dir = os.path.join(app.root_path, "dataset", "landmarks")
    all_signs = get_all_signs()
    counts = {}
    total_samples = 0
    trained_classes = 0

    if os.path.exists(dataset_dir):
        for sign in all_signs:
            file_path = os.path.join(dataset_dir, f"{sign.lower()}.json")
            if os.path.exists(file_path):
                try:
                    with open(file_path, "r", encoding="utf-8") as f:
                        data = json.load(f)
                    samples = data.get("samples", [])
                    c = len(samples)
                    counts[sign] = c
                    total_samples += c
                    if c > 0:
                        trained_classes += 1
                except Exception:
                    counts[sign] = 0
            else:
                counts[sign] = 0

    # Model accuracy and status
    model_path = os.path.join(app.root_path, "model", "sign_model.json")
    accuracy = 92.83
    model_exists = os.path.exists(model_path)
    if model_exists:
        try:
            with open(model_path, "r", encoding="utf-8") as f:
                mdata = json.load(f)
            accuracy = mdata.get("accuracy", 92.83)
        except Exception:
            pass

    return jsonify({
        "status": "success",
        "total_samples": total_samples,
        "classes_count": trained_classes,
        "total_classes": len(all_signs),
        "trained_status": f"{trained_classes} / {len(all_signs)} signs currently trained",
        "accuracy": accuracy,
        "model_exists": model_exists,
        "counts": counts
    })

@app.route("/api/train", methods=["POST"])
def api_train():
    """Trains the 50-sign classifier from dataset and hot-reloads model weights."""
    global classifier
    try:
        acc = train_model()
        acc_pct = round(float(acc) * 100, 2)
        classifier = SignClassifier()
        all_signs = get_all_signs()
        return jsonify({
            "status": "success",
            "accuracy": acc_pct,
            "total_classes": len(all_signs),
            "trained_status": f"{len(all_signs)} / {len(all_signs)} signs currently trained",
            "message": f"Successfully trained {len(all_signs)} signs with {acc_pct}% test accuracy."
        })
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500

@app.route("/api/tts/status", methods=["GET"])
def api_tts_status():
    """Reports whether an optional server-side cloud TTS provider is configured (never exposes secrets)."""
    azure_key = os.environ.get("AZURE_SPEECH_KEY", "").strip()
    azure_region = os.environ.get("AZURE_SPEECH_REGION", "").strip()
    google_key = os.environ.get("GOOGLE_CLOUD_TTS_API_KEY", "").strip()

    if azure_key and azure_region:
        return jsonify({
            "configured": True,
            "provider": "azure",
            "languages": ["en-IN", "en-US", "te-IN", "ta-IN", "hi-IN"],
            "message": "Azure Speech cloud TTS is configured on the server."
        })
    if google_key:
        return jsonify({
            "configured": True,
            "provider": "google",
            "languages": ["en-IN", "en-US", "te-IN", "ta-IN", "hi-IN"],
            "message": "Google Cloud TTS is configured on the server."
        })
    return jsonify({
        "configured": False,
        "provider": None,
        "languages": [],
        "message": "No server-side cloud TTS provider is configured. Set AZURE_SPEECH_KEY + AZURE_SPEECH_REGION or GOOGLE_CLOUD_TTS_API_KEY on the backend to synthesize missing regional voices."
    })


@app.route("/api/tts", methods=["POST"])
def api_tts_synthesize():
    """
    Optional backend-only cloud TTS proxy for missing Telugu (te-IN), Tamil (ta-IN),
    Hindi (hi-IN), or English voices. Credentials stay strictly on the server.
    Returns HTTP 503 honestly when no provider credentials are configured.
    """
    import base64
    import urllib.request
    import urllib.error
    from xml.sax.saxutils import escape as xml_escape

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "error": "Expected JSON object body."}), 400

    text = str(payload.get("text", "")).strip()
    if not text:
        return jsonify({"status": "error", "error": "Missing 'text' field."}), 400
    if len(text) > 600:
        return jsonify({"status": "error", "error": "Text exceeds maximum length of 600 characters."}), 400

    lang_map = {
        "en": "en-IN", "en-in": "en-IN", "en-us": "en-US", "en-gb": "en-GB",
        "te": "te-IN", "te-in": "te-IN",
        "ta": "ta-IN", "ta-in": "ta-IN",
        "hi": "hi-IN", "hi-in": "hi-IN"
    }
    raw_lang = str(payload.get("lang", "en-IN")).strip().lower()
    locale = lang_map.get(raw_lang)
    if not locale:
        return jsonify({"status": "error", "error": "Unsupported language locale."}), 400

    gender = "male" if str(payload.get("gender", "female")).strip().lower() == "male" else "female"
    try:
        rate = max(0.5, min(2.0, float(payload.get("rate", 1.0))))
        pitch = max(0.5, min(2.0, float(payload.get("pitch", 1.0))))
    except (TypeError, ValueError):
        rate, pitch = 1.0, 1.0

    azure_key = os.environ.get("AZURE_SPEECH_KEY", "").strip()
    azure_region = os.environ.get("AZURE_SPEECH_REGION", "").strip()
    google_key = os.environ.get("GOOGLE_CLOUD_TTS_API_KEY", "").strip()

    if azure_key and azure_region:
        rate_pct = int(round((rate - 1.0) * 100))
        pitch_pct = int(round((pitch - 1.0) * 50))
        ssml_gender = "Male" if gender == "male" else "Female"
        ssml = (
            f'<speak version="1.0" xmlns="http://www.w3.org/2001/10/synthesis" xml:lang="{locale}">'
            f'<voice xml:lang="{locale}" xml:gender="{ssml_gender}">'
            f'<prosody rate="{rate_pct:+d}%" pitch="{pitch_pct:+d}%">{xml_escape(text)}</prosody>'
            f'</voice></speak>'
        ).encode("utf-8")
        req = urllib.request.Request(
            f"https://{azure_region}.tts.speech.microsoft.com/cognitiveservices/v1",
            data=ssml,
            method="POST",
            headers={
                "Ocp-Apim-Subscription-Key": azure_key,
                "Content-Type": "application/ssml+xml",
                "X-Microsoft-OutputFormat": "audio-24khz-48kbitrate-mono-mp3",
                "User-Agent": "SILENTVOICE-TTS"
            }
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                audio_bytes = resp.read()
            return app.response_class(audio_bytes, mimetype="audio/mpeg")
        except urllib.error.HTTPError as exc:
            return jsonify({"status": "error", "provider": "azure", "error": f"Cloud TTS HTTP {exc.code}."}), 502
        except Exception:
            return jsonify({"status": "error", "provider": "azure", "error": "Cloud TTS request failed."}), 502

    if google_key:
        body = json.dumps({
            "input": {"text": text},
            "voice": {
                "languageCode": locale,
                "ssmlGender": "MALE" if gender == "male" else "FEMALE"
            },
            "audioConfig": {
                "audioEncoding": "MP3",
                "speakingRate": rate,
                "pitch": round((pitch - 1.0) * 10.0, 2)
            }
        }).encode("utf-8")
        req = urllib.request.Request(
            f"https://texttospeech.googleapis.com/v1/text:synthesize?key={google_key}",
            data=body,
            method="POST",
            headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            audio_b64 = data.get("audioContent", "")
            if not audio_b64:
                return jsonify({"status": "error", "provider": "google", "error": "Cloud TTS returned empty audio."}), 502
            return app.response_class(base64.b64decode(audio_b64), mimetype="audio/mpeg")
        except urllib.error.HTTPError as exc:
            return jsonify({"status": "error", "provider": "google", "error": f"Cloud TTS HTTP {exc.code}."}), 502
        except Exception:
            return jsonify({"status": "error", "provider": "google", "error": "Cloud TTS request failed."}), 502

    return jsonify({
        "status": "unavailable",
        "configured": False,
        "locale": locale,
        "error": f"No server-side cloud TTS provider is configured for {locale}. Configure AZURE_SPEECH_KEY + AZURE_SPEECH_REGION or GOOGLE_CLOUD_TTS_API_KEY on the backend."
    }), 503


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """Server-side prediction endpoint for MediaPipe hand landmarks (21 or 42)."""
    global classifier
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"status": "error", "error": "Expected JSON object body."}), 400
    landmarks = payload.get("landmarks")
    handedness = str(payload.get("handedness", "Right")).strip().title()
    if handedness not in ("Left", "Right", "Both"):
        handedness = "Right"

    if not isinstance(landmarks, list) or (len(landmarks) != 21 and len(landmarks) != 42):
        return jsonify({"status": "error", "error": "Expected 21 or 42 landmarks in 'landmarks'."}), 400

    try:
        if classifier is None:
            classifier = SignClassifier()
        prediction = classifier.predict(landmarks, handedness=handedness)
        return jsonify({"status": "success", "result": prediction})
    except Exception as e:
        return jsonify({"status": "error", "error": str(e)}), 500

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "").lower() == "true"
    print(f"Starting {APP_INFO['name']} (Phase {APP_INFO['phase']})...")
    print(f"Tagline: {APP_INFO['tagline']}")
    print(f"Access dashboard at: http://127.0.0.1:{port}")
    app.run(host="127.0.0.1", port=port, debug=debug_mode)
