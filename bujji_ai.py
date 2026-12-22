"""
SILENTVOICE - Bujji Communication Companion (Phase 9)
Intelligent conversational assistant for sign language assistance:
- Converts recognized signs into natural, polite conversational communication.
- Supports 4 languages (English, Telugu, Tamil, Hindi).
- Strictly rejects low-confidence gestures without guessing or fabrications.
- Server-side modular design keeping API keys secure.
"""

import os
import json

# Verified Multilingual Natural Communication Matrix for Bujji
BUJJI_NATURAL_COMMUNICATION = {
    "HELP": {
        "en": {
            "message": "It looks like you need help. Would you like me to say 'I need help'?",
            "natural_phrase": "I need help, please.",
            "intent": "assistance"
        },
        "te": {
            "message": "మీకు సహాయం కావాలని అర్థమైంది. 'నాకు సహాయం కావాలి' అని చెప్పమంటారా?",
            "natural_phrase": "దయచేసి నాకు సహాయం కావాలి.",
            "intent": "assistance"
        },
        "ta": {
            "message": "உங்களுக்கு உதவி தேவைப்படுகிறது. 'எனக்கு உதவி வேண்டும்' என்று சொல்லவா?",
            "natural_phrase": "தயவுசெய்து எனக்கு உதவி வேண்டும்.",
            "intent": "assistance"
        },
        "hi": {
            "message": "लगता है आपको मदद चाहिए। क्या मैं 'मुझे मदद चाहिए' कहूँ?",
            "natural_phrase": "कृपया मुझे मदद चाहिए।",
            "intent": "assistance"
        }
    },
    "WATER": {
        "en": {
            "message": "You are requesting water. Shall I ask: 'Could I please have some water?'",
            "natural_phrase": "Could I please have a glass of water?",
            "intent": "request"
        },
        "te": {
            "message": "మీరు నీరు అడుగుతున్నారు. 'దయచేసి మంచి నీళ్లు ఇవ్వగలరా?' అని అడగమంటారా?",
            "natural_phrase": "దయచేసి మంచి నీళ్లు ఇవ్వగలరా?",
            "intent": "request"
        },
        "ta": {
            "message": "நீங்கள் தண்ணீர் கேட்கிறீர்கள். 'தயவுசெய்து தண்ணீர் தர முடியுமா?' என்று கேட்கவா?",
            "natural_phrase": "தயவுசெய்து எனக்கு கொஞ்சம் தண்ணீர் தர முடியுமா?",
            "intent": "request"
        },
        "hi": {
            "message": "आप पानी मांग रहे हैं। क्या मैं कहूँ 'कृपया मुझे पानी दीजिए'?",
            "natural_phrase": "कृपया मुझे एक गिलास पानी दीजिए।",
            "intent": "request"
        }
    },
    "HELLO": {
        "en": {
            "message": "A friendly greeting! Shall I say: 'Hello! Nice to meet you.'?",
            "natural_phrase": "Hello! Nice to meet you.",
            "intent": "greeting"
        },
        "te": {
            "message": "నమస్కారం! 'హలో, బాగున్నారా?' అని సంభాషణ ప్రారంభించమంటారా?",
            "natural_phrase": "నమస్కారం! మీరు ఎలా ఉన్నారు?",
            "intent": "greeting"
        },
        "ta": {
            "message": "வணக்கம்! 'வணக்கம், எப்படி இருக்கிறீர்கள்?' என்று சொல்லவா?",
            "natural_phrase": "வணக்கம்! எப்படி இருக்கிறீர்கள்?",
            "intent": "greeting"
        },
        "hi": {
            "message": "नमस्ते! क्या मैं कहूँ 'नमस्ते, आप कैसे हैं?'",
            "natural_phrase": "नमस्ते! आप कैसे हैं?",
            "intent": "greeting"
        }
    },
    "YES": {
        "en": {
            "message": "Understood as 'Yes'. Would you like me to confirm: 'Yes, that is correct'?",
            "natural_phrase": "Yes, that is correct.",
            "intent": "affirmation"
        },
        "te": {
            "message": "అవును అని అర్థమైంది. 'అవును, అది సరైనదే' అని నిర్ధారించమంటారా?",
            "natural_phrase": "అవును, అది ఖచ్చితంగా సరైనదే.",
            "intent": "affirmation"
        },
        "ta": {
            "message": "ஆம் என்று புரிந்தது. 'ஆம், அது சரி' என்று உறுதிப்படுத்தவா?",
            "natural_phrase": "ஆம், அது முற்றிலும் சரி.",
            "intent": "affirmation"
        },
        "hi": {
            "message": "हाँ समझ आया। क्या मैं पुष्टि करूँ 'हाँ, यह बिल्कुल सही है'?",
            "natural_phrase": "हाँ, यह बिल्कुल सही है।",
            "intent": "affirmation"
        }
    },
    "NO": {
        "en": {
            "message": "Understood as 'No'. Would you like me to say: 'No, thank you'?",
            "natural_phrase": "No, thank you.",
            "intent": "negation"
        },
        "te": {
            "message": "కాదు అని అర్థమైంది. 'వద్దు, ధన్యవాదాలు' అని చెప్పమంటారా?",
            "natural_phrase": "వద్దు, ధన్యవాదాలు.",
            "intent": "negation"
        },
        "ta": {
            "message": "இல்லை என்று புரிந்தது. 'வேண்டாம், நன்றி' என்று சொல்லவா?",
            "natural_phrase": "வேண்டாம், மிக்க நன்றி.",
            "intent": "negation"
        },
        "hi": {
            "message": "नहीं समझ आया। क्या मैं कहूँ 'नहीं, धन्यवाद'?",
            "natural_phrase": "नहीं, धन्यवाद।",
            "intent": "negation"
        }
    }
}

