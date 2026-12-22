"""
SILENTVOICE - Multilingual Translation Module (Phase 7)
Establishes English as the canonical internal meaning and translates 
to English, Telugu, Tamil, and Hindi using verified, standard translations.
"""

# Supported Languages Metadata
SUPPORTED_LANGUAGES = {
    "en": {
        "code": "en-US",
        "name": "English",
        "native_name": "English",
        "voice_prefix": "en"
    },
    "te": {
        "code": "te-IN",
        "name": "Telugu",
        "native_name": "తెలుగు",
        "voice_prefix": "te"
    },
    "ta": {
        "code": "ta-IN",
        "name": "Tamil",
        "native_name": "தமிழ்",
        "voice_prefix": "ta"
    },
    "hi": {
        "code": "hi-IN",
        "name": "Hindi",
        "native_name": "हिन्दी",
        "voice_prefix": "hi"
    }
}

# Verified Canonical Dictionary for 50 Predefined Prototype Signs + Special States
# Organized into: Basic / Daily (20), Needs / Daily Life (15), Emergency (10), Communication (5)
CANONICAL_SIGNS = {
    # -------------------------------------------------------------
    # BASIC / DAILY — 20
    # -------------------------------------------------------------
    "HELLO": {
        "canonical": "Hello",
        "symbol": "👋",
        "category": "basic",
        "translations": {"en": "Hello", "te": "నమస్కారం", "ta": "வணக்கம்", "hi": "नमस्ते"},
        "natural_sentence": {"en": "Hello.", "te": "నమస్కారం.", "ta": "வணக்கம்.", "hi": "नमस्ते।"}
    },
    "GOODBYE": {
        "canonical": "Goodbye",
        "symbol": "👋",
        "category": "basic",
        "translations": {"en": "Goodbye", "te": "వీడ్కోలు", "ta": "விடைபெறுகிறேன்", "hi": "अलविदा"},
        "natural_sentence": {"en": "Goodbye, see you soon.", "te": "వీడ్కోలు, మళ్ళీ కలుద్దాం.", "ta": "விடைபெறுகிறேன், விரைவில் சந்திப்போம்.", "hi": "अलविदा, फिर मिलेंगे।"}
    },
    "YES": {
        "canonical": "Yes",
        "symbol": "✊",
        "category": "basic",
        "translations": {"en": "Yes", "te": "అవును", "ta": "ஆம்", "hi": "हाँ"},
        "natural_sentence": {"en": "Yes, that is correct.", "te": "అవును, అది సరైనది.", "ta": "ஆம், அது சரி.", "hi": "हाँ, यह सही है।"}
    },
    "NO": {
        "canonical": "No",
        "symbol": "🤏",
        "category": "basic",
        "translations": {"en": "No", "te": "కాదు", "ta": "இல்லை", "hi": "नहीं"},
        "natural_sentence": {"en": "No, thank you.", "te": "వద్దు, ధన్యవాదాలు.", "ta": "இல்லை, நன்றி.", "hi": "नहीं, धन्यवाद।"}
    },
    "PLEASE": {
        "canonical": "Please",
        "symbol": "🙏",
        "category": "basic",
        "translations": {"en": "Please", "te": "దయచేసి", "ta": "தயவுசெய்து", "hi": "कृपया"},
        "natural_sentence": {"en": "Please assist me.", "te": "దయచేసి నాకు సహాయం చేయండి.", "ta": "தயவுசெய்து எனக்கு உதவவும்.", "hi": "कृपया मेरी सहायता करें।"}
    },
    "THANK_YOU": {
        "canonical": "Thank You",
        "symbol": "🤝",
        "category": "basic",
        "translations": {"en": "Thank You", "te": "ధన్యవాదాలు", "ta": "நன்றி", "hi": "धन्यवाद"},
        "natural_sentence": {"en": "Thank you very much.", "te": "చాలా ధన్యవాదాలు.", "ta": "மிக்க நன்றி.", "hi": "आपका बहुत धन्यवाद।"}
    },
    "SORRY": {
        "canonical": "Sorry",
        "symbol": "🙇",
        "category": "basic",
        "translations": {"en": "Sorry", "te": "క్షమించండి", "ta": "மன்னிக்கவும்", "hi": "माफ़ कीजिए"},
        "natural_sentence": {"en": "I am sorry.", "te": "నన్ను క్షమించండి.", "ta": "என்னை மன்னிக்கவும்.", "hi": "मुझे माफ़ कीजिए।"}
    },
    "HELP": {
        "canonical": "Help",
        "symbol": "🆘",
        "category": "basic",
        "translations": {"en": "Help", "te": "సహాయం", "ta": "உதவி", "hi": "मदद"},
        "natural_sentence": {"en": "I need help.", "te": "నాకు సహాయం కావాలి.", "ta": "எனக்கு உதவி வேண்டும்.", "hi": "मुझे मदद चाहिए।"}
    },
    "GOOD": {
        "canonical": "Good",
        "symbol": "👍",
        "category": "basic",
        "translations": {"en": "Good", "te": "మంచిది", "ta": "நல்லது", "hi": "अच्छा"},
        "natural_sentence": {"en": "This is very good.", "te": "ఇది చాలా మంచిది.", "ta": "இது மிகவும் நல்லது.", "hi": "यह बहुत अच्छा है।"}
    },
    "BAD": {
        "canonical": "Bad",
        "symbol": "👎",
        "category": "basic",
        "translations": {"en": "Bad", "te": "చెడ్డది", "ta": "மோசமானது", "hi": "बुरा"},
        "natural_sentence": {"en": "This is not good.", "te": "ఇది మంచిది కాదు.", "ta": "இது நல்லதல்ல.", "hi": "यह अच्छा नहीं है।"}
    },
    "COME": {
        "canonical": "Come",
        "symbol": "👈",
        "category": "basic",
        "translations": {"en": "Come", "te": "రండి", "ta": "வாருங்கள்", "hi": "आइए"},
        "natural_sentence": {"en": "Please come here.", "te": "దయచేసి ఇక్కడికి రండి.", "ta": "தயவுசெய்து இங்கே வாருங்கள்.", "hi": "कृपया यहाँ आइए।"}
    },
    "GO": {
        "canonical": "Go",
        "symbol": "👉",
        "category": "basic",
        "translations": {"en": "Go", "te": "వెళ్ళండి", "ta": "செல்லுங்கள்", "hi": "जाइए"},
        "natural_sentence": {"en": "Please go ahead.", "te": "దయచేసి ముందుకు వెళ్ళండి.", "ta": "தயவுசெய்து செல்லுங்கள்.", "hi": "कृपया आगे जाइए।"}
    },
    "STOP": {
        "canonical": "Stop",
        "symbol": "🛑",
        "category": "basic",
        "translations": {"en": "Stop", "te": "ఆగండి", "ta": "நிறுத்துங்கள்", "hi": "रुकिए"},
        "natural_sentence": {"en": "Please stop here.", "te": "దయచేసి ఇక్కడ ఆగండి.", "ta": "தயவுசெய்து நிறுத்துங்கள்.", "hi": "कृपया यहाँ रुकिए।"}
    },
    "WAIT": {
        "canonical": "Wait",
        "symbol": "✋",
        "category": "basic",
        "translations": {"en": "Wait", "te": "వేచి ఉండండి", "ta": "காத்திருங்கள்", "hi": "इंतज़ार कीजिए"},
        "natural_sentence": {"en": "Please wait a moment.", "te": "దయచేసి ఒక్క క్షణం ఆగండి.", "ta": "தயவுசெய்து ஒரு நிமிடம் காத்திருங்கள்.", "hi": "कृपया एक पल इंतज़ार कीजिए।"}
    },
    "I_ME": {
        "canonical": "I / Me",
        "symbol": "🙋",
        "category": "basic",
        "translations": {"en": "I / Me", "te": "నేను", "ta": "நான்", "hi": "मैं"},
        "natural_sentence": {"en": "This is me.", "te": "ఇది నేను.", "ta": "இது நான்.", "hi": "यह मैं हूँ।"}
    },
    "YOU": {
        "canonical": "You",
        "symbol": "👉",
        "category": "basic",
        "translations": {"en": "You", "te": "మీరు", "ta": "நீங்கள்", "hi": "आप"},
        "natural_sentence": {"en": "I am speaking with you.", "te": "నేను మీతో మాట్లాడుతున్నాను.", "ta": "நான் உங்களிடம் பேசுகிறேன்.", "hi": "मैं आपसे बात कर रहा हूँ।"}
    },
    "WANT": {
        "canonical": "Want",
        "symbol": "🤲",
        "category": "basic",
        "translations": {"en": "Want", "te": "కావాలి", "ta": "வேண்டும்", "hi": "चाहिए"},
        "natural_sentence": {"en": "I want this.", "te": "నాకు ఇది కావాలి.", "ta": "எனக்கு இது வேண்டும்.", "hi": "मुझे यह चाहिए।"}
    },
    "DONT_WANT": {
        "canonical": "Don't Want",
        "symbol": "🙅",
        "category": "basic",
        "translations": {"en": "Don't Want", "te": "వద్దు", "ta": "வேண்டாம்", "hi": "नहीं चाहिए"},
        "natural_sentence": {"en": "I do not want this.", "te": "నాకు ఇది వద్దు.", "ta": "எனக்கு இது வேண்டாம்.", "hi": "मुझे यह नहीं चाहिए।"}
    },
    "UNDERSTAND": {
        "canonical": "Understand",
        "symbol": "💡",
        "category": "basic",
        "translations": {"en": "Understand", "te": "అర్థమైంది", "ta": "புரிகிறது", "hi": "समझ गया"},
        "natural_sentence": {"en": "I understand clearly.", "te": "నాకు స్పష్టంగా అర్థమైంది.", "ta": "எனக்கு தெளிவாகப் புரிகிறது.", "hi": "मैं समझ गया हूँ।"}
    },
    "DONT_UNDERSTAND": {
        "canonical": "Don't Understand",
        "symbol": "🤷",
        "category": "basic",
        "translations": {"en": "Don't Understand", "te": "అర్థం కాలేదు", "ta": "புரியவில்லை", "hi": "नहीं समझा"},
        "natural_sentence": {"en": "I do not understand.", "te": "నాకు అర్థం కాలేదు.", "ta": "எனக்கு புரியவில்லை.", "hi": "मैं नहीं समझा।"}
    },

    # -------------------------------------------------------------
    # NEEDS / DAILY LIFE — 15
    # -------------------------------------------------------------
    "WATER": {
        "canonical": "Water",
        "symbol": "💧",
        "category": "needs",
        "translations": {"en": "Water", "te": "నీరు", "ta": "தண்ணீர்", "hi": "पानी"},
        "natural_sentence": {"en": "I need water.", "te": "నాకు మంచి నీరు కావాలి.", "ta": "எனக்கு தண்ணீர் வேண்டும்.", "hi": "मुझे पीने का पानी चाहिए।"}
    },
    "FOOD": {
        "canonical": "Food",
        "symbol": "🍲",
        "category": "needs",
        "translations": {"en": "Food", "te": "ఆహారం", "ta": "உணவு", "hi": "खाना"},
        "natural_sentence": {"en": "I need food.", "te": "నాకు భోజనం కావాలి.", "ta": "எனக்கு உணவு வேண்டும்.", "hi": "मुझे भोजन चाहिए।"}
    },
    "HUNGRY": {
        "canonical": "Hungry",
        "symbol": "🍽️",
        "category": "needs",
        "translations": {"en": "Hungry", "te": "ఆకలి", "ta": "பசி", "hi": "भूख"},
        "natural_sentence": {"en": "I am feeling hungry.", "te": "నాకు ఆకలిగా ఉంది.", "ta": "எனக்கு பசிக்கிறது.", "hi": "मुझे भूख लगी है।"}
    },
    "THIRSTY": {
        "canonical": "Thirsty",
        "symbol": "🥤",
        "category": "needs",
        "translations": {"en": "Thirsty", "te": "దాహం", "ta": "தாகம்", "hi": "प्यास"},
        "natural_sentence": {"en": "I am feeling thirsty.", "te": "నాకు దాహంగా ఉంది.", "ta": "எனக்கு தாகமாக இருக்கிறது.", "hi": "मुझे प्यास लगी है।"}
    },
    "BATHROOM": {
        "canonical": "Bathroom",
        "symbol": "🚻",
        "category": "needs",
        "translations": {"en": "Bathroom", "te": "మరుగుదొడ్డి", "ta": "கழிவறை", "hi": "शौचालय"},
        "natural_sentence": {"en": "Where is the bathroom?", "te": "మరుగుదొడ్డి ఎక్కడ ఉంది?", "ta": "கழிவறை எங்கே உள்ளது?", "hi": "शौचालय कहाँ है?"}
    },
    "SLEEP": {
        "canonical": "Sleep",
        "symbol": "😴",
        "category": "needs",
        "translations": {"en": "Sleep", "te": "నిద్ర", "ta": "தூக்கம்", "hi": "नींद"},
        "natural_sentence": {"en": "I need to rest and sleep.", "te": "నాకు నిద్ర విశ్రాంతి కావాలి.", "ta": "எனக்கு தூங்க வேண்டும்.", "hi": "मुझे सोना है और आराम चाहिए।"}
    },
    "MEDICINE": {
        "canonical": "Medicine",
        "symbol": "💊",
        "category": "needs",
        "translations": {"en": "Medicine", "te": "మందు", "ta": "மருந்து", "hi": "दवा"},
        "natural_sentence": {"en": "I need my medicine.", "te": "నాకు మందులు కావాలి.", "ta": "எனக்கு மருந்து தேவைப்படுகிறது.", "hi": "मुझे मेरी दवा चाहिए।"}
    },
    "PAIN": {
        "canonical": "Pain",
        "symbol": "🤕",
        "category": "needs",
        "translations": {"en": "Pain", "te": "నొప్పి", "ta": "வலி", "hi": "दर्द"},
        "natural_sentence": {"en": "I am in pain.", "te": "నాకు ఇక్కడ నొప్పిగా ఉంది.", "ta": "எனக்கு வலிக்கிறது.", "hi": "मुझे यहाँ दर्द हो रहा है।"}
    },
    "HOME": {
        "canonical": "Home",
        "symbol": "🏠",
        "category": "needs",
        "translations": {"en": "Home", "te": "ఇల్లు", "ta": "வீடு", "hi": "घर"},
        "natural_sentence": {"en": "I want to go home.", "te": "నేను ఇంటికి వెళ్ళాలి.", "ta": "நான் வீட்டிற்கு செல்ல வேண்டும்.", "hi": "मुझे घर जाना है।"}
    },
    "SCHOOL": {
        "canonical": "School",
        "symbol": "🏫",
        "category": "needs",
        "translations": {"en": "School", "te": "పాఠశాల", "ta": "பள்ளி", "hi": "स्कूल"},
        "natural_sentence": {"en": "I am going to school.", "te": "నేను బడికి వెళ్తున్నాను.", "ta": "நான் பள்ளிக்குச் செல்கிறேன்.", "hi": "मैं स्कूल जा रहा हूँ।"}
    },
    "FAMILY": {
        "canonical": "Family",
        "symbol": "👨‍👩‍👧‍👦",
        "category": "needs",
        "translations": {"en": "Family", "te": "కుటుంబం", "ta": "குடும்பம்", "hi": "परिवार"},
        "natural_sentence": {"en": "This is my family.", "te": "ఇది నా కుటుంబం.", "ta": "இது என் குடும்பம்.", "hi": "यह मेरा परिवार है।"}
    },
    "FRIEND": {
        "canonical": "Friend",
        "symbol": "🧑‍🤝‍🧑",
        "category": "needs",
        "translations": {"en": "Friend", "te": "స్నేహితుడు", "ta": "நண்பன்", "hi": "दोस्त"},
        "natural_sentence": {"en": "This is my friend.", "te": "ఇతను నా స్నేహితుడు.", "ta": "இவர் என் நண்பர்.", "hi": "यह मेरा दोस्त है।"}
    },
    "PHONE": {
        "canonical": "Phone",
        "symbol": "📱",
        "category": "needs",
        "translations": {"en": "Phone", "te": "ఫోన్", "ta": "தொலைபேசி", "hi": "फ़ोन"},
        "natural_sentence": {"en": "May I use a phone?", "te": "నేను ఫోన్ ఉపయోగించవచ్చా?", "ta": "நான் தொலைபேசியைப் பயன்படுத்தலாமா?", "hi": "क्या मैं फ़ोन का उपयोग कर सकता हूँ?"}
    },
    "MONEY": {
        "canonical": "Money",
        "symbol": "💵",
        "category": "needs",
        "translations": {"en": "Money", "te": "డబ్బు", "ta": "பணம்", "hi": "पैसे"},
        "natural_sentence": {"en": "I need money.", "te": "నాకు డబ్బులు కావాలి.", "ta": "எனக்கு பணம் தேவை.", "hi": "मुझे पैसे चाहिए।"}
    },
    "LOST": {
        "canonical": "Lost",
        "symbol": "🧭",
        "category": "needs",
        "translations": {"en": "Lost", "te": "దారి తప్పాను", "ta": "வழி தவறிவிட்டேன்", "hi": "खो गया हूँ"},
        "natural_sentence": {"en": "I am lost, please help me.", "te": "నేను దారి తప్పాను, సహాయం చేయండి.", "ta": "நான் வழி தவறிவிட்டேன், உதவுங்கள்.", "hi": "मैं रास्ता भटक गया हूँ, कृपया मदद करें।"}
    },

    # -------------------------------------------------------------
    # EMERGENCY — 10
    # -------------------------------------------------------------
    "EMERGENCY": {
        "canonical": "Emergency",
        "symbol": "🚨",
        "category": "emergency",
        "translations": {"en": "Emergency", "te": "అత్యవసరం", "ta": "அவசரம்", "hi": "आपातकाल"},
        "natural_sentence": {"en": "This is an emergency!", "te": "ఇది చాలా అత్యవసర పరిస్థితి!", "ta": "இது அவசர நிலைமை!", "hi": "यह एक आपातकालीन स्थिति है!"}
    },
    "POLICE": {
        "canonical": "Police",
        "symbol": "👮",
        "category": "emergency",
        "translations": {"en": "Police", "te": "పోలీసులు", "ta": "காவல்துறை", "hi": "पुलिस"},
        "natural_sentence": {"en": "Please call the police!", "te": "దయచేసి పోలీసులను పిలవండి!", "ta": "தயவுசெய்து காவல்துறையை அழையுங்கள்!", "hi": "कृपया पुलिस को बुलाइए!"}
    },
    "AMBULANCE": {
        "canonical": "Ambulance",
        "symbol": "🚑",
        "category": "emergency",
        "translations": {"en": "Ambulance", "te": "అంబులెన్స్", "ta": "ஆம்புலன்ஸ்", "hi": "एम्बुलेंस"},
        "natural_sentence": {"en": "Please call an ambulance!", "te": "దయచేసి అంబులెన్స్ పిలవండి!", "ta": "தயவுசெய்து ஆம்புலன்ஸை அழையுங்கள்!", "hi": "कृपया एम्बुलेंस को कॉल कीजिए!"}
    },
    "HOSPITAL": {
        "canonical": "Hospital",
        "symbol": "🏥",
        "category": "emergency",
        "translations": {"en": "Hospital", "te": "ఆసుపత్రి", "ta": "மருத்துவமனை", "hi": "अस्पताल"},
        "natural_sentence": {"en": "Take me to the hospital, please.", "te": "దయచేసి నన్ను ఆసుపత్రికి తీసుకెళ్లండి.", "ta": "என்னை மருத்துவமனைக்கு அழைத்துச் செல்லுங்கள்.", "hi": "कृपया मुझे अस्पताल ले चलिए।"}
    },
    "FIRE": {
        "canonical": "Fire",
        "symbol": "🔥",
        "category": "emergency",
        "translations": {"en": "Fire", "te": "మంటలు", "ta": "தீ", "hi": "आग"},
        "natural_sentence": {"en": "There is a fire! Danger!", "te": "అక్కడ మంటలు ఉన్నాయి! ప్రమాదం!", "ta": "அங்கே தீ பிடித்துள்ளது! ஆபத்து!", "hi": "यहाँ आग लगी है! ख़तरा!"}
    },
    "DANGER": {
        "canonical": "Danger",
        "symbol": "⚠️",
        "category": "emergency",
        "translations": {"en": "Danger", "te": "ప్రమాదం", "ta": "ஆபத்து", "hi": "ख़तरा"},
        "natural_sentence": {"en": "There is danger here!", "te": "ఇక్కడ ప్రమాదం ఉంది!", "ta": "இங்கே ஆபத்து உள்ளது!", "hi": "यहाँ बड़ा ख़तरा है!"}
    },
    "ACCIDENT": {
        "canonical": "Accident",
        "symbol": "💥",
        "category": "emergency",
        "translations": {"en": "Accident", "te": "ప్రమాదం", "ta": "விபத்து", "hi": "दुर्घटना"},
        "natural_sentence": {"en": "An accident happened!", "te": "రోడ్డు ప్రమాదం జరిగింది!", "ta": "விபத்து நடந்துவிட்டது!", "hi": "यहाँ दुर्घटना हो गई है!"}
    },
    "SAVE_ME": {
        "canonical": "Save Me",
        "symbol": "🆘",
        "category": "emergency",
        "translations": {"en": "Save Me", "te": "కాపాడండి", "ta": "காப்பாற்றுங்கள்", "hi": "मुझे बचाइए"},
        "natural_sentence": {"en": "Please save me!", "te": "దయచేసి నన్ను కాపాడండి!", "ta": "தயவுசெய்து என்னைக் காப்பாற்றுங்கள்!", "hi": "कृपया मुझे बचाइए!"}
    },
    "I_NEED_HELP": {
        "canonical": "I Need Help",
        "symbol": "🚨",
        "category": "emergency",
        "translations": {"en": "I Need Help", "te": "సహాయం కావాలి", "ta": "உதவி வேண்டும்", "hi": "मदद चाहिए"},
        "natural_sentence": {"en": "I need urgent help!", "te": "నాకు తక్షణ సహాయం కావాలి!", "ta": "எனக்கு உடனடியாக உதவி வேண்டும்!", "hi": "मुझे तुरंत मदद चाहिए!"}
    },
    "DONT_TOUCH": {
        "canonical": "Don't Touch",
        "symbol": "✋",
        "category": "emergency",
        "translations": {"en": "Don't Touch", "te": "ముట్టుకోవద్దు", "ta": "தொடாதீர்கள்", "hi": "मत छुओ"},
        "natural_sentence": {"en": "Please do not touch.", "te": "దయచేసి ముట్టుకోవద్దు.", "ta": "தயவுசெய்து தொடாதீர்கள்.", "hi": "कृपया इसे मत छुइए।"}
    },

    # -------------------------------------------------------------
    # COMMUNICATION — 5
    # -------------------------------------------------------------
    "REPEAT": {
        "canonical": "Repeat",
        "symbol": "🔄",
        "category": "communication",
        "translations": {"en": "Repeat", "te": "మళ్ళీ చెప్పండి", "ta": "மீண்டும் கூறுங்கள்", "hi": "दोहराइए"},
        "natural_sentence": {"en": "Please repeat that again.", "te": "దయచేసి మళ్ళీ చెప్పండి.", "ta": "தயவுசெய்து மீண்டும் சொல்லுங்கள்.", "hi": "कृपया दोबारा बोलिए।"}
    },
    "SLOWLY": {
        "canonical": "Slowly",
        "symbol": "⏳",
        "category": "communication",
        "translations": {"en": "Slowly", "te": "నెమ్మదిగా", "ta": "மெதுவாக", "hi": "धीरे"},
        "natural_sentence": {"en": "Please communicate slowly.", "te": "దయచేసి నెమ్మదిగా మాట్లాడండి.", "ta": "தயவுசெய்து மெதுவாகப் பேசுங்கள்.", "hi": "कृपया धीरे-धीरे बात कीजिए।"}
    },
    "WRITE": {
        "canonical": "Write",
        "symbol": "✍️",
        "category": "communication",
        "translations": {"en": "Write", "te": "రాయండి", "ta": "எழுதுங்கள்", "hi": "लिखिए"},
        "natural_sentence": {"en": "Please write it down.", "te": "దయచేసి రాసి చూపించండి.", "ta": "தயவுசெய்து எழுதி காட்டுங்கள்.", "hi": "कृपया इसे लिखकर दिखाइए।"}
    },
    "SPEAK": {
        "canonical": "Speak",
        "symbol": "🗣️",
        "category": "communication",
        "translations": {"en": "Speak", "te": "మాట్లాడండి", "ta": "பேசுங்கள்", "hi": "बोलिए"},
        "natural_sentence": {"en": "Please speak aloud.", "te": "దయచేసి మాట్లాడండి.", "ta": "தயவுசெய்து பேசுங்கள்.", "hi": "कृपया बोलकर बताइए।"}
    },
    "WHERE": {
        "canonical": "Where?",
        "symbol": "❓",
        "category": "communication",
        "translations": {"en": "Where?", "te": "ఎక్కడ?", "ta": "எங்கே?", "hi": "कहाँ?"},
        "natural_sentence": {"en": "Where is it located?", "te": "అది ఎక్కడ ఉంది?", "ta": "அது எங்கே இருக்கிறது?", "hi": "वह कहाँ स्थित है?"}
    },

    # -------------------------------------------------------------
    # SPECIAL UNCERTAINTY STATE
    # -------------------------------------------------------------
    "Uncertain": {
        "canonical": "Uncertain",
        "symbol": "❓",
        "category": "special",
        "translations": {"en": "Uncertain", "te": "స్పష్టంగా లేదు", "ta": "தெளிவில்லை", "hi": "अस्पष्ट"},
        "natural_sentence": {
            "en": "Uncertain gesture — please try again.",
            "te": "సైన్ స్పష్టంగా లేదు — దయచేసి మళ్ళీ ప్రయత్నించండి.",
            "ta": "அடையாளம் தெளிவாக இல்லை — தயவுசெய்து மீண்டும் முயற்சிக்கவும்.",
            "hi": "संकेत स्पष्ट नहीं है — कृपया दोबारा प्रयास करें।"
        }
    }
}

