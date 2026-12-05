import math

import numpy as np
import pytest

from bondsentry.curves.discounting import RateUnit
from bondsentry.curves.nss import nss_spot_rate
from bondsentry.synthetic import SYNTHETIC_NSS_PARAMETERS


def synthetic_parameters() -> dict[str, float]:
    return {key: value for key, value in SYNTHETIC_NSS_PARAMETERS.items() if key != "is_synthetic"}


def test_zero_maturity_is_beta0_plus_beta1() -> None:
    result = nss_spot_rate(0.0, **synthetic_parameters())
    assert result == pytest.approx(0.06)


def test_positive_maturities_are_finite_and_keep_rate_units() -> None:
    result = nss_spot_rate([0.25, 1.0, 5.0], **synthetic_parameters())
    assert np.all(np.isfinite(result))
    assert np.all(np.abs(result) < 1.0)  # synthetic decimal-rate parameters in, decimal rates out


def test_explicit_nss_rate_unit_conversion() -> None:
    decimal = nss_spot_rate(1.0, **synthetic_parameters())
    percent = nss_spot_rate(1.0, **synthetic_parameters(), parameter_unit=RateUnit.DECIMAL, output_unit=RateUnit.PERCENT)
    assert percent == pytest.approx(decimal * 100)


@pytest.mark.parametrize("tau1,tau2", [(0, 1), (-1, 1), (1, 0)])
def test_invalid_tau_rejected(tau1: float, tau2: float) -> None:
    parameters = dict(synthetic_parameters(), tau1=tau1, tau2=tau2)
    with pytest.raises(ValueError, match="positive"):
        nss_spot_rate(1.0, **parameters)


@pytest.mark.parametrize("bad", [math.nan, math.inf, -math.inf])
def test_non_finite_values_rejected(bad: float) -> None:
    with pytest.raises(ValueError):
        nss_spot_rate(bad, **synthetic_parameters())
    with pytest.raises(ValueError):
        nss_spot_rate(1.0, **dict(synthetic_parameters(), beta0=bad))