from translation import CANONICAL_SIGNS, get_natural_sentence, get_canonical_meaning

# Respectful Uncertainty Dialogue
# Never guesses, fabricates, or pretends to understand
BUJJI_UNCERTAIN_RESPONSES = {
    "en": {
        "message": "I am not sure I recognized that sign. Please repeat the sign and try again.",
        "action": "repeat_sign"
    },
    "te": {
        "message": "ఆ సైన్ నాకు స్పష్టంగా అర్థం కాలేదు. దయచేసి మళ్ళీ ప్రయత్నించండి.",
        "action": "repeat_sign"
    },
    "ta": {
        "message": "அந்த அடையாளம் எனக்கு தெளிவாகப் புரியவில்லை. தயவுசெய்து மீண்டும் முயற்சிக்கவும்.",
        "action": "repeat_sign"
    },
    "hi": {
        "message": "मुझे वह संकेत ठीक से समझ नहीं आया। कृपया दोबारा प्रयास करें।",
        "action": "repeat_sign"
    }
}

def get_bujji_assistance(sign_key=None, language="en", confidence=1.0, is_uncertain=False, user_prompt=None):
    """
    Main assistance function for Bujji Communication Companion.
    
    Strict Safety Rules:
    1. If is_uncertain is True OR confidence < 0.70:
       - Strictly asks user to repeat the sign: "I am not sure I recognized that sign. Please try again."
       - NEVER fabricates or reveals a guess.
    2. If valid recognized sign (from the 50 predefined prototype signs):
       - Returns concise, friendly guidance.
       - Converts raw sign into a natural polite conversational sentence in the target language.
    3. If user asks a general prompt:
       - Answers concisely and contextually.
    """
    lang = (language or "en").lower().strip()
    if lang not in ["en", "te", "ta", "hi"]:
        lang = "en"

    # Rule 1: Handle Low Confidence or Uncertain Sign
    if is_uncertain or (confidence is not None and confidence < 0.70) or sign_key == "Uncertain":
        uncertain_entry = BUJJI_UNCERTAIN_RESPONSES.get(lang, BUJJI_UNCERTAIN_RESPONSES["en"])
        return {
            "assistant": "Bujji",
            "status": "uncertain",
            "is_uncertain": True,
            "message": uncertain_entry["message"],
            "natural_phrase": None,
            "suggested_phrase": None,
            "action": "repeat_sign",
            "language": lang
        }

    # Rule 2: Free-form user prompt to Bujji
    if user_prompt and not sign_key:
        prompt_lower = user_prompt.lower().strip()
        if "doctor" in prompt_lower or "medical" in prompt_lower:
            doctor_msgs = {
                "en": "I'm ready to assist with medical communication. Show signs like 'HELP' or 'WATER', and I'll adapt them for your doctor.",
                "te": "వైద్య సంభాషణకు నేను సిద్ధంగా ఉన్నాను. 'సహాయం' లేదా 'నీరు' వంటి సైన్లు చూపించండి, డాక్టర్ కోసం స్పష్టంగా మారుస్తాను.",
                "ta": "மருத்துவ உதவிக்கு நான் தயார். 'உதவி' அல்லது 'தண்ணீர்' காட்டுங்கள், மருத்துவருக்கு ஏற்றபடி மாற்றி தருகிறேன்.",
                "hi": "चिकित्सा बातचीत के लिए मैं तैयार हूँ। 'मदद' या 'पानी' जैसे संकेत दिखाएं, मैं डॉक्टर के लिए सहज वाक्य बनाऊँगा।"
            }
        # Check if user prompt mentions a known sign or intent
        for candidate_sign in ["HELP", "WATER", "HELLO", "YES", "NO", "FOOD", "HUNGRY", "THIRSTY", "THANK_YOU", "PLEASE", "HOSPITAL", "EMERGENCY"]:
            clean_token = candidate_sign.lower().replace("_", " ")
            if clean_token in prompt_lower or candidate_sign.lower() in prompt_lower:
                sign_match = BUJJI_NATURAL_COMMUNICATION.get(candidate_sign)
                if sign_match:
                    lang_match = sign_match.get(lang, sign_match["en"])
                    return {
                        "assistant": "Bujji",
                        "status": "success",
                        "is_uncertain": False,
                        "sign": candidate_sign,
                        "message": lang_match["message"],
                        "natural_phrase": lang_match["natural_phrase"],
                        "suggested_phrase": lang_match["natural_phrase"],
                        "action": "suggest_speech",
                        "language": lang
                    }
                elif candidate_sign in CANONICAL_SIGNS:
                    phrase = get_natural_sentence(candidate_sign, lang)
                    canonical = get_canonical_meaning(candidate_sign)
                    return {
                        "assistant": "Bujji",
                        "status": "success",
                        "is_uncertain": False,
                        "sign": candidate_sign,
                        "message": f"Understood query about '{canonical}'. Here is a natural phrase:",
                        "natural_phrase": phrase,
                        "suggested_phrase": phrase,
                        "action": "suggest_speech",
                        "language": lang
                    }

        ready_msgs = {
            "en": f"I received: '{user_prompt}'. Show any sign to camera and I will convert it into a natural polite phrase!",
            "te": f"మీ సందేశం అందింది: '{user_prompt}'. కెమెరాకు ఏదైనా సైన్ చూపించండి, నేను చక్కటి వాక్యంగా మారుస్తాను!",
            "ta": f"தகவல் கிடைத்தது: '{user_prompt}'. கேமராவில் அடையாளம் காட்டுங்கள், நான் இயல்பான வாக்கியமாக மாற்றி தருகிறேன்!",
            "hi": f"संदेश मिला: '{user_prompt}'। कैमरे पर कोई संकेत दिखाएं, मैं उसे स्वाभाविक वाक्य में बदल दूँगा!"
        }
        return {
            "assistant": "Bujji",
            "status": "ready",
            "is_uncertain": False,
            "message": ready_msgs.get(lang, ready_msgs["en"]),
            "natural_phrase": None,
            "suggested_phrase": None,
            "action": "assist",
            "language": lang
        }

    # Rule 3: High-Confidence Recognized Sign
    clean_sign = str(sign_key).upper().strip() if sign_key else "HELLO"

    # Check curated communication matrix first
    sign_data = BUJJI_NATURAL_COMMUNICATION.get(clean_sign)
    if sign_data:
        lang_data = sign_data.get(lang, sign_data["en"])
        return {
            "assistant": "Bujji",
            "status": "success",
            "is_uncertain": False,
            "sign": clean_sign,
            "message": lang_data["message"],
            "natural_phrase": lang_data["natural_phrase"],
            "suggested_phrase": lang_data["natural_phrase"],
            "intent": lang_data.get("intent", "communication"),
            "action": "suggest_speech",
            "language": lang
        }

    # Dynamic assistance for all other signs in CANONICAL_SIGNS
    if clean_sign in CANONICAL_SIGNS and clean_sign != "Uncertain":
        natural_phrase = get_natural_sentence(clean_sign, lang)
        canonical = get_canonical_meaning(clean_sign)

        dynamic_messages = {
            "en": f"Understood '{canonical}'. Would you like me to say: '{natural_phrase}'?",
            "te": f"'{canonical}' అని అర్థమైంది. '{natural_phrase}' అని చెప్పమంటారా?",
            "ta": f"'{canonical}' என்று புரிந்தது. '{natural_phrase}' என்று கூறவா?",
            "hi": f"'{canonical}' समझ आया। क्या मैं कहूँ: '{natural_phrase}'?"
        }

        return {
            "assistant": "Bujji",
            "status": "success",
            "is_uncertain": False,
            "sign": clean_sign,
            "message": dynamic_messages.get(lang, dynamic_messages["en"]),
            "natural_phrase": natural_phrase,
            "suggested_phrase": natural_phrase,
            "intent": "communication",
            "action": "suggest_speech",
            "language": lang
        }

    # Unrecognized sign key fallback
    return {
        "assistant": "Bujji",
        "status": "uncertain",
        "is_uncertain": True,
        "message": BUJJI_UNCERTAIN_RESPONSES[lang]["message"],
        "natural_phrase": None,
        "suggested_phrase": None,
        "action": "repeat_sign",
        "language": lang
    }
