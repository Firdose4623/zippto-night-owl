
import json
from pathlib import Path
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "processed"

@pytest.fixture(scope="module")
def metrics():
    return json.loads((DATA / "metrics.json").read_text())

def test_cleaned_delivered_population(metrics):
    d = pd.read_csv(DATA / "clean_delivered_orders.csv")
    assert len(d) == 316_981
    assert d["order_id"].is_unique
    assert set(d["status"].unique()) == {"DELIVERED"}
    assert d["created_at_ist"].notna().all()
    assert set(d["city_clean"].unique()) == {"Bengaluru","Mumbai","Gurugram","Hyderabad"}

def test_data_quality_audit(metrics):
    a = metrics["audit"]
    assert a["raw_rows"] == 340_249
    assert a["duplicate_order_rows_removed"] == 3_702
    assert a["test_rows_removed_after_dedup"] == 900
    assert a["utc_stamped_raw_rows"] == 102_224
    assert a["timestamp_parse_failures_after_dedup"] == 0
    assert a["refund_rows_after_dedup"] == a["refund_rows_linked_to_delivered_orders"]

def test_night_store_cost_includes_zero_order_store_nights(metrics):
    a = metrics["audit"]
    assert a["store_nights_including_zero_order_nights"] == 896
    assert a["total_night_store_fixed_cost_inr"] == pytest.approx(2_060_800)

def test_economics_and_experiment(metrics):
    cm = {x["period"]:x["cm_per_order"] for x in metrics["contribution_margin"]}
    assert cm["Night"] == pytest.approx(-21.5217745, abs=0.01)
    assert cm["Day"] == pytest.approx(97.1742779, abs=0.01)
    e = metrics["experiment"]
    assert e["assigned_users"] == 42_000
    assert e["relative_lift_pct"] == pytest.approx(14.855, abs=0.01)
    assert e["welch_p_value"] < 0.001
    assert e["approx_95ci_difference_low"] > 0
