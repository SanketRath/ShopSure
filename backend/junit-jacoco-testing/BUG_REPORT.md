# Bug Report

## Scope

Defects below were found from observable project data and source behavior. No artificial defect or fabricated failure was created.

## DEF-001: Duplicate account IDs remove one account during startup

- **Severity:** Medium
- **Priority:** Medium
- **Module:** Login / account loading
- **Status:** Open
- **Evidence:** `backend/data/credentials.json` contains two records with the ID `a60e1dde-ea67-4c77-b059-4e33a8ac6fe0`:
  - Ayush-Test: `ayush@gmail.com`
  - Aarya-Test: `aarya@gmail.com`
- **Source behavior:** `load_credentials()` in `backend/app/main.py` creates `USERS` by mapping each record by `record["id"]`; later records with the same key replace earlier records.
- **Steps to reproduce:**
  1. Start the FastAPI backend.
  2. Load `backend/data/credentials.json`.
  3. Observe the in-memory `USERS` map.
  4. Attempt to use the Ayush-Test account for login.
- **Expected result:** Both credential records should remain independently available for login.
- **Actual result:** Ayush-Test is replaced by Aarya-Test because both records use the same ID.
- **Screenshot:** Not available. This report records source and data evidence only.
- **Suggested fix:** Assign Ayush-Test and Aarya-Test unique UUID values, or reject duplicate IDs during credential loading and report the data error.

## Screenshot availability

No defect screenshots were available in the project before this practical was prepared. No screenshot was created artificially.
