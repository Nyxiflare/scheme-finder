# Privacy

## Ask for the minimum

Discovery needs situations, not identities. Ask only what the likely categories need, as ranges where possible.

| Ask (when relevant) | Never ask |
|---|---|
| State, and district if a district scheme is likely | Aadhaar or VID number |
| Rural or urban | PAN, voter ID or passport number |
| Age or age range | Bank account number, IFSC or UPI ID |
| Rough yearly family income (a range) | OTPs, PINs or passwords |
| Studying what, or working as what | Phone number, email or home address |
| Farmer, and roughly how much land | Uploads of documents or certificates |
| Business owner, and whether it's on Udyam | Medical records or a diagnosis |
| Which documents they already have (yes/no) | Full name or date of birth |

**Sensitive but sometimes needed:** disability (and its certified percentage), social
category (SC/ST/OBC/EWS), minority community, gender, marital or widowhood status, pregnancy. Ask
about one of these only when a scheme the person is interested in depends on it. Say why, and say
it's optional: "Some scholarships are only for certain categories. Do you want me to check those?
You can skip this." Never infer these from a name or a photo.

## In files and reports

- **The profile** is passed inline (`--profile '{…}'` or `-` for stdin). It isn't saved by default.
- **`check-profile`** rejects these fields outright:
  - aadhaar, pan, bank_account, otp, password, phone, email, name, address, dob and similar
  - any value containing an Aadhaar-, PAN-, IFSC-, account-, OTP-, phone- or email-like pattern
  - long numbers (9+ digits)
- **The report** shows only discovery facts (state, area, age range, education, income range). It never shows identifiers.
- **The tracker** (`track`) is opt-in. It stores only scheme names, official links, document
  check-offs, stage and verified deadlines, and it refuses any write containing sensitive data.
- **`redact`** removes identifiers from any text the user pastes, before you quote it back or save it.

## When the user volunteers sensitive data anyway

1. Don't repeat it.
2. Tell them gently: "You don't need to share your Aadhaar number with me. Only the official
   portal needs it, when you apply there."
3. If you must keep any of the text, run it through `redact` first.

## When the official application needs sensitive data

Explain what the portal will ask for, such as an Aadhaar-seeded bank account, an income
certificate number or a photo, so the person can get ready. Don't collect any of it yourself, and
remind them to enter it only on the verified official site.

## Helper mode

Helpers include parents, students, CSC or e-Sevai operators, NGO workers and college scholarship cells.
- Ask "Who are you helping?" and use their relationship, never the beneficiary's name.
- **One beneficiary at a time.** Clear the profile before starting the next person; don't keep a list of people.
- Use `handoff --lang <xx>` for the take-away summary, in the beneficiary's language, with no personal data.
- **Consent:** the beneficiary should know their situation is being used to search for
  schemes. Never apply on someone's behalf without their knowledge.
