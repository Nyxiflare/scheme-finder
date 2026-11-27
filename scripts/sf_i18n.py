"""Report headings and status explanations in six languages.

Scheme names, department names and official terms stay exactly as published (usually English or the
state language) and are never translated by this table. Status codes always stay in English so they can
be matched across languages; the explanation next to them is translated.

These strings were drafted with AI help. Corrections from native speakers are welcome (see CONTRIBUTING.md).
"""

LANGS = ("en", "hi", "ta", "ml", "te", "kn")

STRINGS = {
    "en": {
        "excl_no": "does not apply", "excl_yes": "applies",
        "title": "Scheme Finder results", "situation": "Your situation", "schemes": "Potentially relevant schemes",
        "next": "Recommended next steps", "alternatives": "Alternative programmes", "ineligible": "Probably not a match",
        "government": "Government", "department": "Department", "benefit": "Benefit", "assessment": "Eligibility assessment",
        "status": "Eligibility status", "why": "Why this scheme is relevant", "documents": "Required documents",
        "steps": "Application steps", "deadline": "Deadline", "apply_link": "Official application link",
        "source": "Official source", "verified": "Last verification date", "limitations": "Limitations",
        "confidence": "Information confidence", "questions": "Questions that would settle the most schemes",
        "doc_leverage": "Documents that unlock the most schemes", "unverified_link": "Not verified. Do not submit details here.",
        "not_found": "Could not be verified", "handoff": "Summary to share", "disclaimer":
        "This is guidance, not an official decision. Only the department can confirm eligibility.",
        "MATCH": "matches", "NO_MATCH": "does not match", "UNKNOWN": "unknown",
        "LIKELY_ELIGIBLE": "your answers appear to meet the published rules",
        "CONDITIONALLY_ELIGIBLE": "may qualify once the listed conditions are met",
        "NEEDS_MORE_INFORMATION": "more information is needed to tell",
        "LIKELY_INELIGIBLE": "at least one published rule appears not to be met",
        "ELIGIBILITY_UNVERIFIED": "the official rules could not be verified",
        "OFFICIALLY_CONFIRMED": "confirmed by an official process",
    },
    "hi": {
        "excl_no": "लागू नहीं", "excl_yes": "लागू है",
        "title": "योजना खोज परिणाम", "situation": "आपकी स्थिति", "schemes": "संभावित रूप से उपयुक्त योजनाएँ",
        "next": "आगे के सुझाए गए कदम", "alternatives": "वैकल्पिक कार्यक्रम", "ineligible": "शायद उपयुक्त नहीं",
        "government": "सरकार", "department": "विभाग", "benefit": "लाभ", "assessment": "पात्रता का आकलन",
        "status": "पात्रता की स्थिति", "why": "यह योजना क्यों उपयुक्त है", "documents": "आवश्यक दस्तावेज़",
        "steps": "आवेदन के चरण", "deadline": "अंतिम तिथि", "apply_link": "आधिकारिक आवेदन लिंक",
        "source": "आधिकारिक स्रोत", "verified": "अंतिम सत्यापन तिथि", "limitations": "सीमाएँ",
        "confidence": "जानकारी पर भरोसा", "questions": "ये सवाल सबसे ज़्यादा योजनाओं का फ़ैसला करेंगे",
        "doc_leverage": "ये दस्तावेज़ सबसे ज़्यादा योजनाओं में काम आएँगे", "unverified_link": "सत्यापित नहीं। यहाँ अपनी जानकारी न भरें।",
        "not_found": "सत्यापित नहीं हो सका", "handoff": "साझा करने के लिए सारांश", "disclaimer":
        "यह केवल मार्गदर्शन है, आधिकारिक निर्णय नहीं। पात्रता की पुष्टि केवल विभाग ही कर सकता है।",
        "MATCH": "मेल खाता है", "NO_MATCH": "मेल नहीं खाता", "UNKNOWN": "पता नहीं",
        "LIKELY_ELIGIBLE": "आपके उत्तर प्रकाशित नियमों को पूरा करते दिखते हैं",
        "CONDITIONALLY_ELIGIBLE": "बताई गई शर्तें पूरी होने पर पात्र हो सकते हैं",
        "NEEDS_MORE_INFORMATION": "कहने के लिए और जानकारी चाहिए",
        "LIKELY_INELIGIBLE": "कम से कम एक प्रकाशित नियम पूरा नहीं होता दिखता",
        "ELIGIBILITY_UNVERIFIED": "आधिकारिक नियम सत्यापित नहीं हो सके",
        "OFFICIALLY_CONFIRMED": "आधिकारिक प्रक्रिया से पुष्टि हुई",
    },
    "ta": {
        "excl_no": "பொருந்தாது", "excl_yes": "பொருந்தும்",
        "title": "திட்டத் தேடல் முடிவுகள்", "situation": "உங்கள் நிலை", "schemes": "பொருந்தக்கூடிய திட்டங்கள்",
        "next": "பரிந்துரைக்கப்படும் அடுத்த படிகள்", "alternatives": "மாற்றுத் திட்டங்கள்", "ineligible": "பொருந்தாமல் இருக்கலாம்",
        "government": "அரசு", "department": "துறை", "benefit": "பயன்", "assessment": "தகுதி மதிப்பீடு",
        "status": "தகுதி நிலை", "why": "இந்தத் திட்டம் ஏன் பொருந்துகிறது", "documents": "தேவையான ஆவணங்கள்",
        "steps": "விண்ணப்பப் படிகள்", "deadline": "கடைசி தேதி", "apply_link": "அதிகாரப்பூர்வ விண்ணப்ப இணைப்பு",
        "source": "அதிகாரப்பூர்வ ஆதாரம்", "verified": "கடைசியாகச் சரிபார்த்த தேதி", "limitations": "வரம்புகள்",
        "confidence": "தகவலின் நம்பகத்தன்மை", "questions": "அதிகத் திட்டங்களைத் தீர்மானிக்க உதவும் கேள்விகள்",
        "doc_leverage": "அதிகத் திட்டங்களுக்குப் பயன்படும் ஆவணங்கள்", "unverified_link": "சரிபார்க்கப்படவில்லை. இங்கே விவரங்களைச் சமர்ப்பிக்க வேண்டாம்.",
        "not_found": "சரிபார்க்க முடியவில்லை", "handoff": "பகிர்வதற்கான சுருக்கம்", "disclaimer":
        "இது வழிகாட்டுதல் மட்டுமே, அதிகாரப்பூர்வ முடிவு அல்ல. தகுதியைத் துறை மட்டுமே உறுதிப்படுத்த முடியும்.",
        "MATCH": "பொருந்துகிறது", "NO_MATCH": "பொருந்தவில்லை", "UNKNOWN": "தெரியவில்லை",
        "LIKELY_ELIGIBLE": "உங்கள் பதில்கள் வெளியிடப்பட்ட விதிகளைப் பூர்த்தி செய்வதாகத் தெரிகிறது",
        "CONDITIONALLY_ELIGIBLE": "குறிப்பிட்ட நிபந்தனைகள் நிறைவேறினால் தகுதி பெறலாம்",
        "NEEDS_MORE_INFORMATION": "முடிவு செய்ய மேலும் தகவல் தேவை",
        "LIKELY_INELIGIBLE": "குறைந்தது ஒரு வெளியிடப்பட்ட விதி பூர்த்தியாகவில்லை எனத் தெரிகிறது",
        "ELIGIBILITY_UNVERIFIED": "அதிகாரப்பூர்வ விதிகளைச் சரிபார்க்க முடியவில்லை",
        "OFFICIALLY_CONFIRMED": "அதிகாரப்பூர்வ நடைமுறையால் உறுதிப்படுத்தப்பட்டது",
    },
    "ml": {
        "excl_no": "ബാധകമല്ല", "excl_yes": "ബാധകമാണ്",
        "title": "പദ്ധതി തിരയൽ ഫലങ്ങൾ", "situation": "നിങ്ങളുടെ സാഹചര്യം", "schemes": "യോജിച്ചേക്കാവുന്ന പദ്ധതികൾ",
        "next": "ശുപാർശ ചെയ്യുന്ന അടുത്ത നടപടികൾ", "alternatives": "മറ്റു പദ്ധതികൾ", "ineligible": "യോജിക്കാൻ സാധ്യതയില്ല",
        "government": "സർക്കാർ", "department": "വകുപ്പ്", "benefit": "ആനുകൂല്യം", "assessment": "യോഗ്യതാ വിലയിരുത്തൽ",
        "status": "യോഗ്യതാ നില", "why": "ഈ പദ്ധതി എന്തുകൊണ്ട് യോജിക്കുന്നു", "documents": "ആവശ്യമായ രേഖകൾ",
        "steps": "അപേക്ഷിക്കേണ്ട ഘട്ടങ്ങൾ", "deadline": "അവസാന തീയതി", "apply_link": "ഔദ്യോഗിക അപേക്ഷാ ലിങ്ക്",
        "source": "ഔദ്യോഗിക ഉറവിടം", "verified": "അവസാനം പരിശോധിച്ച തീയതി", "limitations": "പരിമിതികൾ",
        "confidence": "വിവരത്തിന്റെ വിശ്വാസ്യത", "questions": "കൂടുതൽ പദ്ധതികൾ തീരുമാനിക്കാൻ സഹായിക്കുന്ന ചോദ്യങ്ങൾ",
        "doc_leverage": "കൂടുതൽ പദ്ധതികൾക്ക് ഉപകരിക്കുന്ന രേഖകൾ", "unverified_link": "പരിശോധിച്ചിട്ടില്ല. ഇവിടെ വിവരങ്ങൾ നൽകരുത്.",
        "not_found": "പരിശോധിക്കാൻ കഴിഞ്ഞില്ല", "handoff": "പങ്കിടാനുള്ള സംഗ്രഹം", "disclaimer":
        "ഇത് മാർഗനിർദേശം മാത്രമാണ്, ഔദ്യോഗിക തീരുമാനമല്ല. യോഗ്യത വകുപ്പിന് മാത്രമേ സ്ഥിരീകരിക്കാനാകൂ.",
        "MATCH": "യോജിക്കുന്നു", "NO_MATCH": "യോജിക്കുന്നില്ല", "UNKNOWN": "അറിയില്ല",
        "LIKELY_ELIGIBLE": "നിങ്ങളുടെ ഉത്തരങ്ങൾ പ്രസിദ്ധീകരിച്ച നിയമങ്ങൾ പാലിക്കുന്നതായി തോന്നുന്നു",
        "CONDITIONALLY_ELIGIBLE": "പറഞ്ഞ വ്യവസ്ഥകൾ പാലിച്ചാൽ യോഗ്യത നേടിയേക്കാം",
        "NEEDS_MORE_INFORMATION": "പറയാൻ കൂടുതൽ വിവരം ആവശ്യമാണ്",
        "LIKELY_INELIGIBLE": "കുറഞ്ഞത് ഒരു പ്രസിദ്ധീകരിച്ച നിയമം പാലിക്കുന്നില്ലെന്ന് തോന്നുന്നു",
        "ELIGIBILITY_UNVERIFIED": "ഔദ്യോഗിക നിയമങ്ങൾ പരിശോധിക്കാൻ കഴിഞ്ഞില്ല",
        "OFFICIALLY_CONFIRMED": "ഔദ്യോഗിക നടപടിയിലൂടെ സ്ഥിരീകരിച്ചു",
    },
    "te": {
        "excl_no": "వర్తించదు", "excl_yes": "వర్తిస్తుంది",
        "title": "పథకాల శోధన ఫలితాలు", "situation": "మీ పరిస్థితి", "schemes": "సరిపోయే అవకాశం ఉన్న పథకాలు",
        "next": "సిఫార్సు చేసిన తదుపరి చర్యలు", "alternatives": "ప్రత్యామ్నాయ పథకాలు", "ineligible": "సరిపోకపోవచ్చు",
        "government": "ప్రభుత్వం", "department": "శాఖ", "benefit": "ప్రయోజనం", "assessment": "అర్హత అంచనా",
        "status": "అర్హత స్థితి", "why": "ఈ పథకం ఎందుకు సరిపోతుంది", "documents": "అవసరమైన పత్రాలు",
        "steps": "దరఖాస్తు దశలు", "deadline": "చివరి తేదీ", "apply_link": "అధికారిక దరఖాస్తు లింక్",
        "source": "అధికారిక మూలం", "verified": "చివరిగా ధృవీకరించిన తేదీ", "limitations": "పరిమితులు",
        "confidence": "సమాచారంపై విశ్వాసం", "questions": "ఎక్కువ పథకాలను తేల్చే ప్రశ్నలు",
        "doc_leverage": "ఎక్కువ పథకాలకు ఉపయోగపడే పత్రాలు", "unverified_link": "ధృవీకరించలేదు. ఇక్కడ వివరాలు సమర్పించవద్దు.",
        "not_found": "ధృవీకరించలేకపోయాం", "handoff": "పంచుకోవడానికి సారాంశం", "disclaimer":
        "ఇది మార్గదర్శకం మాత్రమే, అధికారిక నిర్ణయం కాదు. అర్హతను శాఖ మాత్రమే నిర్ధారించగలదు.",
        "MATCH": "సరిపోతుంది", "NO_MATCH": "సరిపోదు", "UNKNOWN": "తెలియదు",
        "LIKELY_ELIGIBLE": "మీ సమాధానాలు ప్రచురించిన నియమాలను నెరవేర్చినట్లు కనిపిస్తోంది",
        "CONDITIONALLY_ELIGIBLE": "పేర్కొన్న షరతులు నెరవేరితే అర్హత పొందవచ్చు",
        "NEEDS_MORE_INFORMATION": "చెప్పడానికి మరింత సమాచారం కావాలి",
        "LIKELY_INELIGIBLE": "కనీసం ఒక ప్రచురించిన నియమం నెరవేరనట్లు కనిపిస్తోంది",
        "ELIGIBILITY_UNVERIFIED": "అధికారిక నియమాలను ధృవీకరించలేకపోయాం",
        "OFFICIALLY_CONFIRMED": "అధికారిక ప్రక్రియ ద్వారా నిర్ధారించబడింది",
    },
    "kn": {
        "excl_no": "ಅನ್ವಯಿಸುವುದಿಲ್ಲ", "excl_yes": "ಅನ್ವಯಿಸುತ್ತದೆ",
        "title": "ಯೋಜನೆ ಹುಡುಕಾಟದ ಫಲಿತಾಂಶಗಳು", "situation": "ನಿಮ್ಮ ಪರಿಸ್ಥಿತಿ", "schemes": "ಹೊಂದಬಹುದಾದ ಯೋಜನೆಗಳು",
        "next": "ಶಿಫಾರಸು ಮಾಡಿದ ಮುಂದಿನ ಹಂತಗಳು", "alternatives": "ಪರ್ಯಾಯ ಯೋಜನೆಗಳು", "ineligible": "ಹೊಂದದಿರಬಹುದು",
        "government": "ಸರ್ಕಾರ", "department": "ಇಲಾಖೆ", "benefit": "ಸೌಲಭ್ಯ", "assessment": "ಅರ್ಹತೆಯ ಮೌಲ್ಯಮಾಪನ",
        "status": "ಅರ್ಹತೆಯ ಸ್ಥಿತಿ", "why": "ಈ ಯೋಜನೆ ಏಕೆ ಹೊಂದುತ್ತದೆ", "documents": "ಅಗತ್ಯ ದಾಖಲೆಗಳು",
        "steps": "ಅರ್ಜಿ ಸಲ್ಲಿಸುವ ಹಂತಗಳು", "deadline": "ಕೊನೆಯ ದಿನಾಂಕ", "apply_link": "ಅಧಿಕೃತ ಅರ್ಜಿ ಲಿಂಕ್",
        "source": "ಅಧಿಕೃತ ಮೂಲ", "verified": "ಕೊನೆಯ ಪರಿಶೀಲನೆಯ ದಿನಾಂಕ", "limitations": "ಮಿತಿಗಳು",
        "confidence": "ಮಾಹಿತಿಯ ವಿಶ್ವಾಸಾರ್ಹತೆ", "questions": "ಹೆಚ್ಚು ಯೋಜನೆಗಳನ್ನು ತೀರ್ಮಾನಿಸುವ ಪ್ರಶ್ನೆಗಳು",
        "doc_leverage": "ಹೆಚ್ಚು ಯೋಜನೆಗಳಿಗೆ ಉಪಯೋಗವಾಗುವ ದಾಖಲೆಗಳು", "unverified_link": "ಪರಿಶೀಲಿಸಲಾಗಿಲ್ಲ. ಇಲ್ಲಿ ವಿವರಗಳನ್ನು ಸಲ್ಲಿಸಬೇಡಿ.",
        "not_found": "ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ", "handoff": "ಹಂಚಿಕೊಳ್ಳಲು ಸಾರಾಂಶ", "disclaimer":
        "ಇದು ಮಾರ್ಗದರ್ಶನ ಮಾತ್ರ, ಅಧಿಕೃತ ನಿರ್ಧಾರವಲ್ಲ. ಅರ್ಹತೆಯನ್ನು ಇಲಾಖೆ ಮಾತ್ರ ಖಚಿತಪಡಿಸಬಹುದು.",
        "MATCH": "ಹೊಂದುತ್ತದೆ", "NO_MATCH": "ಹೊಂದುವುದಿಲ್ಲ", "UNKNOWN": "ತಿಳಿದಿಲ್ಲ",
        "LIKELY_ELIGIBLE": "ನಿಮ್ಮ ಉತ್ತರಗಳು ಪ್ರಕಟಿತ ನಿಯಮಗಳನ್ನು ಪೂರೈಸುವಂತೆ ಕಾಣುತ್ತವೆ",
        "CONDITIONALLY_ELIGIBLE": "ಸೂಚಿಸಿದ ಷರತ್ತುಗಳು ಪೂರೈಸಿದರೆ ಅರ್ಹರಾಗಬಹುದು",
        "NEEDS_MORE_INFORMATION": "ಹೇಳಲು ಇನ್ನಷ್ಟು ಮಾಹಿತಿ ಬೇಕು",
        "LIKELY_INELIGIBLE": "ಕನಿಷ್ಠ ಒಂದು ಪ್ರಕಟಿತ ನಿಯಮ ಪೂರೈಸಿಲ್ಲದಂತೆ ಕಾಣುತ್ತದೆ",
        "ELIGIBILITY_UNVERIFIED": "ಅಧಿಕೃತ ನಿಯಮಗಳನ್ನು ಪರಿಶೀಲಿಸಲು ಸಾಧ್ಯವಾಗಲಿಲ್ಲ",
        "OFFICIALLY_CONFIRMED": "ಅಧಿಕೃತ ಪ್ರಕ್ರಿಯೆಯಿಂದ ಖಚಿತಪಡಿಸಲಾಗಿದೆ",
    },
}


def t(key, lang="en"):
    return STRINGS.get(lang, STRINGS["en"]).get(key) or STRINGS["en"][key]
