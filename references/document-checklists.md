# Document checklists

Every checklist is built for **one programme**, from that programme's official document list.
Never apply a generic "all documents" list.

## Per document, capture

| Field | Notes |
|---|---|
| `name` | As the portal names it, for example "Income certificate issued by Tahsildar" |
| `key` | Stable code so the same document can be matched across schemes (`income_certificate`, `caste_certificate`, `domicile_certificate`, `marks_card`, `bank_passbook`, `land_record`, `disability_certificate`, `udyam_certificate`, `ration_card`, `photo`, `fee_receipt`, `bonafide_certificate`, `age_proof`) |
| `mandatory` | `true` or `false`, as published |
| `condition` + `condition_text` | Rule tree plus plain words, for documents needed only in some cases. For example: caste certificate only under a reserved category; disability certificate only under the PwD quota |
| `why` | What the portal uses it for, if stated |
| `issuer`, `how`, `url` | Who issues it and the official route to get it. See `india-government-structure.md`. Only include a `url` that `link` has verified |
| `alternatives` | Only when the official page lists accepted alternatives, for example a DigiLocker copy or a self-declaration format |
| `source_url` | The official page listing this document. Without it, the document is shown as unverified |

## How the engine treats documents

- **The condition doesn't apply:** the document is dropped. A general-category student is never told to get a caste certificate.
- **It's unknown whether the condition applies:** the document stays in, marked "only if …".
- **The person already has it** (from `documents_held` in the profile): it's ticked `[x]`.
- **"Documents that unlock the most schemes"** counts the mandatory documents still missing across all
  schemes that are still possible. Use it to tell the person what to get first. Certificates
  can take days or weeks to issue, so lead with them.

## Practical tips to include (where official sources support them)

- **Check name spelling and date of birth across documents** before applying. Mismatches are a frequent reason for rejection.
- **Issue dates:** some portals want an income certificate issued in the current financial year. Only say this if the scheme's page says it.
- **Uploads:** keep scans in the size and format the portal asks for.
- **Keep the acknowledgement** or application number after submitting. That's the only thing worth writing down; it's not sensitive.

## Output

`python scripts/scheme_finder.py checklist --profile '<json>' --schemes schemes.json --id <scheme-id>` prints:

```
- [ ] **Income certificate** (mandatory)
  - Issued by: …
  - How to get it: …
  - Official link: …
  - Verification: from the official scheme source
- [ ] **Caste certificate** (mandatory; only if applying under a reserved category)
- [x] **Previous year marks card** (mandatory)
  - Accepted alternatives: DigiLocker copy
```
