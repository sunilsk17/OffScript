"""The loop, with listeners that make mistakes."""

from offscript import evals


def test_it_counts_real_faults_and_false_alarms_apart():
    rows = [{"ears": "perfect", "planted": 1, "found": 1, "false": 0, "false_top": 0, "clips": 9}, {"ears": "perfect", "planted": 0, "found": 0, "false": 2, "false_top": 1, "clips": 5}]
    assert evals.summary(rows) == {"perfect": {"runs": 2, "planted": 1, "found": 1, "false": 2, "false_top": 1, "clips": 14}}


def test_a_fault_is_found_although_the_listener_slips():
    hidden = evals.CASES.index((evals.Limits, ("code", "deaf")))
    for ears in ("perfect", "many mistakes"):
        got = evals.one((hidden, ears, 22))
        assert (got["planted"], got["found"], got["false_top"]) == (1, 1, 0)


def test_every_kind_of_fault_meets_every_kind_of_listener():
    assert len(evals.jobs(2)) == len(evals.CASES) * len(evals.EARS) * 2
