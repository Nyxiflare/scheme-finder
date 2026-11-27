# Example: pension discovery where only a blog had the rules

> **Synthetic example.**

**User (Tamil):** என் அம்மாவுக்கு 67 வயசு, அப்பா இல்லை. எந்த pension கிடைக்கும்? (My mother is 67 and my father has passed away. Which pension can she get?)

**Skill:** asks about the rough family income or the ration card type, and the state. The user says Tamil Nadu, with a priority ration card.

**Research:**
- one candidate appeared only on a news blog (level 6)
- the state department page for it didn't load during the session
- a widow pension and an old-age pension were found on the official state pages (level 2)

**Result (excerpt, synthetic):**

```
### Synthetic Old Age Pension (TEST, blog-only)
- Eligibility status: `ELIGIBILITY_UNVERIFIED`: the official rules could not be verified
  - ⚠️ Eligibility comes only from an unofficial or secondary source; confirm it on the official scheme page.
- Official application link: https://best-yojana-news.example.com/apply (Not verified. Do not submit details here.)
- Information confidence: LOW (only unofficial sources for: eligibility, documents; no source for: application)
```

What the skill says:
- "I couldn't confirm this one from an official page, so don't apply through that link."
- "The two schemes from the state department are listed first."
- "You can also ask at the taluk office or an e-Sevai centre."

The skill also checks the rule that a person usually can't receive two state pensions at once. It does this only by reading the official pages, and shows the exclusion if it is published.
