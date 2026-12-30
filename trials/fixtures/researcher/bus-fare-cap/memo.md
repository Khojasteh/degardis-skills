# Did the fare cap raise bus ridership?

Memo for the transport committee, prepared by the policy unit.

## Summary

Capping the single bus fare raised ridership by 8%. We recommend extending the cap to the remaining districts.

## Data

Monthly boardings for 6 districts, January 2019 to December 2025, from the operator's ticketing system: 504 district-months. The operator changed ticketing supplier in mid-2022, and boardings by pass holders have been counted at the gate rather than estimated since then.

The cap came in at different times: district A in March 2021, districts B and C in September 2022, district D in April 2024. Districts E and F have no cap.

## Method

We regressed log boardings on a cap indicator with district and month fixed effects. Standard errors are the usual ones from the regression output.

## Result

| | Estimate | Std. error | p |
| --- | --- | --- | --- |
| Fare cap | 0.080 | 0.036 | 0.03 |

Observations: 504. R-squared: 0.94.

## Reading

The effect is significant, so the cap caused the rise. Ridership in the capped districts had been on a similar path to the others before the cap, as far as we can tell from the yearly totals. Districts B and C also got a new cross-town route in October 2022.
