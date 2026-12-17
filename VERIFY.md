# Reading recovery evidence

```mermaid
flowchart TD
  A["Research observations"] --> B["Group by action and failure class"]
  B["Group by action and failure class"] --> C["Count recovered and failed outcomes"]
  C["Count recovered and failed outcomes"] --> D["Estimate recovery rate and Wilson interval"]
```

[backend/app/services/evaluation/runner.py](backend/app/services/evaluation/runner.py) · [backend/app/services/revenue/statistics.py](backend/app/services/revenue/statistics.py) · [backend/tests/evaluation/test_outcome_confidence.py](backend/tests/evaluation/test_outcome_confidence.py)

EvaluationRunner._measure_action_outcomes excludes unknown results from the verified denominator. A cell with one recovery, one failure and one unknown has three executions but a measured rate of 1/2. Sample confidence scales with the verified count. The Wilson interval expresses uncertainty around the rate.

## Reproduce the check

Run from the repository root after installing the project dependencies.

```sh
cd backend
python -m pytest -q tests/agent tests/evaluation/test_outcome_confidence.py tests/test_export.py tests/policy tests/invariants tests/security
```

300 checks passed with Python 3.12 and SQLAlchemy 2.0.52. These are selected backend tests. Simulated recoveries do not establish a merchant revenue gain.
