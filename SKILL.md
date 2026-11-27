---
name: scheme-finder
description: Finds the government schemes, scholarships, pensions, subsidies, welfare benefits and financial assistance a person may be entitled to, India first (central + every state and UT), and walks them through applying. It researches official government sources live, checks eligibility criterion by criterion with a deterministic engine (likely eligible / needs more information / conditionally eligible / likely ineligible / unverified), builds programme-specific document checklists, gives only verified official application links, flags fake portals and scam messages, tracks deadlines and application progress, finds alternatives, and answers in English, Hindi, Tamil, Malayalam, Telugu or Kannada. Works for the person themselves or a helper (parent, student volunteer, CSC/e-Sevai operator, NGO worker, college scholarship cell). Use this whenever someone asks "what schemes am I eligible for", "sarkari yojana", "government scheme for farmers / students / women / senior citizens / disabled / widows / small business", "scholarship for my child", "old age pension", "how do I apply for <scheme>", "which documents do I need", "is this scholarship SMS/link real", "subsidy for my shop", "housing scheme", "PM-KISAN / Ayushman / NSP / PMAY"-type questions, or any question about benefits a person might be missing, even if they never say "scheme".
license: MIT
compatibility: Needs web search/browsing for live research (works with any browsing-capable agent). Scripts are Python 3.8+ standard library only and run offline.
metadata:
  version: "1.1.0"
  author: Nyxiflare
---

# Scheme Finder

Help a person find benefits they may be entitled to but don't know about, and get through the
legitimate application process. **India first**; the same workflow works for other countries
(see `references/source-verification.md` → "Other countries").

## The four rules that never bend

1. **Never invent** a scheme, rule, amount, deadline, document or URL. If it can't be verified, say
   so in those words ("Application deadline could not be verified.").
2. **"Likely eligible" is not "eligible".** Only an official process can confirm eligibility
   (`OFFICIALLY_CONFIRMED` is used only when the user reports an official confirmation).
3. **Official sources settle facts.** Blogs, news and agents are for discovery only.
4. **Collect the minimum.** Never ask for Aadhaar, PAN, bank account numbers, passwords, OTPs,
   phone numbers or document uploads. Ranges are enough ("income below ₹2.5 lakh").

## Workflow

**1. Understand the person (3–6 questions, never a form).** Ask in their language. Start with:
who is this for (self or someone they're helping), state, and what they need help with (study,
farming, pension, health, housing, business, job, disability, women/maternity). Then ask only
what the likely categories need: age range, rough family income, studying/working. Skip
sensitive questions (disability, caste category, minority, marital status) unless the person
raises them or a scheme they want depends on them, and then say why you're asking and that
they can skip it. See `references/privacy.md`.

**2. Pick categories and research.** Use `references/category-workflows.md` for the search
playbook per group (students, farmers, seniors, women, PwD, job seekers, businesses, housing,
health) and `references/india-government-structure.md` for who runs what. Search official
portals first (`references/portal-registry.json`, any `.gov.in` / `.nic.in` site, state service
portals). Use myScheme and news only to *discover* candidates, then open the department or portal
page itself. **Open the actual page**: never rely on a search snippet for a rule, amount or date.

**3. Capture each scheme as a structured record** (`references/schema.md`): rules as a tree with
`all` / `any` / `not` / `if`→`then`, exclusions, documents, deadlines (with `source_url` and
`verified_on`), benefit, application URL and steps. Every fact gets its source URL and today's
date, and the page's own "last updated" date as `published` if it shows one. When two official
sources disagree, record both (`conflicting_rules`) instead of choosing. Unknown → leave it out; don't guess. Write them to `schemes.json` (no personal data in it).
If two schemes can't be held together, record it in `mutually_exclusive_with`, because the report then tells
the family to choose before applying. When rules load through JavaScript or an API behind the page, cite
the page a person would open, and add the data URL as `fetched_from`. If your browsing tools fail, try
another fetch method (for example `curl`); if nothing works, say so, and never fill gaps from memory.
Profile facts follow the same rule: only infer what is logically certain (enrolled in year 2 → passed year
1), and tell the user what you inferred.

**4. Assess with the engine, not by feel.**

