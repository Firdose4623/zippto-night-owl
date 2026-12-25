# Methodology and Data Quality

## Source files
Official files supplied with the hackathon brief: `orders.csv`, `customers.csv`, `stores.csv`, `riders.csv`, `experiment_assignment.csv`, `cost_rider_by_hour.csv`, `cost_sheet.json`, and `questions.md`.

## Cleaning decisions
1. **Duplicate order records:** 3,702 duplicate `order_id` rows were removed. Where app and legacy POS copies existed, the app copy was retained because app timestamps are already local IST; the legacy copy is a UTC-stamped representation of the same event.
2. **Timestamps:** app timestamps were parsed as naive IST. `legacy_pos` timestamps were parsed as UTC and converted to `Asia/Kolkata`, then made timezone-naive for consistent comparisons.
3. **Test orders:** 900 test rows were removed after deduplication.
4. **Cities:** 13 raw labels were standardised to Bengaluru, Mumbai, Gurugram and Hyderabad.
5. **Core order population:** delivered rows only. Refund rows remain separate and are linked to original delivered orders using the `-R` suffix.
6. **Data integrity:** no timestamp parse failures; all 10,005 deduplicated refund rows linked to delivered orders in this dataset.

## Analysis definitions
- Night: local IST hour 0, 1, 2 or 3.
- Launch window: 28 September 2026 through the latest delivered order date, 22 November 2026.
- AOV: arithmetic mean of delivered-order GMV, not net-of-refund AOV.
- On-time: delivered minutes less than or equal to promised minutes.
- Net GMV: delivered GMV less linked refunded GMV.
- Net revenue: 22% × (GMV − discount) + delivery fee.
- Variable contribution: net revenue − rider cost for the order hour − ₹7 packaging.
- Night contribution margin/order: (total night variable contribution − total night-store fixed cost) ÷ night orders.
- Night-store fixed cost: ₹2,300 × each night-enabled store × every calendar night in scope. This includes zero-order store-nights.
- City night contribution margin: same approach, allocating fixed cost to each city's night-enabled stores.
- Night repeat rate: among customers with at least one night order since launch, share with two or more night orders.
- Refund rate: linked refunded GMV ÷ delivered GMV for the relevant night/day cohort.
- Experiment: assigned-user intention-to-treat. All assigned customers remain in the denominator, including zero-order customers.

## Experiment checks
- 42,000 assigned users included.
- Pre-period orders per user and GMV per user compared using Welch two-sample t-tests.
- Sample-ratio mismatch assessed against a 50:50 allocation using a chi-square goodness-of-fit test.
- Post-period night orders per assigned user compared using a two-sided Welch t-test.
- Statistical significance does not establish profitable economics; variable contribution per assigned user is included as a descriptive guardrail.

## Important limitations
- No refund-reason field is provided, so the analysis cannot explain why refunds are higher at night.
- The brief does not specify a forecasting requirement; no unsupported forecast is added to the core submission.
- Experiment follow-up is limited to the observed dataset window. Long-term retention and lifetime value are not inferred.
