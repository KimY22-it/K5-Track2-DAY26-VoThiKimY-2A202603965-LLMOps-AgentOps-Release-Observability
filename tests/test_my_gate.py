import pytest

from lab.gate import QUALITY_CHECKS, REQUIRED_METRICS, decide


@pytest.mark.parametrize("side", ["baseline", "candidate"])
@pytest.mark.parametrize("key", REQUIRED_METRICS)
def test_gate_missing_metric_precedes_failure(metrics, policy, side, key):
    pair = {"baseline": metrics(), "candidate": metrics(score=0.1)}
    del pair[side][key]
    result = decide(**pair, policy=policy)
    assert result["decision"] == "INCONCLUSIVE"
    assert any(side in reason and key in reason for reason in result["reasons"])


@pytest.mark.parametrize("change", [
    {"n": 14}, {"judge_coverage": 0.89}, {"score": None},
    {"p95_latency_ms": 0}, {"cost_per_item_usd": -1},
])
def test_gate_invalid_baseline(metrics, policy, change):
    assert decide(metrics(**change), metrics(), policy)["decision"] == "INCONCLUSIVE"


def test_gate_inclusive_limits(metrics, policy):
    cand = metrics(n=15, judge_coverage=0.9, json_valid_rate=0.95, tool_error_rate=0.05,
                   score=0.78, p95_latency_ms=1300, cost_per_item_usd=0.0002)
    assert decide(metrics(), cand, policy)["decision"] == "PASS"


def test_gate_all_failures_reported(metrics, policy):
    cand = metrics(json_valid_rate=0.9, tool_error_rate=0.1, score=0.77,
                   p95_latency_ms=1350, cost_per_item_usd=0.0003)
    result = decide(metrics(), cand, policy)
    assert result["decision"] == "FAIL"
    assert tuple(c["name"] for c in result["checks"] if not c["ok"]) == QUALITY_CHECKS
    assert len(result["reasons"]) == 5
