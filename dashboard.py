# All KPIs and charts on one dashboard
import os
import pandas as pd
import matplotlib.pyplot as plt

acc = pd.read_csv("data/ravenstack_accounts.csv")
chu = pd.read_csv("data/ravenstack_churn_events.csv", parse_dates=["churn_date"])
coh = pd.read_csv("cohort_retention.csv", index_col=0)
avg = acc["churn_flag"].mean() * 100

fig = plt.figure(figsize=(18, 17), facecolor="#f2f4f8")
gs = fig.add_gridspec(5, 6, height_ratios=[0.45, 1, 1, 1, 1.15], hspace=0.55, wspace=0.9,
                      left=0.07, right=0.98, top=0.92, bottom=0.04)
fig.suptitle("Customer Retention & Churn Dashboard (RavenStack)", fontsize=22, fontweight="bold")

# KPI cards
cards = fig.add_subplot(gs[0, :])
cards.axis("off")
kpis = [("Total Accounts", f"{len(acc)}"), ("Churned", f"{acc['churn_flag'].sum()}"),
        ("Churn Rate", f"{avg:.1f}%"), ("Retention Rate", f"{100 - avg:.1f}%"),
        ("Churn Events", f"{len(chu)}")]
for i, (name, value) in enumerate(kpis):
    x = i * 0.2 + 0.1
    box = dict(boxstyle="round,pad=0.8", facecolor="white", edgecolor="#4C72B0")
    cards.text(x, 0.5, f"{value}\n{name}", ha="center", va="center", fontsize=17,
               fontweight="bold", bbox=box, transform=cards.transAxes)

# ---- One function per chart (same chart and color in dashboard and charts folder) ----
def churn_bar(ax, col, title):
    t = acc.groupby(col)["churn_flag"].mean().mul(100).sort_values(ascending=False)
    bars = ax.bar(t.index.astype(str), t.values, color="#4C72B0")
    ax.bar_label(bars, fmt="%.1f%%", fontsize=9)
    ax.axhline(avg, color="red", linestyle="--", linewidth=1)
    ax.set_title(title, fontweight="bold")
    ax.set_ylim(0, t.max() * 1.2)
    ax.tick_params(axis="x", labelsize=9)

def reasons_chart(ax):
    r = chu["reason_code"].value_counts().sort_values()
    ax.barh(r.index, r.values, color="#DD8452")
    ax.set_title("Churn Reasons (events)", fontweight="bold")

def trend_chart(ax):
    m = chu.groupby(chu["churn_date"].dt.to_period("M")).size()
    ax.plot(m.index.to_timestamp(), m.values, marker="o", color="#C44E52")
    ax.set_title("Monthly Churn Events", fontweight="bold")
    ax.tick_params(axis="x", rotation=30, labelsize=9)

def cohort_chart(ax):
    ax.imshow(coh, cmap="YlGn", vmin=0, vmax=100, aspect="auto")
    ax.set_xticks(range(coh.shape[1]), coh.columns)
    ax.set_yticks(range(coh.shape[0]), coh.index)
    for i in range(coh.shape[0]):
        for j in range(coh.shape[1]):
            if pd.notna(coh.iat[i, j]):
                ax.text(j, i, f"{coh.iat[i, j]:.0f}%", ha="center", va="center", fontsize=9)
    ax.set_title("Cohort Retention: % with no churn event (Q0 = signup quarter)", fontweight="bold")

def lifetime_chart(ax):
    signup = pd.to_datetime(acc["signup_date"])
    end = acc["account_id"].map(chu.groupby("account_id")["churn_date"].min())
    days = (end.fillna(pd.Timestamp("2024-12-31")) - signup).dt.days
    ax.hist([days[end.notna()], days[end.isna()]], bins=12, stacked=True,
            color=["#C44E52", "#55A868"], label=["Churned (has event)", "Active (no event)"])
    ax.set_title("Customer Lifetime (days, observed to 2024-12-31)", fontweight="bold")
    ax.set_xlabel("Days since signup")
    ax.set_ylabel("Accounts")
    ax.legend()

def comparison_chart(ax):
    t = pd.read_csv("driver_comparison.csv", index_col=0)
    ratio = t["Churned"] / t["Retained"] * 100      # measures have different units
    bars = ax.barh(t.index, ratio, color="#8172B3")
    ax.bar_label(bars, labels=[f"{c:g} vs {r:g}" for r, c in t[["Retained", "Churned"]].values],
                 fontsize=9, padding=3)
    ax.axvline(100, color="red", linestyle="--", linewidth=1)
    ax.set_xlim(0, ratio.max() * 1.3)
    ax.set_title("Churned vs Retained (churn_flag), Retained = 100", fontweight="bold")
    ax.set_xlabel("Labels: churned average vs retained average")

charts = {
    "1_churn_by_industry": lambda ax: churn_bar(ax, "industry", "Churn % by Industry"),
    "2_churn_by_referral_source": lambda ax: churn_bar(ax, "referral_source", "Churn % by Referral Source"),
    "3_churn_by_plan_tier": lambda ax: churn_bar(ax, "plan_tier", "Churn % by Plan"),
    "4_churn_by_country": lambda ax: churn_bar(ax, "country", "Churn % by Country"),
    "5_churn_reasons": reasons_chart,
    "6_churn_trend": trend_chart,
    "7_cohort_retention": cohort_chart,
    "8_customer_lifetime": lifetime_chart,
    "9_retention_comparison": comparison_chart,
}

# Put all charts on the dashboard
places = [gs[1, :2], gs[1, 2:4], gs[1, 4:], gs[2, :2], gs[2, 2:4], gs[2, 4:],
          gs[4, :], gs[3, :3], gs[3, 3:]]
for draw, place in zip(charts.values(), places):
    draw(fig.add_subplot(place))

plt.savefig("dashboard.png", dpi=130, facecolor=fig.get_facecolor())
print("dashboard.png saved")

# Save every chart separately in the charts folder
os.makedirs("charts", exist_ok=True)
for name, draw in charts.items():
    f, ax = plt.subplots(figsize=(14, 5) if "cohort" in name else (7, 4.5))
    draw(ax)
    f.tight_layout()
    f.savefig(f"charts/{name}.png", dpi=150)
    plt.close(f)
print("charts folder saved")
