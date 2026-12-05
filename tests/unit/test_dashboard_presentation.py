from bondsentry.dashboard.presentation import TABLE_DISPLAY_OPTIONS, interval_details, metric_rows, target_details


def test_target_details_omit_missing_contractual_terms() -> None:
    details = dict(target_details({"target_isin": "IN0000000999", "target_instrument": {"coupon_rate": None, "face_value": 1000.0, "valuation_date": "2026-06-15"}}, {}))
    assert details["Synthetic target ID"] == "IN0000000999"
    assert details["Face value (INR)"] == "₹1,000.00"
    assert "Coupon rate" not in details


def test_interval_details_use_current_valuation_decimal_spread_in_basis_points() -> None:
    first = {"estimated_spread": 0.01, "spread_interval": {"valid": True, "lower": 0.009, "upper": 0.011}}
    second = {"estimated_spread": 0.02, "spread_interval": {"valid": True, "lower": 0.019, "upper": 0.021}}
    assert dict(interval_details(first, "spread"))["Central estimate"] == "100.0 bps"
    assert dict(interval_details(second, "spread"))["Central estimate"] == "200.0 bps"


def test_missing_or_abstained_intervals_do_not_render_labels() -> None:
    assert interval_details({"fair_value": None, "price_interval": None}, "price") == []


def test_dashboard_metric_tables_use_rows_and_hide_indexes() -> None:
    assert metric_rows({"Effective peer count": 2.5}) == [{"Metric": "Effective peer count", "Value": "2.5"}]
    assert TABLE_DISPLAY_OPTIONS == {"hide_index": True}
