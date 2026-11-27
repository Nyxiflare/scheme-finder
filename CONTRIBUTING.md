# Contributing

Thank you for helping people find benefits they're entitled to.

## Ground rules

1. **No invented data.** Every scheme fact you add to a reference must cite an official source and give the date you checked it.
2. **Synthetic test data only.** Test schemes are named `... (TEST)` and use made-up URLs.
3. **No personal data, ever.** Not in issues, tests or examples.
4. **Standard library only** for scripts, so the skill runs anywhere.

## Good first contributions

- **Translation review:** check `scripts/sf_i18n.py` and the glossary in `references/multilingual-guidelines.md` for Hindi, Tamil, Malayalam, Telugu and Kannada, and improve them.
- **A new language:**
  - add a block to `STRINGS` and a glossary column
  - the tests require every key in every language
- **Portal registry:**
  - add official state portals to `references/portal-registry.json`
  - include the date you confirmed each one loads
  - non-government domains need proof that they're official
- **Category workflows:** add Ask / Search / Watch / Alternatives notes in `references/category-workflows.md`.
- **Another country:**
  - add official domains to `COUNTRY_RULES` in `scripts/sf_sources.py`
  - add a government-structure reference
  - add tests

## Development

```bash
python -m unittest discover -s tests
python scripts/scheme_finder.py validate --schemes tests/fixtures/synthetic_schemes.json
```

Add a test for every behaviour change, especially anything about eligibility, deadlines, links or privacy.
