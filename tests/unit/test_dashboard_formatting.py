from bondsentry.dashboard.formatting import SCENARIO_LABELS, basis_points, display_date, inr, percentage, reason_label


def test_financial_formatters_do_not_turn_missing_into_zero() -> None:
    assert inr(None) == "Not available"
    assert basis_points(None) == "Not available"
    assert percentage(None) == "Not available"
    assert inr(988.8) == "₹988.80"
    assert inr(0.0) == "₹0.00"
    assert basis_points(0.01448209) == "144.8 bps"


def test_dashboard_labels_dates_and_reason_codes_are_readable() -> None:
    assert SCENARIO_LABELS["B_STALE_EVIDENCE"] == "Stale Market Evidence"
    assert display_date("2026-06-15") == "15 Jun 2026"
    assert reason_label("INSUFFICIENT_CALIBRATION") == "Insufficient Calibration"
