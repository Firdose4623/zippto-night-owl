# Zippto Night Owl — Executive Summary

## Decision in one sentence

**Night delivery is generating meaningful repeat demand and better on-time performance, but it is not yet economically sustainable after fixed night-store costs; retain the service selectively, redesign city-level economics, and do not scale free delivery on order lift alone.**

## Performance snapshot

- **316,981** clean delivered orders across the full dataset after deduplication, test-order removal, timestamp standardisation and city normalisation.
- Since launch (28 Sep–22 Nov 2026), **173,726** delivered orders; **29,343** were placed between 00:00 and 03:59 IST.
- Night orders represented **16.89%** of launch-period orders.
- Night AOV was **₹475.08**, versus **₹575.30** for day orders.
- Night on-time delivery was **80.31%**, versus **66.58%** during the day.
- Night contribution margin was **₹-21.52 per order**, compared with **₹97.17** for day orders, after including **₹2,060,800.00** in night-store fixed costs across **896** store-nights, including zero-order nights.
- Hyderabad had the weakest night contribution margin at **₹-52.14 per night order**; Gurugram was next at **₹-50.65**.
- **85.72%** of customers with at least one night order placed at least two night orders.
- Night refund rate was **2.72%**, above the day rate of **1.81%**.

## Experiment readout

The intention-to-treat analysis includes all **42,000 assigned users**, including users with zero night orders.

- Free-delivery group: **0.7467** night orders per assigned user.
- Control group: **0.6501**.
- Relative lift: **14.85%**; Welch two-sided p-value **1.66e-10**.
- Approximate 95% CI for the absolute difference: **[0.0670, 0.1262]**.
- Pre-period orders/user and GMV/user were not statistically different between groups (p = 0.826 and p = 0.534); sample-ratio mismatch check p = 0.339.
- Observed variable contribution per assigned user was **₹27.82** in free delivery versus **₹40.30** in control. This is a descriptive economics guardrail, not a separately significance-tested causal estimate.

**Interpretation:** free delivery increased night order frequency, but the additional orders did not translate into higher observed variable contribution per assigned user. A growth-only decision would therefore be incomplete.

## Recommended actions

1. **Do not expand night operations uniformly.** Use city/store-level contribution margin as the expansion gate. Prioritise a focused Hyderabad and Gurugram turnaround before adding capacity.
2. **Keep high-performing cities operationally strong.** Bengaluru and Mumbai have less negative night unit economics; validate store-level profitability and demand density before selectively reallocating coverage.
3. **Redesign the free-delivery offer.** Test targeted eligibility, minimum basket thresholds, capped discounts or time/store-specific offers. Measure incremental contribution per assigned user as a primary guardrail, not just order lift.
4. **Investigate night refunds.** The night refund rate is higher than day. Break down reasons, stores, riders, item categories and order cohorts before making operational changes.
5. **Preserve service reliability.** Night on-time performance is stronger than day in the observed data; avoid cost cuts that damage this advantage.
6. **Track fixed-cost absorption daily.** Monitor orders per enabled store-night and contribution after the full fixed-cost burden, explicitly retaining zero-order nights in the denominator.

## Scope and caveats

- Analysis uses delivered orders only for the main order metrics. Refunds are separate negative rows linked to their original delivered order.
- The night definition is 00:00–03:59 IST. The launch period begins 28 September 2026 and runs through the latest delivered order date in the dataset, 22 November 2026.
- Net GMV is delivered GMV less linked refunded GMV.
- Contribution margin follows the supplied cost sheet: 22% of (GMV − discount) + delivery fee − rider cost − packaging; the full night-store fixed cost is deducted from night contribution and includes enabled store-nights with no orders.
- The experiment result is an intention-to-treat comparison. The p-value is from a two-sided Welch t-test. The reported interval is an approximate 95% interval for the difference in means.
- The dataset supports the specified descriptive and experiment analysis. It does not by itself establish long-term retention, customer lifetime value or the causal profitability of a future offer design.
