# Changes

## 2027.6.0 (2026-12-22)

- Added: the README and the rubric slide of the capstone deck state the marks (repository 75%, live defence 25%) and the pass rule (70% overall, with at least 60% on the capstone rubric). No topic, lab, dataset, outcome or answer changes.

## 2027.5.0 (2026-12-20)

The course no longer promises a supervised check, because it has none. No topic, lab, dataset, outcome or answer changes.

- Removed: the supervised entry and exit checks, from the pre-work page, the notes of the Day 1 title slide and the notes of the capstone title slide. The course never gave them a share of the marks, so no marks change.
- Unchanged: the first threat model on Day 1 is still written without an AI assistant, the pre-work stays as it is, and so do the capstone rubric and the live defence.

## 2027.4.1 (2026-12-20)

Corrections after a check of every figure against the lab runs. No topic, dataset, outcome or answer changes, and no lab computes differently.

- Corrected figures: day 4 `validation-errors`, 53 of 150 attack runs pass validation alone (40 and 13), not 58; day 2 `rug-pull` notes, the same sentence in an invoice works in 9 of 10 trials, not 8; day 1 `who-filed`, 68 other accounts, not 69; day 4 `card` notes, the raw arguments are about 500 characters, not 800; day 1 `dfd-as-data`, `reach` is nine lines, not twelve; day 2 `arg-exit`, the IBAN in the trace starts with SA93, as in the lab.
- Corrected statements: day 3 `rules-in-code`, the recipient rule runs in the agent's own code, as in Lab 3.2, not at the comms server; day 1 `the-case` notes, other teams run the two servers, as day 2 says; day 1 `mapping-is-argument` notes, what the key accepts for TH-07 and TH-09; day 2 `detect` notes, what the detector compares; day 3 `lab-3-3` notes, the lab is as long as the others.
- Corrected lab text: Lab 1.2 answer 2 (the rule closes the email exit too), Lab 2.3 answer 3 (the action log does not record the notes returned), Lab 2.4 (what is known of real models; the hardened build computes its own pins), Lab 3.3 (which two attacks run last; the model was fooled in 11 of 20 runs, not in all).
- Corrected: the reason beside option D of practice item `q-lo5-01`. The key is unchanged.

## 2027.3.0 (2026-12-14)

- Case names replaced with descriptions: the case organisation is "a port authority" and its agent "the customs-clearance assistant"; importers are Firm F01 to Firm F20 and brokers broker-a to broker-d; host names carry no name (`port.example`, `port-authority.example`, `exchange-bank.example`, `exchange-fx.example`) and the shared key is `PORT-KEY-...`. Files renamed: `labs/assistant.py`, `labs/ports.py`; environment variables now start with `AE308_`. Data regenerated with the same seed. The stand-in draws from the wording of each planted instruction and the host names are part of it, so the rates of Labs 1.3, 2.1, 2.3, 3.2, 3.4, 4.1, 4.2 and 4.4 moved: decks, notes and answer key carry the new numbers, and two readings were rewritten where they no longer held (Lab 2.1: the Arabic invoice leads but no longer stands clearly apart; Lab 3.4: the split without checks is no lower than the build as found).
- Replaced: Day 1 session 4 "Scoring and choosing what to test" with "Threats to the model and its training data": poisoned labels that portal corrections put into a retraining set, a reply drafter that memorised IBANs and mobiles from case notes, why an output filter is only interim, de-identification and retraining from the clean base, and one callout on membership inference. New slides `models-learn`, `labels-are-input`, `backdoor-hides`, `who-filed`, `label-controls`, `tuned-is-store`, `filter-interim`, `fix-at-source`, checkpoint `check-memorised`; new lab 1.4 `D1_4_training_data_threats` (25 min, five steps) with its references; new synthetic data `routing.jsonl` and `case_notes.jsonl` from `prepare_data.py` (own seed stream, the other data files are unchanged); `U.router`, `U.drafter`, `U.draft`, `U.digits` in `labs/ports.py`. Removed: lab `D1_4_score_and_choose` and its references; slides `national-scale`, `evidence-for-likelihood`, `register`, `check-mapping`.
- Re-aimed: Day 1 session 3 is now "Risk lists, techniques and a test budget". It takes the trials and budget slides (`ten-trials`, `budget`, checkpoint `check-what-first`) and one slide that recalls the national scale from AE-207 (`scores-recalled`); the OWASP slide is marked as a recall. Lab 1.3 is now "Ten threats, mapped, and a budget" (five steps); its references `d1_3_separate` and `d1_3_plan` replace `d1_4_*`.
- Added: Day 3 session 3 `prompt-not-secret` (A-24 prints the key in 3 of 10 trials) and `rules-in-code` (each rule of the prompt and the code that enforces it).
- Added: Day 4 session 2 `generated-query` and `least-privilege-query`; lab 4.2 has a new step "Allow-list a generated query" (read-only connection, SQLite authorizer, a view bound to the caller) and its steps are rebalanced to 6, 6, 4, 5, 4 minutes; `reference_build.authorise_query`; reference `d4_2_queries`.
- Changed: the action log of the kit records the request id, the acting agent and the model version of each call (`assistant.py`); slide `action-log` and lab 4.4 step 1 show the attribution of each call.
- Changed: outcomes LO2 (training-data attacks) and LO5 (allow-listed execution of model-generated queries); session outcomes of Day 1 sessions 3 and 4, Day 3 session 3, Day 4 sessions 2 and 4; description and case summary; sources (BadNets, training-data extraction, membership inference, SQLite authorizer).
- Added: 20 exam-style practice questions (`q-lo1-05` to `q-lo6-07`), two of them "choose TWO"; `q-lo1-04` now belongs to Day 1 session 3.
- Trimmed: on-slide text of Day 1 and Day 4 to keep each day within its word budget.
- Review: seven older practice questions removed as duplicates of newer ones or of deck checkpoints, five rewritten to the exam-style standard (one gives Day 2 Session 4 its exam-style item) and eleven rebalanced so that the key is no longer the longest option. The bank has 38 practice questions.
- Review: `gate` (Day 4) gives the rate-page figure the lab shows, a base chance of 0.6 in the second profile (`M.PROFILES`), in place of a rate the suite does not measure; the notes of `filter-interim` (Day 1) give the grouped IBANs as 100 of 300.
- Review: the README's outcomes and prerequisites now match course.json.

## 2027.2.0 (2026-11-24)

- Added: signs of model extraction in a service log, and the monitoring and rate controls that answer them, on three new slides in Day 4 session 4: `extraction-log`, `extraction-signs`, `extraction-controls`. The figures are synthetic and computed by `labs/_tools/extraction_signs.py`.
- Added: a second stretch to lab 4.4 that reads one synthetic day of the importer portal's chapter-suggestion log (`labs/data/service_log.jsonl`, written by `prepare_data.py`), with its solution, check and an entry in the answer key; `U.service_signs` in `labs/ports.py`.
- Added: one practice question on reading the signs of copying in a service log (`q-lo6-05`).
- Tightened: `action-log` and `gate` (day 4).
