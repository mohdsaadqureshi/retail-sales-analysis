import sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from analysis import clean_data, build_summaries


def sample():
    return pd.DataFrame({
        "order_id": [1, 2, 2, 3],
        "date": ["2025-01-01", "2025-01-02", "2025-01-02", "2025-01-03"],
        "region": ["North", None, None, "South"],
        "category": ["Electronics", "Clothing", "Clothing", "Home"],
        "quantity": [2, 1, 1, -1],
        "unit_price": [100, 50, 50, 20],
        "discount": [0, .1, .1, 0],
        "profit": [20, 10, 10, 2],
    })


def test_cleaning_removes_duplicate_and_invalid_quantity():
    cleaned, rejected, audit = clean_data(sample())
    assert len(cleaned) == 2
    assert len(rejected) == 1
    assert audit["exact_duplicates_removed"] == 1
    assert audit["missing_regions_filled"] == 1
    assert "Unknown" in cleaned["region"].values


def test_revenue_and_margin_calculation():
    cleaned, _, _ = clean_data(sample())
    assert cleaned.iloc[0]["revenue"] == 200
    category, region, discount, monthly = build_summaries(cleaned)
    assert round(category.loc["Electronics", "margin_pct"], 2) == 10.0
    assert len(monthly) == 1
