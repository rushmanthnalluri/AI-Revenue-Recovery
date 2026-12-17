"""Exercise nonempty evidence cells without a payment gateway."""
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from app.ports import ActionType
from app.services.evaluation.runner import EvaluationRunner, FULL_CONFIDENCE_SAMPLE


@pytest.mark.parametrize("statuses, verified", [
    (["UNKNOWN"], 0),
    (["RECOVERED", "FAILED", "UNKNOWN"], 2),
    (["RECOVERED"] * (FULL_CONFIDENCE_SAMPLE + 1), FULL_CONFIDENCE_SAMPLE + 1),
])
def test_sample_confidence_counts_only_verified_outcomes(statuses, verified):
    rows = [
        SimpleNamespace(action_id=i, observed_status=SimpleNamespace(value=status))
        for i, status in enumerate(statuses)
    ]
    db = Mock()
    actions = [
        SimpleNamespace(id=i, opportunity_id="missing", action_type=ActionType.RETRY_PAYMENT)
        for i in range(len(rows))
    ]
    db.scalars.side_effect = [rows, actions, []]
    cell, = EvaluationRunner._measure_action_outcomes(db)["cells"]
    assert cell["verified_denominator"] == verified
    assert cell["sample_confidence"] == min(1, verified / FULL_CONFIDENCE_SAMPLE)

def test_pending_and_reobserved_interventions_are_counted_once():
    db = Mock()
    rows = [
        SimpleNamespace(action_id=1, observed_status=SimpleNamespace(value=status))
        for status in ("UNKNOWN", "RECOVERED")
    ]
    actions = [
        SimpleNamespace(id=i, opportunity_id="missing", action_type=ActionType.RETRY_PAYMENT)
        for i in (1, 2)
    ]
    db.scalars.side_effect = [rows, actions, []]
    cell, = EvaluationRunner._measure_action_outcomes(db)["cells"]
    assert cell["executed"] == 2
    assert cell["unknown"] == cell["recovered"] == cell["verified_denominator"] == 1
