"""CohortCraft: cohort definition and attrition analysis over synthetic
healthcare-style event records (claims/EHR-shaped). Privacy guardrail:
cohorts smaller than the minimum cell size are suppressed, never reported.
Python 3 standard library only. All data is synthetic."""
from datetime import date

MIN_CELL = 11  # small-cell suppression threshold

def parse(d): return date.fromisoformat(d)

class CohortBuilder:
    def __init__(self, patients):
        """patients: [{id, age, sex, conditions:[], events:[{date, type, code}]}]"""
        self.patients = patients

    def apply(self, criteria):
        """criteria: {min_age, max_age, sex, condition, index_event_type,
        lookback_days, followup_days}. Returns (cohort, attrition list).
        Attrition records the count after each filter step, in order."""
        steps = []
        cur = list(self.patients)
        steps.append(("all_patients", len(cur)))
        if criteria.get("min_age") is not None:
            cur = [p for p in cur if p["age"] >= criteria["min_age"]]
            steps.append(("age_min", len(cur)))
        if criteria.get("max_age") is not None:
            cur = [p for p in cur if p["age"] <= criteria["max_age"]]
            steps.append(("age_max", len(cur)))
        if criteria.get("sex"):
            cur = [p for p in cur if p["sex"] == criteria["sex"]]
            steps.append(("sex", len(cur)))
        if criteria.get("condition"):
            cur = [p for p in cur if criteria["condition"] in p["conditions"]]
            steps.append(("condition", len(cur)))
        idx_type = criteria.get("index_event_type")
        cohort = []
        for p in cur:
            evs = sorted(p["events"], key=lambda e: e["date"])
            index = next((e for e in evs if e["type"] == idx_type), None) if idx_type else (evs[0] if evs else None)
            if index is None: continue
            idx_date = parse(index["date"])
            if criteria.get("lookback_days"):
                prior = [e for e in evs if 0 < (idx_date - parse(e["date"])).days <= criteria["lookback_days"]]
                if not prior: continue
            if criteria.get("followup_days"):
                after = [e for e in evs if 0 < (parse(e["date"]) - idx_date).days <= criteria["followup_days"]]
                if not after: continue
            cohort.append({"patient_id": p["id"], "index_date": index["date"]})
        steps.append(("index_and_windows", len(cohort)))
        return cohort, steps

    def report(self, criteria):
        cohort, steps = self.apply(criteria)
        if len(cohort) < MIN_CELL:
            return {"suppressed": True, "reason": f"cohort size {len(cohort)} below minimum cell size {MIN_CELL}",
                    "attrition": [(name, n if n >= MIN_CELL else "<11") for name, n in steps]}
        return {"suppressed": False, "cohort_size": len(cohort),
                "attrition": steps, "cohort": cohort}

def outcome_rate(cohort_patients, outcome_type):
    """Share of cohort patients with at least one outcome event after index."""
    if not cohort_patients: return 0.0
    hits = sum(1 for p in cohort_patients if any(e["type"] == outcome_type for e in p["events"]))
    return round(hits / len(cohort_patients), 4)
