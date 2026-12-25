
# M3 – Business Questions and SQL Analysis

## Dataset
Cleaned delivered orders since 28 September 2026.
Total orders: 173,726.

## Q1. Total delivered orders
173,726

## Q2. Night vs Day orders
- Day: 144,383
- Night: 29,343

## Q3. Night order share
16.89%

## Q4. Average Order Value
- Day: Rs. 575.30
- Night: Rs. 475.08

## Q5. On-time delivery
- Day: 66.58%
- Night: 80.31%

## Q6. City-wise Net GMV

| City | Day Net GMV | Night Net GMV |
|---|---:|---:|
| Bengaluru | 27,392,751.65 | 4,698,451.26 |
| Gurugram | 14,575,955.11 | 2,412,409.31 |
| Hyderabad | 14,410,922.76 | 2,364,176.48 |
| Mumbai | 24,990,914.84 | 4,147,038.27 |

## Q7. Refund Rate
- Day: 2.99%
- Night: 4.62%

## Q8. Night Repeat Customer Rate
- Night customers: 8,968
- Repeat customers: 7,687
- Repeat rate: 85.72%

## Q9. Worst City by Final Night Contribution

| City | Final Contribution | Per Order |
|---|---:|---:|
| Hyderabad | -285,900.42 | -56.49 |
| Gurugram | -289,421.90 | -55.24 |
| Mumbai | -119,917.87 | -13.36 |
| Bengaluru | -56,452.86 | -5.61 |

Hyderabad has the worst contribution per order.
Gurugram has the largest total loss.

## Q10. Duplicate Rows Removed
3,702

## Q11. Raw UTC Timestamp Rows
102,224

## Q12. Free Delivery Experiment

| Metric | Control | Free Delivery |
|---|---:|---:|
| Night orders | 13,589 | 15,754 |
| Active customers | 4,426 | 4,542 |
| Assigned customers | 20,902 | 21,098 |
| Orders per assigned customer | 0.65 | 0.75 |
| Total contribution | 803,518.29 | 542,388.66 |
| Contribution per order | 59.13 | 34.43 |

Conversion difference was not statistically significant
(p-value = 0.3773).

Free Delivery increased observed order frequency but
reduced contribution per order. A universal rollout
is not recommended based on this evidence.

## Supporting Query – Night vs Day Contribution

| Metric | Night | Day |
|---|---:|---:|
| Orders | 29,343 | 144,383 |
| Final contribution | -751,693.05 | 13,699,481.55 |
| Contribution per order | -25.62 | 94.88 |

## Overall Business Conclusion

Night operations are currently unprofitable after
including all night-enabled store fixed costs.

Management should improve night order density,
review city-level operating economics and test
targeted offers rather than expand night operations
universally.
