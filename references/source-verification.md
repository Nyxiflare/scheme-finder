# Source verification

## Hierarchy

| Level | Source | Can settle facts? |
|---|---|---|
| 1 | Official application portal (NSP, state scholarship portal, scheme portal) | Yes |
| 2 | Ministry or department website | Yes |
| 3 | Government notification, order (G.O.) or gazette | Yes, and it wins on the exact wording |
| 4 | Official programme documentation: guidelines PDF, FAQ, operational manual | Yes |
| 5 | Government-supported information portal (myScheme, india.gov.in, UMANG) | Yes, with a "confirm on the department page" note |
| 6 | Reliable secondary source (established newspaper, university notice) | Discovery only |
| 7 | News, blogs, YouTube, agents, WhatsApp forwards | Discovery only |

`scripts/sf_sources.py` enforces this hierarchy. A source declared as level 1–4 on a host that isn't an
official government domain, or isn't in the portal registry, is downgraded to level 6. A
suspicious host is downgraded to level 7.

## The verification routine for each scheme

1. **Discover the scheme** anywhere (myScheme, news, a helper's tip).
2. **Find the official page.** Search for `"<scheme name>" site:gov.in`, the department's own site,
   or the state service portal. Prefer the guidelines PDF or notification for exact wording.
3. **Open the page itself and read it.** Search-result snippets don't count.
4. **Capture these fields**, each with its source URL and today's date as `checked`:
   - name and identifier
   - department and ministry
   - jurisdiction
   - eligibility, exclusions and documents
   - benefit (type, amount text and frequency as published)
   - application URL and steps
   - deadlines, each with `kind`, `date`, `source_url` and `verified_on`
5. **When sources conflict**, the more recent official document wins. Record the conflict in
   `unresolved` and tell the user.
6. **When the official site is unreachable**, say so. Keep the scheme as `ELIGIBILITY_UNVERIFIED`
   if only secondary sources exist, and suggest the offline route (CSC, taluk or block office,
   the department helpline listed on an official page).

## Freshness

The engine treats information as stale after these intervals:

| Topic | Stale after |
|---|---|
| Eligibility, documents, benefit | 120 days |
| Application details | 60 days |
| Deadlines | 30 days |

Undated sources are always stale. Stale facts lower the information confidence and the report says "re-check".

Information confidence (`HIGH` / `MEDIUM` / `LOW`) describes the scheme information, not the person's eligibility:

| Confidence | Condition |
|---|---|
| HIGH | Eligibility, documents and application all come from level 1–4 sources that aren't stale |
| MEDIUM | Something comes only from a level 5 source, or is stale |
| LOW | A topic has no source, or only level 6–7 sources |

## Deadlines

- **Never invent a date.** With no date: "Application deadline could not be verified."
- **Permanent scheme with no visible window:** "Scheme existence is verified, but current application availability is unverified."
- **A date without a source and a check date** is shown as unverified, never as a fact.
- **Keep deadline kinds separate:** application, registration, document submission, institute or office verification, and renewal. Fresh applications and renewals often have different dates.
- **Passed dates** are shown as closed, with a prompt to check for extensions or a new window.
- **Dates within 14 days** are flagged as closing soon.

## Links

Run `python scripts/scheme_finder.py link <url>` before showing any link. Outcomes:

| Result | What it means |
|---|---|
| `OFFICIAL_GOVERNMENT` | A `.gov.in` or `.nic.in` host (or the country's equivalent) over https. Safe to apply |
| `OFFICIAL_REGISTRY` | Official but not a government domain, listed in `portal-registry.json` (for example jansamarth.in) |
| `THIRD_PARTY` | Fine to read. Never the place to apply, pay or enter details |
| `SUSPICIOUS` | One of: a look-alike of a government site, a shortened link, a raw IP address, punycode, an `.apk` download, or a free website builder. Never show it as a place to apply |

An official page served over plain http is flagged as not safe for personal details.

## Other countries

Country rules live in `COUNTRY_RULES` in `sf_sources.py`. Already covered:

| Code | Country | Official domains |
|---|---|---|
| IN | India | `.gov.in`, `.nic.in` |
| US | United States | `.gov`, `.mil`, usa.gov |
| GB | United Kingdom | `.gov.uk`, gov.uk |
| CA | Canada | `.gc.ca`, canada.ca |
| AU | Australia | `.gov.au` |
| NZ | New Zealand | `.govt.nz` |
| SG | Singapore | `.gov.sg` |

To add a country:
1. Add its official suffixes.
2. Add a registry section for its official non-government domains.
3. Add a government-structure reference like `india-government-structure.md`.

The engine, states, checklists and report work unchanged.
