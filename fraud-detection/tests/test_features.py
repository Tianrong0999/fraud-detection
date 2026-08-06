import pandas as pd

from features import build_model_frame


def _accounts():
    return pd.DataFrame(
        {
            "account_id": [1],
            "prior_chargebacks": [0],
        }
    )


def _transactions(amount_usd, failed_logins_24h):
    n = len(amount_usd)
    return pd.DataFrame(
        {
            "transaction_id": range(1, n + 1),
            "account_id": [1] * n,
            "amount_usd": amount_usd,
            "failed_logins_24h": failed_logins_24h,
        }
    )


def test_is_large_amount_flag_boundary():
    below = build_model_frame(_transactions([999.99], [0]), _accounts())
    at_threshold = build_model_frame(_transactions([1000.0], [0]), _accounts())
    assert below["is_large_amount"].iloc[0] == 0
    assert at_threshold["is_large_amount"].iloc[0] == 1


def test_login_pressure_bins():
    df = build_model_frame(_transactions([10, 10, 10, 10], [0, 1, 2, 3]), _accounts())
    assert list(df["login_pressure"]) == ["none", "low", "low", "high"]
