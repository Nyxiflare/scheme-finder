"""Scam check for messages, calls and links about government schemes (standard library only).

Paste an SMS, WhatsApp forward, email or call summary. Returns a risk level and the plain reasons.
It flags patterns; it cannot prove that a message is genuine.
"""

import re

from sf_sources import classify_url

URL_RX = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"')]+|\b[\w\-]+\.(?:com|in|org|net|xyz|top|info|online|site|live|click|link|co|me|app|io)(?:/[^\s<>\"')]*)?")

# (weight, label, pattern). Weights: 3 = alone enough for HIGH, 2 = strong, 1 = supporting.
RED_FLAGS = [
    (3, "Asks for an OTP. No government scheme ever needs your OTP over a call, SMS or chat.",
     r"\b(?:otp|one[\s-]?time[\s-]?password)\b|ओटीपी|ஓடிபி|ఓటీపీ|ಒಟಿಪಿ|ഒടിപി"),
    (3, "Asks for a PIN, password or CVV.", r"\b(?:upi\s*pin|mpin|atm\s*pin|cvv|password|net\s*banking)\b|पिन|पासवर्ड"),
    (3, "Asks you to pay a fee, charge or deposit to receive a benefit or scholarship.",
     r"(?:registration|processing|verification|activation|approval|release|insurance|gst|tax|courier|file)\s*(?:fee|charge|charges|amount)|pay\s*(?:rs\.?|₹|inr)\s*\d|(?:rs\.?|₹|inr)\s*\d+\s*(?:only\s*)?(?:fee|to\s*(?:register|apply|activate|release))|शुल्क|फीस\s*जमा|கட்டணம்|செலுத்த|ഫീസ്|ഫീ\s|അടയ്ക്ക|రుసుము|ఫీజు|చెల్లించ|ಶುಲ್ಕ|ಪಾವತಿಸ"),
    (3, "Asks you to install an app from a link (.apk) or a screen-sharing app.",
     r"\.apk\b|anydesk|teamviewer|quick\s*support|rustdesk|screen\s*shar"),
    (2, "Asks for Aadhaar, PAN or bank details over a message or call.",
     r"(?:send|share|whatsapp|reply\s*with|provide|update|verify)\b.{0,40}\b(?:aadhaar|aadhar|pan|bank\s*(?:account|details)|account\s*number|ifsc|atm\s*card|debit\s*card|आधार)"),
    (2, "Promises a guaranteed or 'pre-approved' benefit.",
     r"\b(?:100\s*%|guarantee[d]?|pre[\s-]?approved|sure\s*shot|confirm(?:ed)?\s*selection|selected\s*for)\b"),
    (2, "Says a benefit was 'approved' or 'sanctioned' by message. Real approvals come after an official application, through the portal or office.",
     r"\b(?:approved|sanctioned|credited\s*soon|has\s*been\s*released)\b|अनुमोदित|स्वीकृत|ஒப்புதல்|அனுமதிக்கப்பட்ட|അനുവദിച്ചു|ఆమోదించ|ಮಂಜೂರು"),
    (2, "Pressure to act immediately.",
     r"\b(?:within\s*\d+\s*(?:hours?|hrs?|minutes?|mins?)|today\s*only|last\s*chance|immediately|urgent(?:ly)?|account\s*will\s*be\s*(?:blocked|suspended|closed)|expires?\s*today)\b|तुरंत|आज\s*ही"),
    (2, "Claims to be an agent, officer or 'helpdesk' who can get you selected.",
     r"\b(?:agent|dalal|middleman|officer\s*from|helpdesk\s*executive|customer\s*care)\b.{0,40}\b(?:scheme|yojana|scholarship|subsidy|loan|pension)"),
    (1, "Asks you to call or WhatsApp a personal mobile number.",
     r"(?:call|whatsapp|contact|message)\D{0,20}(?:\+?91[\s-]?)?[6-9]\d{9}"),
    (1, "Mentions receiving money or a 'refund' you didn't apply for.",
     r"\b(?:you\s*(?:have\s*)?(?:won|received)|refund\s*(?:of|pending)|cashback|lottery|lucky\s*draw|prize)\b"),
    (1, "Asks you to scan a QR code (scanning a QR code is how you pay, not how you receive money).",
     r"\bscan\b.{0,20}\bqr\b|\bqr\s*code\b"),
]


def check_message(text, country="IN"):
    text = text or ""
    low = text.lower()
    flags, score = [], 0
    for weight, label, rx in RED_FLAGS:
        if re.search(rx, low, re.I):
            flags.append({"weight": weight, "reason": label})
            score += weight
    links = []
    for m in URL_RX.finditer(text):
        raw = m.group(0).rstrip(".,;:!?")
        url = raw if raw.lower().startswith("http") else "https://" + raw
        c = classify_url(url, country)
        links.append(c)
        if c["kind"] == "suspicious":
            flags.append({"weight": 3, "reason": f"Suspicious link {c['host']}: " + " ".join(c["reasons"])})
            score += 3
        elif c["kind"] == "third_party":
            flags.append({"weight": 1, "reason": f"Link {c['host']} is not a government website."})
            score += 1
        elif c["kind"] == "invalid":
            flags.append({"weight": 1, "reason": f"Link {raw!r} could not be read as a web address."})
            score += 1
    if any(f["weight"] >= 3 for f in flags) or score >= 4:
        risk = "HIGH"
    elif score >= 2:
        risk = "MEDIUM"
    else:
        risk = "LOW"
    advice = [
        "Do not share OTPs, PINs, passwords, card numbers or full Aadhaar/bank details with anyone who contacts you.",
        "Open the scheme yourself from an official government site (domains ending in .gov.in or .nic.in) instead of the link in a message.",
        "Government schemes do not charge fees to agents for 'selection'. If an official fee exists, it is shown on the official portal.",
        "If the message names an amount, compare it with the amount on the official scheme page; a mismatch is another sign of fraud.",
        "In India, report cyber fraud at https://cybercrime.gov.in or call 1930; report suspicious calls/SMS through Sanchar Saathi (https://sancharsaathi.gov.in).",
    ]
    if risk == "LOW":
        advice.insert(0, "No common scam signs were found, but that doesn't prove it's genuine. Verify on the official portal.")
    return {"risk": risk, "score": score, "flags": flags, "links": links, "advice": advice}
