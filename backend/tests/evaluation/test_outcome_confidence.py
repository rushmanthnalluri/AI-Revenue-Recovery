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
        SimpleNamespace(opportunity_id="missing", action_type=ActionType.RETRY_PAYMENT,
                        observed_status=SimpleNamespace(value=status))
        for status in statuses
    ]
    db = Mock()
    db.scalars.side_effect = [rows, []]  # observations, then no matching opportunities
    cell, = EvaluationRunner._measure_action_outcomes(db)["cells"]
    assert cell["verified_denominator"] == verified
    assert cell["sample_confidence"] == min(1, verified / FULL_CONFIDENCE_SAMPLE)
