import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from cohortcraft import CohortBuilder, outcome_rate, MIN_CELL

def mk(i, age, sex, conds, events):
    return {"id": f"P{i}", "age": age, "sex": sex, "conditions": conds,
            "events": [{"date": d, "type": t, "code": "X"} for d, t in events]}

PATIENTS = []
for i in range(15):
    PATIENTS.append(mk(i, 50 + (i % 5), "F", ["diabetes"],
        [("2026-01-01", "diagnosis"), ("2026-03-01", "lab"), ("2026-06-01", "visit")]))
for i in range(15, 20):
    PATIENTS.append(mk(i, 30, "M", ["asthma"], [("2026-01-01", "diagnosis")]))
PATIENTS.append(mk(99, 70, "F", ["diabetes"], [("2026-01-01", "visit")]))

CRIT = {"min_age": 45, "sex": "F", "condition": "diabetes",
        "index_event_type": "diagnosis", "lookback_days": None, "followup_days": 200}

class T(unittest.TestCase):
    def setUp(self): self.b = CohortBuilder(PATIENTS)
    def test_attrition_steps_ordered(self):
        _, steps = self.b.apply(CRIT)
        self.assertEqual(steps[0], ("all_patients", 21))
        self.assertEqual(steps[-1][0], "index_and_windows")
    def test_cohort_exact_size(self):
        cohort, _ = self.b.apply(CRIT)
        self.assertEqual(len(cohort), 15)
    def test_report_not_suppressed_at_or_above_min(self):
        r = self.b.report(CRIT)
        self.assertFalse(r["suppressed"]); self.assertEqual(r["cohort_size"], 15)
    def test_small_cohort_suppressed(self):
        r = self.b.report({"min_age": 65, "condition": "diabetes", "index_event_type": "visit"})
        self.assertTrue(r["suppressed"])
        self.assertTrue(all(n == "<11" or n >= MIN_CELL for _, n in r["attrition"]))
    def test_lookback_excludes_no_prior_events(self):
        c = dict(CRIT); c["lookback_days"] = 90
        cohort, _ = self.b.apply(c)
        self.assertEqual(len(cohort), 0)  # index event is the first event for these patients
    def test_followup_window(self):
        c = dict(CRIT); c["followup_days"] = 30
        cohort, _ = self.b.apply(c)
        self.assertEqual(len(cohort), 0)  # next event is ~59 days out
    def test_outcome_rate(self):
        cohort, _ = self.b.apply(CRIT)
        by_id = {p["id"]: p for p in PATIENTS}
        members = [by_id[c["patient_id"]] for c in cohort]
        self.assertEqual(outcome_rate(members, "lab"), 1.0)
        self.assertEqual(outcome_rate(members, "surgery"), 0.0)
    def test_age_filter(self):
        cohort, _ = self.b.apply({"min_age": 60, "index_event_type": "diagnosis"})
        self.assertTrue(all(by_id_age(cohort)))
def by_id_age(cohort):
    ages = {p["id"]: p["age"] for p in PATIENTS}
    return [ages[c["patient_id"]] >= 60 for c in cohort]
if __name__ == "__main__": unittest.main()
