import sys
sys.path.append("src")
from health_score import calculate_health_score


def test_score_stays_between_0_and_100():
    best_score = calculate_health_score(0, 1, 5000)
    worst_score = calculate_health_score(500, 0, 0)
    assert 0 <= worst_score <= 100
    assert 0 <= best_score <= 100