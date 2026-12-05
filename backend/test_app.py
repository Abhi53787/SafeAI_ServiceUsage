from app import RAW, RECORDS, DUPLICATES, filtered, summary

def test_dataset_cleaning_preserves_raw_and_deduplicates_analysis():
    assert len(RAW) == 241
    assert len(RECORDS) == 240
    assert DUPLICATES == 1

def test_filters_and_summary_exclude_unresolved_service():
    rows = filtered(service="search")
    assert len(rows) == 30
    assert summary(rows)["total_requests"] == sum(r["requests"] for r in rows)

def test_null_latency_and_negative_cost_are_field_level_exclusions():
    rows = filtered(service="search")
    metrics = summary(rows)
    assert metrics["total_requests"] == sum(r["requests"] for r in rows)
    assert metrics["total_cost_usd"] == round(sum(r["cost_usd"] for r in rows if r["cost_usd"] >= 0), 2)
    assert metrics["average_daily_p95_ms"] is not None

def test_search_degradation_is_detected():
    from app import alerts
    assert any(a["service"] == "search" for a in alerts())
