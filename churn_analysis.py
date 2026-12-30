# FUTURE_DS_02 : Customer Retention & Churn Analysis (RavenStack SaaS data)
import pandas as pd
import numpy as np

# ---------- 1. Load data ----------
acc = pd.read_csv("data/ravenstack_accounts.csv", parse_dates=["signup_date"])
sub = pd.read_csv("data/ravenstack_subscriptions.csv", parse_dates=["start_date", "end_date"])
use = pd.read_csv("data/ravenstack_feature_usage.csv")
tic = pd.read_csv("data/ravenstack_support_tickets.csv")
chu = pd.read_csv("data/ravenstack_churn_events.csv", parse_dates=["churn_date"])

# ---------- 2. Clean ----------
chu["feedback_text"] = chu["feedback_text"].fillna("No feedback")
# satisfaction_score blanks = customer did not rate, so keep them blank

# ---------- 3. KPIs ----------
last_date = pd.Timestamp("2024-12-31")          # last date in the data
active = sub[sub["end_date"].isna() & ~sub["is_trial"]]
life = (sub["end_date"].fillna(last_date) - sub["start_date"]).dt.days
ended = sub[sub["churn_flag"]]
kpis = {
    "Total accounts": len(acc),
    "Churned accounts (churn_flag)": int(acc["churn_flag"].sum()),
    "Account churn rate %": round(acc["churn_flag"].mean() * 100, 1),
    "Retention rate %": round((1 - acc["churn_flag"].mean()) * 100, 1),
    "Subscription churn rate %": round(sub["churn_flag"].mean() * 100, 1),
    "Active MRR $": int(active["mrr_amount"].sum()),
    "MRR of ended subscriptions $": int(ended["mrr_amount"].sum()),
    "Avg subscription age (days, incl. active)": round(life.mean(), 1),
    "Accounts with at least one churn event": chu["account_id"].nunique(),
}
for k, v in kpis.items():
    print(f"{k}: {v}")

# Customer lifetime: signup date -> first churn event.
# Accounts with no churn event are still active, so count up to the observation end date.
first_event = chu.groupby("account_id")["churn_date"].min()
end = acc["account_id"].map(first_event)
lifetime = (end.fillna(last_date) - acc["signup_date"]).dt.days
lifetime_stats = {
    "Observation end date": str(last_date.date()),
    "Average customer lifetime (days)": round(lifetime.mean(), 1),
    "Minimum customer lifetime (days)": int(lifetime.min()),
    "Maximum customer lifetime (days)": int(lifetime.max()),
    "Churned (has event) average lifetime (days)": round(lifetime[end.notna()].mean(), 1),
    "Active (no event) average observed lifetime (days)": round(lifetime[end.isna()].mean(), 1),
}
for k, v in lifetime_stats.items():
    print(f"{k}: {v}")
kpis.update(lifetime_stats)
pd.DataFrame(kpis.items(), columns=["KPI", "Value"]).to_csv("kpi_summary.csv", index=False)

# ---------- 4. Churn by segment ----------
for col in ["industry", "referral_source", "plan_tier", "country", "is_trial"]:
    t = acc.groupby(col)["churn_flag"].agg(["count", "sum", "mean"])
    t["mean"] = (t["mean"] * 100).round(1)
    t.columns = ["Accounts", "Churned", "Churn_%"]
    t = t.sort_values("Churn_%", ascending=False)
    print("\n", t)

# ---------- 5. Churn reasons ----------
reasons = chu["reason_code"].value_counts()
print("\n", reasons, "\n", (reasons / len(chu) * 100).round(1))

# ---------- 6. Retention drivers: usage and support ----------
u = use.merge(sub[["subscription_id", "account_id"]], on="subscription_id")
acc = acc.set_index("account_id")
acc["total_usage"] = u.groupby("account_id")["usage_count"].sum()
acc["total_errors"] = u.groupby("account_id")["error_count"].sum()
g = tic.groupby("account_id")
acc["tickets"] = g.size()
acc["escalations"] = g["escalation_flag"].sum()
acc["satisfaction"] = g["satisfaction_score"].mean()
acc["response_min"] = g["first_response_time_minutes"].mean()
acc[["total_usage", "total_errors", "tickets", "escalations"]] = \
    acc[["total_usage", "total_errors", "tickets", "escalations"]].fillna(0)
cols = ["total_usage", "total_errors", "tickets", "escalations", "satisfaction", "response_min"]
drivers = acc.groupby("churn_flag")[cols].mean().round(2).T
drivers.columns = ["Retained", "Churned"]
print("\n", drivers)
drivers.to_csv("driver_comparison.csv")

# ---------- 7. Cohort retention (by signup quarter) ----------
# Retained = no churn event recorded yet
first = chu.groupby("account_id")["churn_date"].min()
acc["first_churn"] = first
acc["cohort"] = acc["signup_date"].dt.to_period("Q")
last_q = last_date.to_period("Q")
rows = {}
for cohort, grp in acc.groupby("cohort"):
    row = {}
    for n in range((last_q - cohort).n + 1):
        end = (cohort + n).end_time
        # an account is still retained if it has no churn event up to that quarter end
        row[f"Q{n}"] = (~(grp["first_churn"] <= end)).mean() * 100
    rows[f"{cohort} (n={len(grp)})"] = row
table = pd.DataFrame(rows).T.round(1)
print("\n", table)
table.to_csv("cohort_retention.csv")

# ---------- 8. Monthly churn trend ----------
trend = chu.groupby(chu["churn_date"].dt.to_period("M")).size()
print("\n", trend)
print("\nDone!")
