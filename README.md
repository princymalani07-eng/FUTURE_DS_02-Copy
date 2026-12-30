# FUTURE_DS_02: Customer Retention & Churn Analysis

Future Interns, Data Science & Analytics, Task 2

## Project Overview
This project studies churn patterns, retention drivers and customer lifetime for a subscription (SaaS) business. Tools: Python, pandas, matplotlib.

## Dataset Description
| File | Rows | Content |
|---|---|---|
| ravenstack_accounts.csv | 500 | Account details, signup date, churn_flag |
| ravenstack_subscriptions.csv | 5,000 | Plans, dates, revenue |
| ravenstack_feature_usage.csv | 25,000 | Feature usage and errors |
| ravenstack_support_tickets.csv | 2,000 | Support tickets and satisfaction |
| ravenstack_churn_events.csv | 600 | Churn date, reason, feedback |

## Data Cleaning Process
- Converted date columns to date type.
- Filled blank churn feedback with "No feedback".
- Kept blank satisfaction scores blank (customer did not rate); they are not counted as zero.
- Blank subscription end_date means the subscription is still active.

## Methodology
- **Account churn rate:** share of accounts with churn_flag = True.
- **Churn reasons and monthly trend:** from all churn events.
- **Cohort retention:** accounts grouped by signup quarter; retained means no churn event yet.
- **Customer lifetime:** signup date to first churn event. Accounts with no event are counted to 2024-12-31.
- **Retention drivers:** average usage and support measures, compared by churn_flag.

## KPIs
| KPI | Value |
|---|---|
| Total accounts | 500 |
| Churned accounts (churn_flag) | 110 |
| Account churn rate % | 22.0 |
| Retention rate % | 78.0 |
| Subscription churn rate % | 9.7 |
| Active MRR $ | 10159608 |
| MRR of ended subscriptions $ | 1179139 |
| Avg subscription age (days, incl. active) | 160.9 |
| Accounts with at least one churn event | 352 |
| Observation end date | 2024-12-31 |
| Average customer lifetime (days) | 193.9 |
| Minimum customer lifetime (days) | 0 |
| Maximum customer lifetime (days) | 729 |
| Churned (has event) average lifetime (days) | 133.1 |
| Active (no event) average observed lifetime (days) | 338.7 |

## Customer Lifetime Analysis
- Average observed lifetime is 193.9 days (minimum 0, maximum 729).
- Accounts with a churn event lasted 133.1 days on average before the first event.
- Accounts with no event have been observed for 338.7 days on average and are still active, so their final lifetime will be longer.

## Retention Driver Comparison (average per account)
| Item | Retained | Churned |
|---|---|---|
| total_usage | 495.13 | 522.04 |
| total_errors | 28.23 | 28.15 |
| tickets | 4.02 | 3.93 |
| escalations | 0.18 | 0.22 |
| satisfaction | 3.95 | 4.0 |
| response_min | 89.58 | 84.93 |

## Cohort Retention (% with no churn event)
| Item | Q0 | Q1 | Q2 | Q3 | Q4 | Q5 | Q6 | Q7 |
|---|---|---|---|---|---|---|---|---|
| 2023Q1 (n=55) | 89.1 | 74.5 | 61.8 | 41.8 | 36.4 | 34.5 | 32.7 | 27.3 |
| 2023Q2 (n=54) | 96.3 | 85.2 | 79.6 | 75.9 | 64.8 | 50.0 | 42.6 |  |
| 2023Q3 (n=53) | 94.3 | 75.5 | 60.4 | 50.9 | 30.2 | 24.5 |  |  |
| 2023Q4 (n=65) | 87.7 | 58.5 | 43.1 | 29.2 | 20.0 |  |  |  |
| 2024Q1 (n=56) | 85.7 | 53.6 | 39.3 | 30.4 |  |  |  |  |
| 2024Q2 (n=65) | 75.4 | 41.5 | 27.7 |  |  |  |  |  |
| 2024Q3 (n=72) | 70.8 | 31.9 |  |  |  |  |  |  |
| 2024Q4 (n=80) | 32.5 |  |  |  |  |  |  |  |

## Dashboard
![Dashboard](dashboard.png)

## Charts
![1_churn_by_industry](charts/1_churn_by_industry.png)
![2_churn_by_referral_source](charts/2_churn_by_referral_source.png)
![3_churn_by_plan_tier](charts/3_churn_by_plan_tier.png)
![4_churn_by_country](charts/4_churn_by_country.png)
![5_churn_reasons](charts/5_churn_reasons.png)
![6_churn_trend](charts/6_churn_trend.png)
![7_cohort_retention](charts/7_cohort_retention.png)
![8_customer_lifetime](charts/8_customer_lifetime.png)
![9_retention_comparison](charts/9_retention_comparison.png)

## Key Business Insights
- Account churn rate is 22.0%.
- DevTools churns most (31.0%); Cybersecurity least (16.0%).
- Event leads churn 30.2%, partner leads 14.6%.
- Plan tier makes almost no difference.
- Missing features is the most common reason (19.0%), but reasons are spread fairly evenly.
- Usage, errors, tickets and satisfaction are similar in both groups. Churned accounts have somewhat more escalations (0.22 vs 0.18), a small difference.
- Many first churn events happen soon after signup.

## Recommendations
1. Collect feedback on missing features and prioritise the common requests.
2. Add onboarding check-ins during the first months.
3. Review escalated and support-related cases.
4. Offer a lower-cost plan before a budget-related cancellation.
5. Grow the partner channel and check the fit of event leads.

## Data Quality Notes
- 110 accounts have churn_flag = True, but 352 accounts have a churn event; 75 accounts are in both.
- Account churn rate uses churn_flag. Churn reasons, cohort retention and lifetime use churn events.
- These are different definitions, so their numbers do not match. The data was not altered to force a match.
- The data is synthetic and the findings show associations, not proven causes.
- Small segments (for example some countries) may differ by chance.

## Conclusion
By the account flag, about one in five accounts has churned. Churn differs by industry and referral source more than by plan. Early onboarding and feature feedback are sensible areas to test first.

## Future Improvements
- Confirm one churn definition with the data owner.
- Use survival analysis for lifetime.
- Build a churn prediction model.
- Make the dashboard interactive (Power BI).

## Dataset Source and Credit
RavenStack: Synthetic SaaS Dataset (Multi-Table) by **River @ Rivalytics**.
Author's blog: https://rivalytics.medium.com
License (as stated with the dataset): MIT-like, fully synthetic, credit to the author required.

## How to Run
```
pip install -r requirements.txt
python churn_analysis.py
python dashboard.py
```