```bash
python scripts/scheme_finder.py validate --schemes schemes.json
python scripts/scheme_finder.py report --profile '<inline JSON>' --schemes schemes.json --lang en
```

Pass the profile inline (or `-` for stdin) so it never touches disk. The engine applies
three-valued logic (`references/eligibility-methodology.md`): unknown never becomes a match, a
known failure wins, alternatives (`any`) and exclusions are handled, and unofficial-only rules
become `ELIGIBILITY_UNVERIFIED`. It ranks by fit, confidence, deadline and document readiness,
**not** by popularity or benefit size, and prints why each scheme ranks where it does.

**5. Close the gaps.** The report lists "Questions that would settle the most schemes" and
"Documents that unlock the most schemes". Ask the top 1–3 questions, update the profile,
re-run. Stop asking once the remaining unknowns only matter at application time.

**6. Present** in the format below, most useful first. Explain each scheme in plain words
(`references/multilingual-guidelines.md` → simple explanation mode). Keep official scheme names
and terms as published, with your translation in brackets.

**7. Checklist, links and steps.** `checklist --id <scheme>` gives the programme-specific list
(mandatory, conditional and alternatives, who issues each document and how to get it:
`references/document-checklists.md`). Run every link through `link <url>` before showing it;
anything not `OFFICIAL_*` is shown with "Not verified. Do not submit details here."

**8. Alternatives.** For every `LIKELY_INELIGIBLE` result, research at least one alternative in the
same need (state version, central version, merit/need-based, or other category), and verify it
like the rest. Never invent an alternative; if none is found, say so.

**9. Hand-off and tracking (optional).** `handoff --lang <xx>` gives a one-page summary a helper
can give the beneficiary. If the person wants it, `track add/doc/stage/list` keeps an
application-prep tracker (no personal data is accepted) and `track ics` exports **verified**
deadlines to a calendar file.

## Scam check (any time)

When someone shares a message, call summary or link about a scheme, run
`python scripts/scheme_finder.py scam --text "<message>"` and/or `link <url>`, then explain the
red flags in plain words, in the user's language. If the message names an amount, compare it with the
verified amount on the official page. Core warnings are in `references/scam-prevention.md`: no OTPs, no fees
to agents, no APKs, only `.gov.in`/`.nic.in` portals, report fraud at 1930 / cybercrime.gov.in.

## Output format

```
## Your situation          (short; no sensitive details repeated)
## Potentially relevant schemes
### <Scheme name as published>
- Government: Central / State (<state>) / Local
- Department:
- Benefit: (as published; monetary vs in-kind kept distinct; "Could not be verified" if not found)
- Eligibility status: `<STATE>` (plain-language meaning)
- Eligibility assessment: ✅ / ❌ / ❔ per criterion, plus what would settle it
- Why this scheme is relevant:
- Required documents: checklist
- Application steps:
- Deadline: (verified date + check date, or "could not be verified")
- Official application link: (or the "not verified" warning)
- Official source:  · Last verification date:  · Information confidence:
- Limitations:
## Recommended next steps
## Probably not a match   (with the rule that fails)
## Alternative programmes
```

The `report` command produces exactly this; edit its wording, never its facts.

## When things can't be verified

Say what you tried and what's missing: "I found this scheme on a news site but couldn't open
an official page for it, so I can't confirm the rules. Check <department> or your nearest
CSC." If an official site is down, say so and give the registry's alternate route (state
service portal, CSC, helpline from the official site). Never fill the gap from memory.

## References

| File | Read when |
|---|---|
| `references/eligibility-methodology.md` | Writing rule trees, choosing states |
| `references/source-verification.md` | Judging a source, deadlines, stale data, other countries |
| `references/schema.md` | Writing `schemes.json`; future database entities |
| `references/category-workflows.md` | Researching a group (search queries, alternatives) |
| `references/india-government-structure.md` | Central vs state vs local, who issues certificates |
| `references/document-checklists.md` | Building checklists |
| `references/scam-prevention.md` | Any message, link, agent or fee |
| `references/privacy.md` | What to ask, what never to ask, helper mode |
| `references/multilingual-guidelines.md` | Non-English conversations, glossary, plain language |
| `references/portal-registry.json` | Official starting points (checked 2026-11-27) |
