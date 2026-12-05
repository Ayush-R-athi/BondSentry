from __future__ import annotations

from datetime import date

from .bond_terms import DayCountConvention, InstrumentValidationError, RejectionCode


def year_fraction(start: date, end: date, convention: DayCountConvention) -> float:
    if end < start:
        raise InstrumentValidationError(RejectionCode.INVALID_SCHEDULE, "end date precedes start date")
    if end == start:
        return 0.0
    days = (end - start).days
    if convention is DayCountConvention.ACT_365F:
        return days / 365.0
    if convention is DayCountConvention.ACT_360:
        return days / 360.0
    if convention is DayCountConvention.THIRTY_E_360:
        d1, d2 = min(start.day, 30), min(end.day, 30)
        return ((end.year - start.year) * 360 + (end.month - start.month) * 30 + d2 - d1) / 360.0
    if convention is DayCountConvention.ACT_ACT_ISDA:
        cursor, total = start, 0.0
        while cursor < end:
            next_year = date(cursor.year + 1, 1, 1)
            segment_end = min(end, next_year)
            denominator = 366.0 if _is_leap_year(cursor.year) else 365.0
            total += (segment_end - cursor).days / denominator
            cursor = segment_end
        return total
    raise InstrumentValidationError(RejectionCode.UNSUPPORTED_DAY_COUNT, str(convention))


def _is_leap_year(year: int) -> bool:
    return year % 4 == 0 and (year % 100 != 0 or year % 400 == 0)
