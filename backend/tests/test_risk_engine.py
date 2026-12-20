"""
Tests for the Mirage ML risk engine.

Run from the backend folder:
    pip install -r requirements-dev.txt
    pytest -q
"""
import numpy as np
import pytest

from app.ml import risk_engine as re_mod
from app.ml.risk_engine import FEATURE_NAMES, RiskEngine

CALM_USER = {
    "avg_transaction_amount": 60, "max_transaction_amount": 150,
    "total_transactions_7d": 10, "total_transactions_30d": 40,
    "peak_activity_hour": 14, "late_night_transaction_ratio": 0.02, "weekend_activity_ratio": 0.2,
    "gambling_ratio": 0.0, "crypto_ratio": 0.05, "transaction_velocity": 0.5, "amount_variance": 400,
    "burst_frequency": 0, "consecutive_escalation_count": 0,
    "feature_vector": {"high_value_ratio": 0.05, "category_diversity": 5},
}

GAMBLER_AT_NIGHT = {
    "avg_transaction_amount": 900, "max_transaction_amount": 6000,
    "total_transactions_7d": 60, "total_transactions_30d": 220,
    "peak_activity_hour": 2, "late_night_transaction_ratio": 0.6, "weekend_activity_ratio": 0.6,
    "gambling_ratio": 0.55, "crypto_ratio": 0.5, "transaction_velocity": 7, "amount_variance": 1_500_000,
    "burst_frequency": 10, "consecutive_escalation_count": 6,
    "feature_vector": {"high_value_ratio": 0.5, "category_diversity": 2},
}


@pytest.fixture(scope="module")
def engine(tmp_path_factory):
    # Train fresh models in a temp folder so the test never picks up stale saved models.
    RiskEngine.MODEL_PATH = str(tmp_path_factory.mktemp("models"))
    return RiskEngine()


def test_anomaly_score_is_not_stuck_at_one(engine):
    """Regression test: the old formula clipped every user's anomaly score to 1.0."""
    X, y = engine._generate_synthetic_training_data()
    scores = np.array([
        1 / (1 + np.exp(re_mod.ANOMALY_STEEPNESS * d))
        for d in engine.isolation_forest.decision_function(engine.scaler.transform(X))
    ])
    assert (scores < 0.99).mean() > 0.9
    assert scores[y == 0].mean() < 0.3, "normal users should look normal"
    assert scores[y == 1].mean() > 0.6, "risky users should look anomalous"


def test_calm_user_is_low_risk(engine):
    r = engine.compute_risk_scores(CALM_USER)
    assert r["anomaly_score"] < 0.5
    assert r["manipulation_probability"] < 0.2
    assert r["risk_level"] == "low"


def test_night_gambler_is_high_risk(engine):
    r = engine.compute_risk_scores(GAMBLER_AT_NIGHT)
    assert r["anomaly_score"] > 0.5
    assert r["manipulation_probability"] > 0.8
    assert r["risk_level"] in ("high", "critical")
    assert r["overall_score"] > engine.compute_risk_scores(CALM_USER)["overall_score"]


def test_all_scores_are_between_0_and_1(engine):
    for user in (CALM_USER, GAMBLER_AT_NIGHT, {}):
        r = engine.compute_risk_scores(user)
        for k in ("overall_score", "behavioral_risk", "manipulation_probability", "impulsiveness_score",
                  "anomaly_score", "scam_susceptibility", "gambling_risk"):
            assert 0.0 <= r[k] <= 1.0, f"{k}={r[k]}"


def test_uses_xgboost_and_per_user_shap(engine):
    """The resume says XGBoost + SHAP: make sure that's what actually runs."""
    xgb = pytest.importorskip("xgboost")
    assert isinstance(engine.xgb_model, xgb.XGBClassifier)
    calm = engine.compute_risk_scores(CALM_USER)["shap_values"]
    risky = engine.compute_risk_scores(GAMBLER_AT_NIGHT)["shap_values"]
    assert set(calm) == set(FEATURE_NAMES)
    assert calm != risky, "SHAP values must be specific to each user, not global importances"
    assert sum(risky.values()) > sum(calm.values()), "risky user's features should push risk up overall"
