
from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)
LAUNCH = pd.Timestamp("2026-09-28")
NIGHT_START, NIGHT_END = 0, 4

CITY_MAP = {
    "bengaluru": "Bengaluru", "bangalore": "Bengaluru", "blr": "Bengaluru",
    "mumbai": "Mumbai", "bombay": "Mumbai",
    "gurugram": "Gurugram", "gurgaon": "Gurugram",
    "hyderabad": "Hyderabad", "hyd": "Hyderabad",
}

def normalize_city(s):
    return s.astype(str).str.strip().str.lower().map(CITY_MAP).fillna(s.astype(str).str.strip().str.title())

def parse_order_times(df):
    """App timestamps are naive IST; legacy_pos timestamps are UTC (often suffixed Z)."""
    out = df.copy()
    out["created_at_ist"] = pd.NaT
    app = out["source_system"].eq("app")
    legacy = out["source_system"].eq("legacy_pos")
    out.loc[app, "created_at_ist"] = pd.to_datetime(out.loc[app, "created_at"], errors="coerce")
    utc = pd.to_datetime(out.loc[legacy, "created_at"], utc=True, errors="coerce")
    out.loc[legacy, "created_at_ist"] = utc.dt.tz_convert("Asia/Kolkata").dt.tz_localize(None)
    return out

def load_and_clean():
    raw = pd.read_csv(RAW / "orders.csv")
    raw_rows = len(raw)
    utc_raw_rows = int(raw["source_system"].eq("legacy_pos").sum())
    duplicate_rows = int(raw["order_id"].duplicated().sum())

    # Keep the app copy when the same order exists in both systems; it is already IST.
    raw["_source_priority"] = raw["source_system"].map({"app": 0, "legacy_pos": 1}).fillna(2)
    dedup = raw.sort_values(["order_id", "_source_priority"]).drop_duplicates("order_id", keep="first").drop(columns="_source_priority")
    dedup = parse_order_times(dedup)
    dedup["city_clean"] = normalize_city(dedup["city"])
    dedup["is_night"] = dedup["created_at_ist"].dt.hour.between(NIGHT_START, NIGHT_END - 1)
    dedup["order_date"] = dedup["created_at_ist"].dt.normalize()
    dedup["base_order_id"] = dedup["order_id"].str.replace(r"-R$", "", regex=True)

    tests_removed = int(dedup["is_test"].astype(bool).sum())
    clean = dedup.loc[~dedup["is_test"].astype(bool)].copy()
    delivered = clean.loc[clean["status"].eq("DELIVERED")].copy()
    refunds = clean.loc[clean["status"].eq("REFUNDED")].copy()
    # Refunds are separate negative rows. Link them to their original delivered order.
    refund_link = refunds.merge(
        delivered[["order_id", "city_clean", "created_at_ist", "is_night", "gmv"]],
        left_on="base_order_id", right_on="order_id", how="inner", suffixes=("_refund", "_order")
    )
    refund_link["refund_gmv_abs"] = refund_link["gmv_refund"].abs()

    delivered.to_csv(OUT / "clean_delivered_orders.csv", index=False)
    refund_link.to_csv(OUT / "linked_refunds.csv", index=False)
    audit = {
        "raw_rows": raw_rows,
        "duplicate_order_rows_removed": duplicate_rows,
        "unique_rows_after_dedup": len(dedup),
        "test_rows_removed_after_dedup": tests_removed,
        "utc_stamped_raw_rows": utc_raw_rows,
        "clean_delivered_orders": len(delivered),
        "refund_rows_after_dedup": len(refunds),
        "refund_rows_linked_to_delivered_orders": len(refund_link),
        "unlinked_refund_rows": int(len(refunds) - len(refund_link)),
        "timestamp_parse_failures_after_dedup": int(dedup["created_at_ist"].isna().sum()),
        "city_labels_raw": sorted(raw["city"].dropna().unique().tolist()),
        "city_labels_clean": sorted(delivered["city_clean"].dropna().unique().tolist()),
    }
    return raw, delivered, refund_link, audit

