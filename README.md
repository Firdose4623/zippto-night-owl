# 🌙 Zippto Night Owl
### Night Delivery Analytics | Acciojob India AI Open Hackathon — Round 2

An end-to-end data analytics project evaluating the business viability of Zippto's midnight grocery delivery service across demand, customer behaviour, operational performance, unit economics, and a free-delivery experiment.

The goal is to help Zippto make data-driven decisions about whether to expand, optimise, or restrict its night-delivery operations.

---

## 🎯 Business Problem

Zippto operates a 10-minute grocery delivery service across four cities, with night deliveries running from midnight to 4 AM.

The business introduced a free-delivery experiment for a randomly selected group of users. While the Growth team believes the initiative drives customer habit formation, the CFO is concerned about the profitability of overnight operations.

This project investigates three central questions:

- Is night delivery generating sustainable demand?
- Does the additional demand translate into positive contribution?
- Does free delivery create incremental business value or simply increase order volume?

The analysis addresses all 12 mandatory business questions from the hackathon problem statement.

## 📊 Key Findings

| Metric | Finding |
|---|---:|
| Clean delivered orders | 316,981 |
| Night order share | 16.89% |
| Night average order value | ₹475.08 |
| Day average order value | ₹575.30 |
| Night on-time delivery | 80.31% |
| Day on-time delivery | 66.58% |
| Night repeat rate | 85.72% |
| Night contribution per order | -₹21.52 |
| Day contribution per order | ₹97.17 |

### Free-Delivery Experiment

The experiment showed a statistically significant increase in night orders per assigned user.

- Free-delivery group: 0.7467 orders per assigned user.
- Control group: 0.6501 orders per assigned user.
- Relative increase: approximately 14.85%.
- Statistical significance: p < 0.001.

However, the free-delivery group generated lower observed variable contribution per assigned user than the control group.

**Business implication:** Order growth alone is not sufficient evidence of profitability. Promotional decisions must account for incremental contribution.

*All figures are based on the project's analysis outputs. See the notebook and report for definitions, calculations, and assumptions.*

---

## 💡 Business Recommendations

1. **Selective expansion:** Avoid uniform expansion across all cities. Evaluate profitability at the city and store level.
2. **Improve unit economics:** Increase order density and improve fixed-cost absorption during overnight operations.
3. **Optimise promotions:** Test minimum basket values, offer caps, and targeted customer segments.
4. **Protect service quality:** Investigate refund drivers while maintaining the observed night-delivery service advantage.
5. **Measure incremental profitability:** Evaluate promotions using contribution per assigned user rather than order lift alone.

---

## 🛠️ Technology Stack

- **Python:** Core analysis and data processing
- **Pandas & NumPy:** Data cleaning, transformation, and analysis
- **Plotly:** Interactive visualisations
- **Streamlit:** Interactive business intelligence dashboard
- **SQL:** Business question analysis and reusable queries
- **Statistical Testing:** Welch's t-test, confidence intervals, and experiment diagnostics
- **Jupyter Notebook:** Reproducible analytical workflow

---

## 🌐 Live Dashboard

**[Open Zippto Night Owl Dashboard](https://ecs5jpsrarvc5mn9exx9kw.streamlit.app/)**

The dashboard provides five analytical sections:

- Executive Overview
- Unit Economics
- Free-Delivery Experiment
- Data Quality
- 12 Required Business Answers

---

## 📑 Project Deliverables

- GitHub repository containing SQL queries, analytical code, and project resources.
- Interactive Streamlit dashboard.
- Professional decision report with visualisations, findings, and a one-page CFO memo.
- Analysis of all 12 mandatory business questions.

---

## 🔍 Analytical Methodology

- Timestamp standardisation to Indian Standard Time (IST).
- Duplicate detection and removal.
- Separation of delivered orders, cancellations, and refunds.
- City-level standardisation.
- Night period defined as 00:00–03:59.
- Contribution margin analysis incorporating variable and allocated fixed costs.
- Intention-to-treat analysis of the free-delivery experiment.
- Pre-period balance and sample-ratio mismatch checks.

Refer to the analysis notebook and final report for detailed methodology and assumptions.

---

## 🏁 Final Takeaway

**Night delivery has demonstrated meaningful customer demand and promising service performance, but demand does not automatically translate into profitability.**

Zippto's next step should be selective expansion, stronger store-level economics, and carefully measured promotional experiments.

The objective is not simply to grow night orders — it is to build a sustainable night-delivery business.

---

*Developed as part of the Acciojob India AI Open Hackathon — Round 2: Data Analytics.*