def get_supported_languages():
    """Returns a list of supported language metadata dicts."""
    return [
        {"id": lang_id, **info}
        for lang_id, info in SUPPORTED_LANGUAGES.items()
    ]

def get_canonical_meaning(sign_key):
    """
    Retrieves the internal canonical English meaning for a given sign key.
    """
    key = str(sign_key).upper().strip()
    if key in CANONICAL_SIGNS:
        return CANONICAL_SIGNS[key]["canonical"]
    if sign_key in CANONICAL_SIGNS:
        return CANONICAL_SIGNS[sign_key]["canonical"]
    return sign_key

def get_natural_sentence(sign_key, target_lang="en"):
    """
    Converts a recognized gesture class into a natural sentence in the selected language.
    Example: WATER -> "I need water." (en) or "నాకు మంచి నీరు కావాలి." (te)
    """
    lang = target_lang.lower().strip()
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"

    key = str(sign_key).upper().strip()
    if key in CANONICAL_SIGNS:
        sentences = CANONICAL_SIGNS[key].get("natural_sentence", {})
        return sentences.get(lang, sentences.get("en", CANONICAL_SIGNS[key]["canonical"]))

    if sign_key in CANONICAL_SIGNS:
        sentences = CANONICAL_SIGNS[sign_key].get("natural_sentence", {})
        return sentences.get(lang, sentences.get("en", CANONICAL_SIGNS[sign_key]["canonical"]))

    return str(sign_key)

