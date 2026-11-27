# Scheme Finder

**Find the government schemes, scholarships, pensions and subsidies you may be entitled to, and
apply safely.** India first (central plus every state and UT), with architecture ready for other countries.
It's a free, open-source agent skill for Claude Code and any browsing-capable agent.

```bash
npx skills add Nyxiflare/scheme-finder
```

Then just ask: *"My father is a farmer in Maharashtra with 3 acres. What schemes can he get?"*,
*"ನನ್ನ ತಮ್ಮನಿಗೆ ಯಾವ scholarship ಸಿಗುತ್ತೆ?"* (Which scholarship can my younger brother get?), or *"Is this scholarship SMS real?"*

## What makes it different

Government portals like myScheme already list thousands of schemes. Scheme Finder doesn't try to replace
them. It does the parts a list can't:

| | |
|---|---|
| **Live, sourced research** | Opens the official page for every scheme. Every rule, amount, document and deadline carries its source URL and the date it was checked |
| **A real eligibility engine** | Three-valued logic (match / no match / unknown) with alternatives, exclusions and conditional requirements. Missing information never turns into "eligible" |
| **Honest status** | `LIKELY_ELIGIBLE`, `CONDITIONALLY_ELIGIBLE`, `NEEDS_MORE_INFORMATION`, `LIKELY_INELIGIBLE`, `ELIGIBILITY_UNVERIFIED`. `OFFICIALLY_CONFIRMED` only when an official process confirmed it |
| **Asks the fewest questions** | "Questions that would settle the most schemes" ranks what to ask next, and sensitive questions are always optional |
| **Documents that unlock the most** | Tells you which certificate to get first, because it's needed by the most schemes still open to you |
| **Scam shield** | Checks messages and links for OTP and fee requests, look-alike portals, `.apk` downloads and urgency tricks. Points to 1930 and cybercrime.gov.in |
| **Link verification** | Every application link is checked. Anything not on an official domain is flagged "Do not submit details here" |
| **Helper mode** | Built for the people who actually do the applying: parents, students, CSC and e-Sevai operators, NGOs, college scholarship cells. Gives a one-page hand-off summary in the beneficiary's language |
| **Six languages** | English, Hindi, Tamil, Malayalam, Telugu and Kannada, with official terms kept as published |
| **Privacy by design** | Never asks for Aadhaar, PAN, bank details, OTPs or uploads. The profile is passed inline and never saved, and the scripts refuse identity numbers |
| **Deadlines you can trust** | Only verified dates go into the `.ics` calendar export. Application, registration, verification and renewal deadlines are kept separate |
| **Tested on real cases** | Before release it was run end to end on official portals: a Karnataka BCom scholarship case and a Tamil Nadu widow pension case with a scam SMS. Every problem found is fixed and has a regression test |
| **No backend** | Python standard library only, offline tests, works with any agent that can browse |

## How it works

1. **Understand.** A short conversation: who it's for, state, need, and a few ranges.
2. **Research.** Official portals first (`references/portal-registry.json` lists 32 portals that answered when checked on 2026-11-27, plus any `.gov.in`/`.nic.in` site). News and blogs are used for discovery only.
3. **Structure.** Each scheme is written as rules, exclusions, documents, deadlines and links, every fact with its source.
4. **Assess.** `scripts/scheme_finder.py report` runs the engine, ranks by fit (never by popularity) and explains why.
5. **Close gaps.** Ask the top 1–3 open questions, then re-run.
6. **Act.** Checklists, official links, steps, alternatives, the hand-off summary and the optional tracker.

## Scripts

```bash
python scripts/scheme_finder.py validate  --schemes schemes.json          # honesty + structure checks
python scripts/scheme_finder.py report    --profile '{...}' --schemes schemes.json --lang ta
python scripts/scheme_finder.py questions --profile '{...}' --schemes schemes.json
python scripts/scheme_finder.py checklist --profile '{...}' --schemes schemes.json --id <scheme>
python scripts/scheme_finder.py compare   --profile '{...}' --schemes schemes.json
python scripts/scheme_finder.py handoff   --profile '{...}' --schemes schemes.json --lang hi
python scripts/scheme_finder.py link https://example.com/apply
python scripts/scheme_finder.py scam --text "Pay Rs 499 and share OTP..."
python scripts/scheme_finder.py redact --text "my aadhaar is ..."
python scripts/scheme_finder.py track add|doc|stage|note|list|ics ...
```

Tests: `python -m unittest discover -s tests` runs 95 offline tests on synthetic data.
On Windows, if your terminal can't print Indian scripts, run Python with `-X utf8`.

## Important

- **This is guidance, not an official decision.** Only the department can confirm eligibility.
- **It never invents scheme details.** When something can't be verified, it says so.
- **The example and test schemes are synthetic.** They're clearly marked TEST and don't exist.
- **Apply only on official portals.** Never share an OTP and never pay an agent. Fraud helpline (India): **1930**.

## Files

```
SKILL.md                      the skill (workflow, rules, output format)
references/                   methodology, sources, privacy, scams, languages, categories, schema, portal registry
scripts/                      engine (sf_rules), sources/links/deadlines (sf_sources), privacy, scam, report, i18n, tracker, CLI
examples/                     six worked conversations (synthetic data)
tests/                        eligibility, sources/privacy/scam, workflow/CLI tests + synthetic fixtures
```

Contributions are welcome, especially native-speaker review of the translations and state-specific
research notes. See [CONTRIBUTING.md](CONTRIBUTING.md). MIT licence.
