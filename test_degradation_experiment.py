"""
Regression tests for degradation_experiment.py.

The published version of this experiment rounded the number of kept columns
per lineage step, which silently dropped nothing at completeness 0.9 and 0.95
(https://github.com/Perseus-Computing-LLC/kibisis/issues/67). These tests fail
if a completeness level below 1.0 stops degrading the lineage, or if complete
lineage ever leaks.

Run with: python -m pytest test_degradation_experiment.py
"""

import pytest

from degradation_experiment import (
    N_SEEDS,
    run_synthetic_degraded,
    run_tpch_degraded,
)

RUNNERS = [
    pytest.param(run_synthetic_degraded, id="synthetic"),
    pytest.param(run_tpch_degraded, id="tpch"),
]


@pytest.mark.parametrize("run", RUNNERS)
@pytest.mark.parametrize("completeness", [0.9, 0.95])
def test_high_completeness_still_drops_columns(run, completeness):
    results = [run(completeness, seed) for seed in range(N_SEEDS)]
    kept = sum(r["columns_kept"] for r in results)
    total = sum(r["columns_total"] for r in results)

    assert kept < total, f"completeness={completeness} dropped no columns"
    # Thousands of independent draws, so the observed fraction must be close.
    assert kept / total == pytest.approx(completeness, abs=0.01)


@pytest.mark.parametrize("run", RUNNERS)
def test_complete_lineage_never_leaks(run):
    for seed in range(N_SEEDS):
        result = run(1.0, seed)
        assert result["columns_kept"] == result["columns_total"]
        assert result["leaked"] == 0, f"seed {seed} leaked with complete lineage"
        assert result["leak_rate"] == 0.0
