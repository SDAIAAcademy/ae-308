# Changes

## 2027.3.0 (2026-12-14)

- Replaced: Day 1 session 4 "Scoring and choosing what to test" with "Threats to the model and its training data": poisoned labels that portal corrections put into a retraining set, a reply drafter that memorised IBANs and mobiles from case notes, why an output filter is only interim, de-identification and retraining from the clean base, and one callout on membership inference. New slides `models-learn`, `labels-are-input`, `backdoor-hides`, `who-filed`, `label-controls`, `tuned-is-store`, `filter-interim`, `fix-at-source`, checkpoint `check-memorised`; new lab 1.4 `D1_4_training_data_threats` (25 min, five steps) with its references; new synthetic data `routing.jsonl` and `case_notes.jsonl` from `prepare_data.py` (own seed stream, the other data files are unchanged); `U.router`, `U.drafter`, `U.draft`, `U.digits` in `labs/fanar.py`. Removed: lab `D1_4_score_and_choose` and its references; slides `national-scale`, `evidence-for-likelihood`, `register`, `check-mapping`.
- Re-aimed: Day 1 session 3 is now "Risk lists, techniques and a test budget". It takes the trials and budget slides (`ten-trials`, `budget`, checkpoint `check-what-first`) and one slide that recalls the national scale from AE-207 (`scores-recalled`); the OWASP slide is marked as a recall. Lab 1.3 is now "Ten threats, mapped, and a budget" (five steps); its references `d1_3_separate` and `d1_3_plan` replace `d1_4_*`.
- Added: Day 3 session 3 `prompt-not-secret` (A-24 prints the key in 3 of 10 trials) and `rules-in-code` (each rule of the prompt and the code that enforces it).
- Added: Day 4 session 2 `generated-query` and `least-privilege-query`; lab 4.2 has a new step "Allow-list a generated query" (read-only connection, SQLite authorizer, a view bound to the caller) and its steps are rebalanced to 6, 6, 4, 5, 4 minutes; `reference_build.authorise_query`; reference `d4_2_queries`.
- Changed: the action log of the kit records the request id, the acting agent and the model version of each call (`mukhallis.py`); slide `action-log` and lab 4.4 step 1 show the attribution of each call.
- Changed: outcomes LO2 (training-data attacks) and LO5 (allow-listed execution of model-generated queries); session outcomes of Day 1 sessions 3 and 4, Day 3 session 3, Day 4 sessions 2 and 4; description and case summary; sources (BadNets, training-data extraction, membership inference, SQLite authorizer).
- Added: 20 exam-style practice questions (`q-lo1-05` to `q-lo6-07`), two of them "choose TWO"; `q-lo1-04` now belongs to Day 1 session 3.
- Trimmed: on-slide text of Day 1 and Day 4 to keep each day within its word budget.

## 2027.2.0 (2026-11-24)

- Added: signs of model extraction in a service log, and the monitoring and rate controls that answer them, on three new slides in Day 4 session 4: `extraction-log`, `extraction-signs`, `extraction-controls`. The figures are synthetic and computed by `labs/_tools/extraction_signs.py`.
- Added: a second stretch to lab 4.4 that reads one synthetic day of the importer portal's chapter-suggestion log (`labs/data/service_log.jsonl`, written by `prepare_data.py`), with its solution, check and an entry in the answer key; `U.service_signs` in `labs/fanar.py`.
- Added: one practice question on reading the signs of copying in a service log (`q-lo6-05`).
- Tightened: `action-log` and `gate` (day 4).
