---
name: field-errors
description: Assess failed form submission, error identification, accessible association, and preserved input from a redacted interaction trace.
---
# Failed form submission recovery
An invalid form should enable recovery without making a user re-enter valid work.
- Identify every invalid field with a stable ID. Check that its error is visible and programmatically associated with that field; a red border alone does not convey the error.
- Focus should go to an actionable error summary or the first invalid field according to the documented form contract. If using a summary, confirm its links move focus to affected inputs.
- Each error should explain the problem and how to correct it when possible. Do not expose personal data in a shared trace; record booleans for preservation instead of field values.
- After correcting input, verify stale error state clears and valid input remains. A single captured boolean cannot prove the accuracy or comprehensibility of a message; inspect the actual UI separately.
