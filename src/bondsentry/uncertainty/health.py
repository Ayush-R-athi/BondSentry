from __future__ import annotations

from dataclasses import dataclass
from enum import StrEnum

from .diagnostics import CoverageMetrics


class HealthStatus(StrEnum):
    HEALTHY = "HEALTHY"
    WARNING = "WARNING"
    SEVERE = "SEVERE"


@dataclass(frozen=True)
class EvidenceHealth:
    status: HealthStatus
    reasons: tuple[str, ...]
    peer_age_days: int
    effective_peer_count: float
    dispersion: float
    minimum_similarity: float
    relative_peer_sensitivity: float
    relative_interval_width: float | None


@dataclass(frozen=True)
class RetrospectiveCalibrationHealth:
    status: HealthStatus
    reasons: tuple[str, ...]
    empirical_coverage: float | None
    nominal_coverage: float
    abstention_percentage: float


def inference_health(*, peer_age_days: int, effective_peer_count: float, dispersion: float, minimum_similarity: float, relative_peer_sensitivity: float, relative_interval_width: float | None) -> EvidenceHealth:
    severe, warnings = [], []
    if effective_peer_count <= 0: severe.append("NO_EFFECTIVE_EVIDENCE")
    if relative_interval_width is None: severe.append("MISSING_INTERVAL")
    if relative_peer_sensitivity > 0.15: severe.append("SEVERE_PEER_INSTABILITY")
    if peer_age_days > 14: warnings.append("STALE_PEER_EVIDENCE")
    if effective_peer_count < 3: warnings.append("LOW_EFFECTIVE_PEER_COUNT")
    if dispersion > 0.015: warnings.append("HIGH_SPREAD_DISPERSION")
    if minimum_similarity < 0.5: warnings.append("LOW_PEER_SIMILARITY")
    if relative_interval_width is not None and relative_interval_width > 0.10: warnings.append("WIDE_INTERVAL")
    return EvidenceHealth(HealthStatus.SEVERE if severe else HealthStatus.WARNING if warnings else HealthStatus.HEALTHY, tuple(severe + warnings), peer_age_days, effective_peer_count, dispersion, minimum_similarity, relative_peer_sensitivity, relative_interval_width)


def retrospective_health(metrics: CoverageMetrics) -> RetrospectiveCalibrationHealth:
    if metrics.empirical_coverage is None:
        return RetrospectiveCalibrationHealth(HealthStatus.SEVERE, ("CALIBRATION_UNAVAILABLE",), None, metrics.nominal_coverage, metrics.abstention_percentage)
    shortfall = metrics.nominal_coverage - metrics.empirical_coverage
    if shortfall > 0.30:
        return RetrospectiveCalibrationHealth(HealthStatus.SEVERE, ("SEVERE_COVERAGE_DETERIORATION",), metrics.empirical_coverage, metrics.nominal_coverage, metrics.abstention_percentage)
    if shortfall > 0.10:
        return RetrospectiveCalibrationHealth(HealthStatus.WARNING, ("COVERAGE_DETERIORATION",), metrics.empirical_coverage, metrics.nominal_coverage, metrics.abstention_percentage)
    return RetrospectiveCalibrationHealth(HealthStatus.HEALTHY, (), metrics.empirical_coverage, metrics.nominal_coverage, metrics.abstention_percentage)