def compute_analysis():
    raw, d, refunds, audit = load_and_clean()
    customers = pd.read_csv(RAW / "customers.csv")
    stores = pd.read_csv(RAW / "stores.csv")
    assignment = pd.read_csv(RAW / "experiment_assignment.csv")
    rider_cost = pd.read_csv(RAW / "cost_rider_by_hour.csv")
    costs = json.loads((RAW / "cost_sheet.json").read_text())

    d["hour"] = d["created_at_ist"].dt.hour
    d["is_night"] = d["hour"].between(0, 3)
    d["since_launch"] = d["created_at_ist"].ge(LAUNCH)
    launch = d.loc[d["since_launch"]].copy()
    r = refunds.loc[refunds["created_at_ist_order"].ge(LAUNCH)].copy()

    # Restrict refunds to orders created since launch and link them by original order.
    # Refund rows inherit the original order's timestamp and city from the link.
    refund_by_order = r.groupby("base_order_id")["refund_gmv_abs"].sum()
    launch["refund_gmv"] = launch["order_id"].map(refund_by_order).fillna(0.0)
    launch["net_gmv"] = launch["gmv"] - launch["refund_gmv"]

    # City net GMV ranking
    city_gmv = launch.groupby("city_clean").agg(
        delivered_gmv=("gmv", "sum"), refunds=("refund_gmv", "sum"), net_gmv=("net_gmv", "sum"),
        delivered_orders=("order_id", "nunique")
    ).sort_values("net_gmv", ascending=False).reset_index()

    night = launch[launch["is_night"]]
    day = launch[~launch["is_night"]]
    night_share = len(night) / len(launch) * 100 if len(launch) else np.nan
    aov = pd.DataFrame([
        {"period":"Night", "orders":len(night), "gmv":night["gmv"].sum(), "aov":night["gmv"].mean()},
        {"period":"Day", "orders":len(day), "gmv":day["gmv"].sum(), "aov":day["gmv"].mean()},
    ])
    ontime = pd.DataFrame([
        {"period":"Night", "orders":len(night), "on_time_pct":(night["delivered_minutes"] <= night["promised_minutes"]).mean()*100},
        {"period":"Day", "orders":len(day), "on_time_pct":(day["delivered_minutes"] <= day["promised_minutes"]).mean()*100},
    ])

    # Variable contribution: gross margin on discounted goods + delivery fee - rider - packaging.
    d["hour"] = d["created_at_ist"].dt.hour
    rider_map = rider_cost.set_index("hour")["rider_cost_per_order"].to_dict()
    launch["rider_cost"] = launch["created_at_ist"].dt.hour.map(rider_map)
    launch["net_revenue"] = costs["gross_margin_on_goods"] * (launch["gmv"] - launch["discount"]) + launch["delivery_fee"]
    launch["variable_cm"] = launch["net_revenue"] - launch["rider_cost"] - costs["packaging_cost_per_order"]
    night = launch[launch["is_night"]].copy()
    day = launch[~launch["is_night"]].copy()

    night_dates = pd.date_range(LAUNCH, launch["order_date"].max(), freq="D")
    night_dates = night_dates[(night_dates.day >= 1)]  # calendar nights in the analysis window
    stores["city_clean"] = normalize_city(stores["city"])
    enabled = stores.loc[stores["night_enabled"].astype(bool)]
    store_nights = len(enabled) * len(night_dates)  # includes zero-order store-nights
    fixed_cost_total = store_nights * costs["night_store_cost_per_store_per_night_inr"]
    night_variable_total = launch.loc[launch["is_night"], "variable_cm"].sum()
    day_cm_per_order = launch.loc[~launch["is_night"], "variable_cm"].mean()
    night_cm_per_order = (night_variable_total - fixed_cost_total) / len(night) if len(night) else np.nan
    cm_summary = pd.DataFrame([
        {"period":"Night","orders":len(night),"variable_cm_total":night_variable_total,"allocated_night_store_cost":fixed_cost_total,"cm_per_order":night_cm_per_order},
        {"period":"Day","orders":len(day),"variable_cm_total":launch.loc[~launch["is_night"],"variable_cm"].sum(),"allocated_night_store_cost":0.0,"cm_per_order":day_cm_per_order},
    ])

    # City night CM includes all fixed store-night costs for that city's enabled stores.
    fixed_by_city = enabled.groupby("city_clean").size() * len(night_dates) * costs["night_store_cost_per_store_per_night_inr"]
    city_night = night.groupby("city_clean").agg(orders=("order_id","nunique"), variable_cm=("variable_cm","sum")).join(fixed_by_city.rename("fixed_cost"), how="left").fillna({"fixed_cost":0})
    city_night["cm_per_order"] = (city_night["variable_cm"] - city_night["fixed_cost"]) / city_night["orders"]
    city_night = city_night.reset_index().sort_values("cm_per_order")

    # Customer repeat rate, using unique customers with at least one night order since launch.
    night_counts = night.groupby("customer_id")["order_id"].nunique()
    repeat_rate = (night_counts.ge(2).mean() * 100) if len(night_counts) else np.nan

    # Refund rates are linked back to original orders and use absolute refunded GMV.
    refund_group = launch.groupby("is_night").agg(gmv=("gmv","sum"))
    refund_group["refunded_gmv"] = launch.groupby("is_night")["refund_gmv"].sum()
    refund_group["refund_rate_pct"] = refund_group["refunded_gmv"] / refund_group["gmv"] * 100
    refund_rate = pd.DataFrame([
        {"period":"Night","gmv":refund_group.loc[True,"gmv"],"refunded_gmv":refund_group.loc[True,"refunded_gmv"],"refund_rate_pct":refund_group.loc[True,"refund_rate_pct"]},
        {"period":"Day","gmv":refund_group.loc[False,"gmv"],"refunded_gmv":refund_group.loc[False,"refunded_gmv"],"refund_rate_pct":refund_group.loc[False,"refund_rate_pct"]},
    ])

    # Experiment: intention-to-treat, include every assigned user (including zero orders).
    assignment["experiment_group"] = assignment["experiment_group"].str.lower().str.strip()
    user_night = night.groupby("customer_id")["order_id"].nunique().rename("night_orders")
    exp = assignment.merge(user_night, left_on="customer_id", right_index=True, how="left")
    exp["night_orders"] = exp["night_orders"].fillna(0)
    exp_summary = exp.groupby("experiment_group")["night_orders"].agg(["count","mean","std"]).reset_index()
    free = exp.loc[exp["experiment_group"].eq("free_delivery"), "night_orders"].to_numpy()
    control = exp.loc[exp["experiment_group"].eq("control"), "night_orders"].to_numpy()
    lift = (free.mean() / control.mean() - 1) * 100 if control.mean() else np.nan
    test = stats.ttest_ind(free, control, equal_var=False, nan_policy="omit")
    diff = free.mean() - control.mean()
    se = np.sqrt(free.var(ddof=1)/len(free) + control.var(ddof=1)/len(control))
    ci_low, ci_high = diff - 1.96*se, diff + 1.96*se

    audit.update({
        "analysis_launch_date_ist": str(LAUNCH.date()),
        "analysis_last_order_date_ist": str(launch["order_date"].max().date()),
        "launch_delivered_orders": int(len(launch)),
        "launch_night_orders": int(len(night)),
        "launch_day_orders": int(len(day)),
        "night_enabled_stores": int(len(enabled)),
        "calendar_nights_in_scope": int(len(night_dates)),
        "store_nights_including_zero_order_nights": int(store_nights),
        "total_night_store_fixed_cost_inr": float(fixed_cost_total),
    })

    # Pre-period balance checks and sample-ratio diagnostic.
    pre = d.loc[d["created_at_ist"].lt(LAUNCH)].groupby("customer_id").agg(
        pre_orders=("order_id", "nunique"), pre_gmv=("gmv", "sum")
    )
    pre_exp = assignment.merge(pre, left_on="customer_id", right_index=True, how="left").fillna({"pre_orders":0, "pre_gmv":0})
    pre_stats = {}
    for metric in ["pre_orders", "pre_gmv"]:
        a = pre_exp.loc[pre_exp["experiment_group"].eq("free_delivery"), metric].to_numpy()
        b = pre_exp.loc[pre_exp["experiment_group"].eq("control"), metric].to_numpy()
        pre_stats[metric] = {
            "free_delivery_mean": float(a.mean()), "control_mean": float(b.mean()),
            "welch_p_value": float(stats.ttest_ind(a, b, equal_var=False).pvalue)
        }
    group_post = night.merge(assignment[["customer_id","experiment_group"]], on="customer_id", how="left").groupby("experiment_group").agg(
        night_orders=("order_id","nunique"), gmv=("gmv","sum"), discounts=("discount","sum"),
        delivery_fees=("delivery_fee","sum"), variable_cm=("variable_cm","sum"),
        unique_ordering_users=("customer_id","nunique")
    ).reset_index()
    group_sizes = assignment["experiment_group"].value_counts().to_dict()
    group_post["variable_cm_per_assigned_user"] = group_post.apply(
        lambda row: row["variable_cm"] / group_sizes[row["experiment_group"]], axis=1
    )
    observed = exp["experiment_group"].value_counts()
    srm_chi2 = ((observed - len(exp)/2)**2 / (len(exp)/2)).sum()
    srm_p = float(stats.chi2.sf(srm_chi2, df=1))

    metrics = {
        "audit": audit,
        "city_net_gmv": city_gmv.to_dict(orient="records"),
        "night_share_pct": night_share,
        "aov": aov.to_dict(orient="records"),
        "on_time": ontime.to_dict(orient="records"),
        "contribution_margin": cm_summary.to_dict(orient="records"),
        "city_night_cm": city_night.to_dict(orient="records"),
        "night_repeat_rate_pct": repeat_rate,
        "refund_rate": refund_rate.to_dict(orient="records"),
        "experiment": {
            "groups": exp_summary.to_dict(orient="records"),
            "free_delivery_mean_orders_per_user": float(free.mean()),
            "control_mean_orders_per_user": float(control.mean()),
            "relative_lift_pct": float(lift),
            "absolute_difference_orders_per_user": float(diff),
            "welch_t_statistic": float(test.statistic),
            "welch_p_value": float(test.pvalue),
            "approx_95ci_difference_low": float(ci_low),
            "approx_95ci_difference_high": float(ci_high),
            "assigned_users": int(len(exp)),
            "pre_period_balance": pre_stats,
            "sample_ratio_mismatch_chi2_p_value": srm_p,
            "post_period_group_outcomes": group_post.to_dict(orient="records"),
        }
    }
    # Persist analytical tables
    city_gmv.to_csv(OUT/"city_net_gmv.csv", index=False)
    aov.to_csv(OUT/"aov.csv", index=False)
    ontime.to_csv(OUT/"on_time.csv", index=False)
    cm_summary.to_csv(OUT/"contribution_margin.csv", index=False)
    city_night.to_csv(OUT/"city_night_cm.csv", index=False)
    refund_rate.to_csv(OUT/"refund_rate.csv", index=False)
    exp_summary.to_csv(OUT/"experiment_summary.csv", index=False)
    (OUT/"metrics.json").write_text(json.dumps(metrics, indent=2, default=str))
    launch.to_csv(OUT/"launch_orders.csv.gz", index=False, compression="gzip")
    return metrics, launch, exp

if __name__ == "__main__":
    m, _, _ = compute_analysis()
    print(json.dumps(m, indent=2, default=str))
