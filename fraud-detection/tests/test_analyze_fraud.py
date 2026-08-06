import pandas as pd

from analyze_fraud import summarize_results


def test_summarize_results_computes_chargeback_rate_per_label():
    scored = pd.DataFrame(
        {
            "transaction_id": [1, 2, 3, 4],
            "risk_label": ["high", "high", "low", "low"],
            "amount_usd": [100.0, 200.0, 10.0, 20.0],
        }
    )
    chargebacks = pd.DataFrame({"transaction_id": [1]})

    summary = summarize_results(scored, chargebacks).set_index("risk_label")

    assert summary.loc["high", "transactions"] == 2
    assert summary.loc["high", "chargebacks"] == 1
    assert summary.loc["high", "chargeback_rate"] == 0.5
    assert summary.loc["low", "chargebacks"] == 0
    assert summary.loc["low", "chargeback_rate"] == 0.0


def test_summarize_results_totals_and_averages_amount():
    scored = pd.DataFrame(
        {
            "transaction_id": [1, 2],
            "risk_label": ["medium", "medium"],
            "amount_usd": [100.0, 300.0],
        }
    )
    chargebacks = pd.DataFrame({"transaction_id": []})

    summary = summarize_results(scored, chargebacks).set_index("risk_label")

    assert summary.loc["medium", "total_amount_usd"] == 400.0
    assert summary.loc["medium", "avg_amount_usd"] == 200.0
