# Model card — Phase E

## Scope

BondSentry currently exposes only deterministic synthetic peer-inference and uncertainty experiments. It is not an investment recommendation system and has no established real-market accuracy or calibrated real-market intervals.

## Synthetic uncertainty output

The model creates absolute-residual split-conformal spread intervals from 200 independently generated calibration episodes and evaluates them on a separate 100-episode synthetic holdout. It reports coverage, interval widths, denominators, and abstentions separately.

## Safety

Insufficient calibration, invalid intervals, non-finite values, and failed price transformations abstain. Current real-data blockers include non-overlapping CBM/CCIL dates, restricted CCIL data, missing ratings, and unknown historical price conventions.

The unified Phase F decision preserves prior evidence warnings and separates inference-time evidence health from retrospective coverage monitoring so future outcomes do not alter an earlier decision.
