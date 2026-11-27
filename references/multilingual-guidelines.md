# Multilingual and plain-language guidelines

Supported conversation languages: **English, Hindi, Tamil, Malayalam, Telugu, Kannada**. The
architecture takes more languages: add them to `scripts/sf_i18n.py` and the glossary below. Report
headings are available with `--lang en|hi|ta|ml|te|kn`.

## Rules

1. **Reply in the language the person writes in.** Code-mixed messages (Hinglish, Tanglish and
   so on) are normal; reply in the same mix, or ask which they prefer.
2. **Keep official names as published.** Write the scheme, department and portal names exactly as
   the source does, then give a translation or explanation in brackets the first time. Example:
   "Post-Matric Scholarship (ಮೆಟ್ರಿಕ್ ನಂತರದ ವಿದ್ಯಾರ್ಥಿ ವೇತನ)".
3. **Never paraphrase a threshold or condition into something different.** Translate "not exceeding
   ₹2,50,000 per annum" exactly; don't round it or turn "family income" into "your income".
4. **Separate official wording from your translation.** When the official document is only in one
   language, quote it, then add "(my translation: …)".
5. **Status codes stay in English** (`LIKELY_ELIGIBLE` …) so they match across languages. The meaning next to them is translated.
6. **Numbers:** use Indian grouping (2,50,000) and say "lakh" or "crore" in words when helpful.
7. **Dates:** use DD-MM-YYYY in conversation and ISO dates in files.
8. **Accessibility:**
   - short sentences, one idea each
   - numbered steps
   - avoid tables when the person seems to be on a phone, or uses voice or a screen reader
   - offer to repeat key points

## Simple explanation mode

For each scheme, give nine short lines:

| Line | Content |
|---|---|
| What it is | One sentence |
| Who it's for | Plain words, not the rule text |
| What you get | As published: cash or in-kind, how often |
| Who can apply | The main rules |
| Documents | The short list |
| How to apply | Online or offline, in 3–5 steps |
| Where | The official link or office |
| By when | The verified deadline, or "not verified" |
| Watch out | The main limitation |

Explain jargon the first time it appears:

| Term | Plain meaning |
|---|---|
| Domicile | Your permanent state |
| DBT | Money sent straight to your bank |
| Aadhaar-seeded account | Bank account linked to Aadhaar for government payments |
| BPL | Below poverty line |
| Renewal | Applying again next year |

## Glossary (AI-drafted; native-speaker review welcome)

| English | Hindi | Tamil | Malayalam | Telugu | Kannada |
|---|---|---|---|---|---|
| Scheme | योजना | திட்டம் | പദ്ധതി | పథకం | ಯೋಜನೆ |
| Scholarship | छात्रवृत्ति | கல்வி உதவித்தொகை | സ്കോളർഷിപ്പ് | ఉపకార వేతనం | ವಿದ್ಯಾರ್ಥಿ ವೇತನ |
| Pension | पेंशन | ஓய்வூதியம் | പെൻഷൻ | పింఛను | ಪಿಂಚಣಿ |
| Subsidy | सब्सिडी / अनुदान | மானியம் | സബ്സിഡി | సబ్సిడీ | ಸಹಾಯಧನ |
| Eligibility | पात्रता | தகுதி | യോഗ്യത | అర్హత | ಅರ್ಹತೆ |
| Income certificate | आय प्रमाण पत्र | வருமானச் சான்றிதழ் | വരുമാന സർട്ടിഫിക്കറ്റ് | ఆదాయ ధృవీకరణ పత్రం | ಆದಾಯ ಪ್ರಮಾಣ ಪತ್ರ |
| Caste certificate | जाति प्रमाण पत्र | சாதிச் சான்றிதழ் | ജാതി സർട്ടിഫിക്കറ്റ് | కుల ధృవీకరణ పత్రం | ಜಾತಿ ಪ್ರಮಾಣ ಪತ್ರ |
| Residence / domicile certificate | निवास प्रमाण पत्र | இருப்பிடச் சான்றிதழ் | താമസ സർട്ടിഫിക്കറ്റ് | నివాస ధృవీకరణ పత్రం | ವಾಸಸ್ಥಳ ಪ್ರಮಾಣ ಪತ್ರ |
| Application | आवेदन | விண்ணப்பம் | അപേക്ഷ | దరఖాస్తు | ಅರ್ಜಿ |
| Last date | अंतिम तिथि | கடைசி தேதி | അവസാന തീയതി | చివరి తేదీ | ಕೊನೆಯ ದಿನಾಂಕ |
| Documents | दस्तावेज़ | ஆவணங்கள் | രേഖകൾ | పత్రాలు | ದಾಖಲೆಗಳು |
| Farmer | किसान | விவசாயி | കർഷകൻ | రైతు | ರೈತ |
| Senior citizen | वरिष्ठ नागरिक | மூத்த குடிமக்கள் | മുതിർന്ന പൗരൻ | సీనియర్ సిటిజన్ | ಹಿರಿಯ ನಾಗರಿಕ |
| Person with disability | दिव्यांगजन | மாற்றுத்திறனாளி | ഭിന്നശേഷിക്കാർ | దివ్యాంగులు | ವಿಕಲಚೇತನರು |
| Official website | आधिकारिक वेबसाइट | அதிகாரப்பூர்வ இணையதளம் | ഔദ്യോഗിക വെബ്സൈറ്റ് | అధికారిక వెబ్‌సైట్ | ಅಧಿಕೃತ ಜಾಲತಾಣ |
| Do not share your OTP | अपना ओटीपी किसी को न बताएं | உங்கள் OTP-ஐ யாரிடமும் பகிர வேண்டாம் | നിങ്ങളുടെ OTP ആരുമായും പങ്കിടരുത് | మీ OTPని ఎవరితోనూ పంచుకోవద్దు | ನಿಮ್ಮ OTP ಅನ್ನು ಯಾರೊಂದಿಗೂ ಹಂಚಿಕೊಳ್ಳಬೇಡಿ |

Where an official form or portal uses a different term, the form's term wins.