def translate_sign(sign_key, target_lang="en"):
    """
    Translates a single canonical sign key to the target language.
    Defaults to English if the target language or sign is unrecognized.
    """
    lang = target_lang.lower().strip()
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"

    key = str(sign_key).upper().strip()
    if key in CANONICAL_SIGNS:
        return CANONICAL_SIGNS[key]["translations"].get(lang, CANONICAL_SIGNS[key]["translations"]["en"])
    
    if sign_key in CANONICAL_SIGNS:
        return CANONICAL_SIGNS[sign_key]["translations"].get(lang, CANONICAL_SIGNS[sign_key]["translations"]["en"])

    return str(sign_key)

def translate_sentence(tokens, target_lang="en"):
    """
    Translates a sequence of canonical sign tokens (e.g. ['HELLO', 'HELP']) 
    into a continuous translated sentence in the target language.
    """
    lang = target_lang.lower().strip()
    if lang not in SUPPORTED_LANGUAGES:
        lang = "en"

    if not tokens:
        return {
            "canonical_sentence": "",
            "translated_text": "",
            "target_lang": lang,
            "token_count": 0
        }

    canonical_words = []
    translated_words = []

    for token in tokens:
        if not token:
            continue
        c_meaning = get_canonical_meaning(token)
        t_meaning = translate_sign(token, lang)
        canonical_words.append(c_meaning)
        translated_words.append(t_meaning)

    return {
        "canonical_sentence": " ".join(canonical_words),
        "translated_text": " ".join(translated_words),
        "target_lang": lang,
        "token_count": len(canonical_words)
    }

def get_all_signs():
    """Returns list of all 50 sign keys (excluding Uncertain)."""
    return [k for k in CANONICAL_SIGNS.keys() if k != "Uncertain"]

def get_signs_by_category(category: str = None):
    """Groups the 50 signs into categories, or returns list for specified category."""
    categories = {"basic": [], "needs": [], "emergency": [], "communication": []}
    for k, v in CANONICAL_SIGNS.items():
        if k != "Uncertain" and v.get("category") in categories:
            categories[v["category"]].append(k)
    if category is not None:
        return categories.get(category, [])
    return categories

