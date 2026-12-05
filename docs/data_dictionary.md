# Data dictionary

Schema-level reference derived from local Phase A inspection. It intentionally contains no source observations or CCIL parameter values.

## `CBM-Listed-Mandatory-04-12-2025-to-04-01-2026.csv`

Role: historical trade/settlement observations; not a security master. Rows: 3,336; columns: 8.

| Source field | Observed meaning / handling |
|---|---|
| `Settlement Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `ISIN` | Trim and uppercase for linkage; retain original row and do not correct invalid tokens. |
| `Descriptor` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Trade Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `Quantity` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Nominal Value` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Weighted Average Price (Rs.)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Weighted Average Yield (%)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |

## `Corporate_bond_report_03-Dec-2026.csv`

Role: instrument-reference/details snapshot; sparse last-trade fields. Rows: 3,705; columns: 25.

Layout: five preamble rows; the source header is row 6 (one-indexed).

| Source field | Observed meaning / handling |
|---|---|
| `Sectype` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Security` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Issue Name` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Issue Desc` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Issuer` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Face Value` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Credit Rating` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Issue Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `Maturity Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `Record Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `Step up Coupons` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Coupon Frequency` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Next Coupon Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `Day Count Convention` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Floating Benchmark` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Spread over the Benchmark` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Last Trade Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `Last trade price` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Last Trade Value (Rs.in Lakhs)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Last Trade Yield` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Weighted Average Price` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Weighted Average Yield` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `Traded Value (Rs. In Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISIN` | Trim and uppercase for linkage; retain original row and do not correct invalid tokens. |
| `Status` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |

## `NSE EBP - Issuances-2024-2025-04-Dec-2026.csv`

Role: primary issuance/bidding metadata; preserve issuance row and separate ISIN mapping. Rows: 434; columns: 38.

| Source field | Observed meaning / handling |
|---|---|
| `SR. NO.` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `BIDDING DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `ISSUER NAME` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISIN` | Trim and uppercase for linkage; retain original row and do not correct invalid tokens. |
| `ISSUE DESCRIPTION` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF ISSUANCE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ALLOTMENT DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `FACE VALUE (₹ Lakhs)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `CREDIT RATING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF BOOK BIDDING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `PRICE (In ₹)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `SPREAD (BPS)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `YIELD (%)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MANNER OF ALLOTMENT` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MANNER OF SETTLEMENT` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `LINK OF GID/PPM` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `LINK OF KID/TERM SHEET` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `BASE ISSUE SIZE (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `GREEN SHOE OPTION (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `AMOUNT RAISED (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MATURITY DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `COUPON (in %)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `COUPON FREQUENCY` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `NO OF SUCCESSFUL BIDDERS & CATEGORY OF INVESTORS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF BIDDING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `SECURED / UNSECURED` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TENOR` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MATURITY TYPE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `INTEREST PAYMENT TYPE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ANCHOR AMOUNT (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `NUMBER OF ANCHOR INVESTORS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL QIB BIDDING (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL QIB AMOUNT ACCEPTED (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL NON-QIB BIDDING (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL NON-QIB AMOUNT ACCEPTED (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `CUT OFF / YIELD PRICE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `WEIGHTED AVERAGE CUTOFF YEILD / PRICE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISSUANCE DONE THROUGH BIDDING PROCESS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |

## `NSE EBP - Issuances-2025-2026-04-Dec-2026.csv`

Role: primary issuance/bidding metadata; preserve issuance row and separate ISIN mapping. Rows: 493; columns: 38.

| Source field | Observed meaning / handling |
|---|---|
| `SR. NO.` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `BIDDING DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `ISSUER NAME` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISIN` | Trim and uppercase for linkage; retain original row and do not correct invalid tokens. |
| `ISSUE DESCRIPTION` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF ISSUANCE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ALLOTMENT DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `FACE VALUE (₹ Lakhs)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `CREDIT RATING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF BOOK BIDDING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `PRICE (In ₹)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `SPREAD (BPS)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `YIELD (%)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MANNER OF ALLOTMENT` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MANNER OF SETTLEMENT` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `LINK OF GID/PPM` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `LINK OF KID/TERM SHEET` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `BASE ISSUE SIZE (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `GREEN SHOE OPTION (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `AMOUNT RAISED (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MATURITY DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `COUPON (in %)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `COUPON FREQUENCY` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `NO OF SUCCESSFUL BIDDERS & CATEGORY OF INVESTORS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF BIDDING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `SECURED / UNSECURED` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TENOR` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MATURITY TYPE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `INTEREST PAYMENT TYPE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ANCHOR AMOUNT (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `NUMBER OF ANCHOR INVESTORS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL QIB BIDDING (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL QIB AMOUNT ACCEPTED (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL NON-QIB BIDDING (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL NON-QIB AMOUNT ACCEPTED (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `CUT OFF / YIELD PRICE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `WEIGHTED AVERAGE CUTOFF YEILD / PRICE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISSUANCE DONE THROUGH BIDDING PROCESS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |

## `NSE EBP - Issuances-2026-2027-04-Dec-2026.csv`

Role: primary issuance/bidding metadata; preserve issuance row and separate ISIN mapping. Rows: 360; columns: 38.

| Source field | Observed meaning / handling |
|---|---|
| `SR. NO.` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `BIDDING DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `ISSUER NAME` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISIN` | Trim and uppercase for linkage; retain original row and do not correct invalid tokens. |
| `ISSUE DESCRIPTION` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF ISSUANCE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ALLOTMENT DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `FACE VALUE (₹ Lakhs)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `CREDIT RATING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF BOOK BIDDING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `PRICE (In ₹)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `SPREAD (BPS)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `YIELD (%)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MANNER OF ALLOTMENT` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MANNER OF SETTLEMENT` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `LINK OF GID/PPM` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `LINK OF KID/TERM SHEET` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `BASE ISSUE SIZE (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `GREEN SHOE OPTION (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `AMOUNT RAISED (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MATURITY DATE` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `COUPON (in %)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `COUPON FREQUENCY` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `NO OF SUCCESSFUL BIDDERS & CATEGORY OF INVESTORS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TYPE OF BIDDING` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `SECURED / UNSECURED` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TENOR` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `MATURITY TYPE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `INTEREST PAYMENT TYPE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ANCHOR AMOUNT (₹ Crore)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `NUMBER OF ANCHOR INVESTORS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL QIB BIDDING (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL QIB AMOUNT ACCEPTED (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL NON-QIB BIDDING (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `TOTAL NON-QIB AMOUNT ACCEPTED (₹ Crores)` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `CUT OFF / YIELD PRICE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `WEIGHTED AVERAGE CUTOFF YEILD / PRICE` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ISSUANCE DONE THROUGH BIDDING PROCESS` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |

## `NSS ZCYC_2026-12-04 (1).xlsx`

Role: restricted-pending-permission NSS parameter source; local research only. Rows: 2; columns: 7.

| Source field | Observed meaning / handling |
|---|---|
| `Date` | Source date field; parse deterministically and retain raw source value/row lineage. |
| `ß0` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ß1` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ß2` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `ß3` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `tau1` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
| `tau2` | Preserve source value and missingness; parse deterministically only after an adapter is implemented. |
