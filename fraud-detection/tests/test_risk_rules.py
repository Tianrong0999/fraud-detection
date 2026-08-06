from risk_rules import label_risk, score_transaction


def test_label_risk_thresholds():
    assert label_risk(10) == "low"
    assert label_risk(35) == "medium"
    assert label_risk(75) == "high"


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


def _baseline_tx():
    return {
        "device_risk_score": 10,
        "is_international": 0,
        "amount_usd": 10,
        "velocity_24h": 1,
        "failed_logins_24h": 0,
        "prior_chargebacks": 0,
    }


def test_high_device_risk_score_increases_risk():
    low_risk = score_transaction(_baseline_tx())
    high_risk_tx = _baseline_tx()
    high_risk_tx["device_risk_score"] = 80
    assert score_transaction(high_risk_tx) > low_risk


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


def test_prior_chargebacks_increase_risk():
    no_history = score_transaction(_baseline_tx())
    repeat_offender_tx = _baseline_tx()
    repeat_offender_tx["prior_chargebacks"] = 2
    assert score_transaction(repeat_offender_tx) > no_history
