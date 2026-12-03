# CohortCraft
Cohort definition and attrition analysis over synthetic healthcare-style event records (Python 3, stdlib only). Applies age/sex/condition filters plus index-event, lookback and follow-up windows, produces a step-by-step attrition table, and enforces a privacy guardrail: cohorts below the minimum cell size (11) are suppressed and small counts are never printed.
Run: `python3 -m unittest discover -s tests` — 8 tests.
Honest limits: all data is synthetic; no real claims/EHR data, no statistical modeling, single-process.
