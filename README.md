# CohortCraft

Cohort definition and attrition analysis over synthetic healthcare-style event records. It applies demographic and clinical filters plus index-event, lookback, and follow-up windows, produces a step-by-step attrition table, and enforces a privacy guardrail: small cohorts are suppressed instead of reported.

## What it does

- **Cohort building** — filters a patient list by minimum and maximum age, sex, and condition, then anchors each remaining patient on an index event (the first event of a chosen type, or the earliest event).
- **Lookback and follow-up windows** — a patient only qualifies if they have at least one event inside the lookback window before the index date and, when configured, at least one event inside the follow-up window after it.
- **Attrition table** — every filter step records the surviving count in order (all patients, age, sex, condition, index and windows), so it is always clear where a cohort shrank and why.
- **Small-cell suppression** — cohorts below the minimum cell size of 11 are never reported. The report marks itself suppressed, gives the reason, and masks any attrition count below 11 as `<11`, so small counts are never printed.
- **Outcome rate** — computes the share of cohort patients who have at least one event of a given outcome type after their index event.

## Tech stack

- Python 3, standard library only (`datetime`). No dependencies, no build step.

## How to run it

The module is a library. Feed it patient records shaped as `{id, age, sex, conditions: [...], events: [{date, type, code}]}`:

```python
from cohortcraft import CohortBuilder

builder = CohortBuilder(patients)
report = builder.report({
    "min_age": 40, "condition": "diabetes",
    "index_event_type": "diagnosis",
    "lookback_days": 365, "followup_days": 180,
})
# {"suppressed": False, "cohort_size": ..., "attrition": [...], "cohort": [...]}
```

## Tests

```bash
python3 -m unittest discover -s tests
```

8 tests, all passing. They cover attrition step ordering, exact cohort size, suppression below the minimum cell size, lookback and follow-up window behavior, the outcome rate, and the age filter.

## Limitations

- All data is synthetic. There is no real claims or EHR data and no connector to any external system.
- No statistical modeling; the module counts and filters only.
- Single process, in memory; no persistence or service layer.
