# Scam prevention

People looking for benefits are prime scam targets. Build these warnings into every result. Use
`scam --text` for any message the person shares, and `link` for any URL.

## Red flags (all detected by `scripts/sf_scam.py`)

| Sign | Why it's a scam sign |
|---|---|
| Asks for an **OTP**, PIN, password or CVV | No scheme needs these over a call, SMS or chat. Sharing an OTP can give someone your account |
| Asks you to pay a **fee to get selected or released** ("registration fee ₹499", "processing charge", "GST on your grant") | Real application fees, if any, appear on the official portal. Agents and callers can't speed up selection |
| A link to an **.apk** or a screen-sharing app (AnyDesk, TeamViewer, "Quick Support") | These are used to read OTPs and drain accounts |
| A **look-alike website** (`pmkisan-gov.in`, `scholarship-gov.online`, `gov.in.verify-now.com`), a shortened link, an IP address or a free site builder | Official Indian government sites end in `.gov.in` or `.nic.in`. A few official portals are on other domains; those are listed in `portal-registry.json` |
| A **guaranteed, pre-approved or "you are selected"** message for a scheme you didn't apply to | Selection only happens after an official application |
| **Urgency**: "within 24 hours", "account will be blocked", "last chance today" | Pressure stops people from checking |
| An **agent, middleman or "officer"** offering to get you selected | Only the department decides |
| **Aadhaar, PAN or bank details** requested over WhatsApp, SMS or a call | Enter these only on the official portal, yourself |
| "Scan this **QR code** to receive money" | Scanning a QR code sends money; it doesn't receive it |

## What to tell people (in their language)

1. **Apply only on the official site**, found from a `.gov.in`/`.nic.in` page, not from a message link.
2. **Never share an OTP, PIN or password** with anyone, including someone claiming to be from the government or a bank.
3. **Don't pay anyone to get selected.** If the portal itself shows a fee, pay only there.
4. **If money or data was lost:** call **1930** or report at **https://cybercrime.gov.in** as soon as
   possible. Report suspicious calls and SMS through **Sanchar Saathi** (https://sancharsaathi.gov.in).
   Contact the bank immediately to block the account or card.
5. **A CSC charging for help is normal; a "selection fee" is not.**

## Limits

`scam` flags known patterns. A `LOW` result doesn't prove a message is genuine. Always end
with "verify on the official portal".
