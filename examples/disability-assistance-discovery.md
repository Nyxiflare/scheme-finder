# Example: disability assistance (sensitive data handled with consent)

> **Synthetic example.**

**User:** I'm 24, I have a locomotor disability, and I want to learn a skill and get a job.

**Skill:**
1. Thanks them, and doesn't ask for a diagnosis.
2. Asks whether they have a disability certificate or UDID card, and what percentage it states. It explains that many schemes set a minimum percentage, and that they can skip this.
3. Asks their state.

**User:** UDID says 50%. Kerala.

**Result (excerpt, synthetic):**

```
### Synthetic Disability Skill Grant (TEST)
- Eligibility status: `CONDITIONALLY_ELIGIBLE`: may qualify once the listed conditions are met
  - ✅ Has a disability
  - ✅ Certified disability of 40% or more (TEST)
  - ❔ Enrols in an approved training course (condition to meet)
- Deadline: Application deadline 2026-12-05: 8 day(s) left (checked 2026-11-15).
```

What the skill tells them:
- **Next step:** pick an approved course from the official list. The skill links it only if the link is verified.
- **Deadline:** the 8-day deadline is listed first in the next steps.
- **Job routes:** employment support through National Career Service and the state's disability welfare department, each verified.

The report never repeats the disability details beyond what the criteria show.
