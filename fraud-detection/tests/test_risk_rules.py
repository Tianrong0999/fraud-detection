from risk_rules import label_risk, score_transaction


def _baseline_tx():
    """A transaction with every signal at its safest value."""
    return {
        "device_risk_score": 0,
        "is_international": 0,
        "amount_usd": 10,
        "velocity_24h": 0,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


def test_label_risk_boundaries():
    assert label_risk(29) == "low"
    assert label_risk(30) == "medium"
    assert label_risk(59) == "medium"
    assert label_risk(60) == "high"


def test_safest_transaction_scores_zero():
    assert score_transaction(_baseline_tx()) == 0


def test_score_never_exceeds_100():
    worst_tx = {
        "device_risk_score": 100,
        "is_international": 1,
        "amount_usd": 5000,
        "velocity_24h": 20,
        "failed_logins_24h": 10,
        "prior_chargebacks": 5,
    }
    assert score_transaction(worst_tx) == 100


def test_large_amount_adds_risk():
    tx = {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 1200,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }
    assert score_transaction(tx) >= 25


def test_mid_amount_adds_less_risk_than_large_amount():
    mid_tx = _baseline_tx()
    mid_tx["amount_usd"] = 600
    large_tx = _baseline_tx()
    large_tx["amount_usd"] = 1200
    assert 0 < score_transaction(mid_tx) < score_transaction(large_tx)


def test_amount_below_threshold_adds_no_risk():
    tx = _baseline_tx()
    tx["amount_usd"] = 499
    assert score_transaction(tx) == 0


def test_high_device_risk_score_increases_risk():
    low_risk = score_transaction(_baseline_tx())
    high_risk_tx = _baseline_tx()
    high_risk_tx["device_risk_score"] = 80
    assert score_transaction(high_risk_tx) > low_risk


def test_device_risk_score_tiers_are_ordered():
    safe_tx = _baseline_tx()
    safe_tx["device_risk_score"] = 39
    medium_tx = _baseline_tx()
    medium_tx["device_risk_score"] = 40
    high_tx = _baseline_tx()
    high_tx["device_risk_score"] = 70
    assert score_transaction(safe_tx) == 0
    assert 0 < score_transaction(medium_tx) < score_transaction(high_tx)


def test_international_transaction_increases_risk():
    domestic = score_transaction(_baseline_tx())
    international_tx = _baseline_tx()
    international_tx["is_international"] = 1
    assert score_transaction(international_tx) > domestic


def test_high_velocity_increases_risk():
    low_velocity = score_transaction(_baseline_tx())
    high_velocity_tx = _baseline_tx()
    high_velocity_tx["velocity_24h"] = 7
    assert score_transaction(high_velocity_tx) > low_velocity


def test_velocity_tiers_are_ordered():
    safe_tx = _baseline_tx()
    safe_tx["velocity_24h"] = 2
    medium_tx = _baseline_tx()
    medium_tx["velocity_24h"] = 3
    high_tx = _baseline_tx()
    high_tx["velocity_24h"] = 6
    assert score_transaction(safe_tx) == 0
    assert 0 < score_transaction(medium_tx) < score_transaction(high_tx)


def test_failed_logins_increase_risk():
    no_failures = score_transaction(_baseline_tx())
    many_failures_tx = _baseline_tx()
    many_failures_tx["failed_logins_24h"] = 5
    assert score_transaction(many_failures_tx) > no_failures


def test_failed_logins_tiers_are_ordered():
    safe_tx = _baseline_tx()
    safe_tx["failed_logins_24h"] = 1
    medium_tx = _baseline_tx()
    medium_tx["failed_logins_24h"] = 2
    high_tx = _baseline_tx()
    high_tx["failed_logins_24h"] = 5
    assert score_transaction(safe_tx) == 0
    assert 0 < score_transaction(medium_tx) < score_transaction(high_tx)


def test_prior_chargebacks_increase_risk():
    no_history = score_transaction(_baseline_tx())
    repeat_offender_tx = _baseline_tx()
    repeat_offender_tx["prior_chargebacks"] = 2
    assert score_transaction(repeat_offender_tx) > no_history


def test_prior_chargebacks_tiers_are_ordered():
    none_tx = _baseline_tx()
    one_tx = _baseline_tx()
    one_tx["prior_chargebacks"] = 1
    two_tx = _baseline_tx()
    two_tx["prior_chargebacks"] = 2
    assert score_transaction(none_tx) == 0
    assert 0 < score_transaction(one_tx) < score_transaction(two_tx)


def test_known_fraud_pattern_scores_high():
    """Mirrors transaction 50003 in data/transactions.csv, a confirmed chargeback."""
    known_fraud_tx = {
        "device_risk_score": 81,
        "is_international": 1,
        "amount_usd": 1250.0,
        "velocity_24h": 6,
        "failed_logins_24h": 5,
        "prior_chargebacks": 0,
    }
    score = score_transaction(known_fraud_tx)
    assert label_risk(score) == "high"
