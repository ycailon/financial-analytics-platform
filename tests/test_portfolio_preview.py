"""Checks published visuals against actual, reproducible offline data."""

import json
import sqlite3
from pathlib import Path
from xml.etree import ElementTree

import pandas as pd
import pytest

from financial_analytics.config import load_companies, load_macro_series, load_metrics
from financial_analytics.demo import make_demo_bls_payload, make_demo_sec_payload
from financial_analytics.pipeline import build_from_payloads, run_demo
from financial_analytics.quality import financial_quality_report
from scripts.build_portfolio_preview import TARGETS, generate

ROOT = Path(__file__).resolve().parents[1]


def test_published_portfolio_previews_match_real_synthetic_demo():
    generated = generate()
    assert set(generated) == set(TARGETS)
    for label, path in TARGETS.items():
        assert path.read_text(encoding="utf-8") == generated[label]
        if label != "manifest":
            ElementTree.fromstring(generated[label])
            assert "SYNTHETIC DATA" in generated[label]
    manifest = json.loads(generated["manifest"])
    assert manifest["data_classification"] == "synthetic_offline_demo"
    assert manifest["company_year_rows"] == 30
    assert manifest["financial_fact_rows"] == 240
    assert manifest["macro_fact_rows"] == 120
    assert manifest["quality_checks"] == {"PASS": 22, "WARN": 0, "FAIL": 0}


def test_missing_company_year_is_coverage_warning_not_silent_success():
    companies = load_companies(ROOT / "config/companies.yaml")
    metrics = load_metrics(ROOT / "config/sec_metrics.yaml")
    frame = pd.DataFrame([{
        "company_key": companies[0].company_key,
        "fiscal_year": 2025,
        "metric_key": 1,
        "value": 1_000_000.0,
    }])
    report = financial_quality_report(frame, companies[:1], metrics, 2024, 2025)
    assert "WARN" in set(report["status"])
    assert "2024" in report.loc[
        report["check"] == "coverage_AAPL_revenue", "detail"
    ].iloc[0]


def test_duplicate_macro_observation_fails_before_warehouse_is_created(tmp_path: Path):
    companies = load_companies(ROOT / "config/companies.yaml")
    metrics = load_metrics(ROOT / "config/sec_metrics.yaml")
    series = load_macro_series(ROOT / "config/macro_series.yaml")
    sec_payloads = {
        company.ticker: make_demo_sec_payload(company, metrics, 2024, 2024)
        for company in companies
    }
    bls = make_demo_bls_payload(series, 2024, 2024)
    first = bls["Results"]["series"][0]["data"][0]
    bls["Results"]["series"][0]["data"].append(dict(first))
    warehouse = tmp_path / "financial.db"
    with pytest.raises(ValueError, match="Data quality validation failed"):
        build_from_payloads(
            sec_payloads, bls, companies, metrics, series, 2024, 2024,
            warehouse, ROOT / "sql/schema.sql", ROOT / "sql/marts.sql", tmp_path / "output",
        )
    assert not warehouse.exists()


def test_zero_denominators_use_null_ratios_and_macro_context_has_60_months(tmp_path: Path):
    companies = load_companies(ROOT / "config/companies.yaml")
    metrics = load_metrics(ROOT / "config/sec_metrics.yaml")
    series = load_macro_series(ROOT / "config/macro_series.yaml")
    warehouse = tmp_path / "financial.db"
    run_demo(
        companies, metrics, series, 2021, 2025, warehouse,
        ROOT / "sql/schema.sql", ROOT / "sql/marts.sql", tmp_path / "output",
    )
    with sqlite3.connect(warehouse) as connection:
        assert connection.execute("SELECT COUNT(*) FROM mart_macro_monthly").fetchone()[0] == 60
        assert connection.execute("SELECT COUNT(*) FROM mart_company_economic_context").fetchone()[0] == 30
        first = connection.execute("SELECT inflation_yoy FROM mart_macro_monthly ORDER BY observation_date LIMIT 1").fetchone()[0]
        assert first is None
        connection.execute("UPDATE fact_financial_metric SET value = 0 WHERE company_key=1 AND fiscal_year=2025 AND metric_key=1")
        row = connection.execute("SELECT profit_margin, operating_margin, revenue_growth_yoy FROM mart_company_yearly WHERE ticker='AAPL' AND fiscal_year=2025").fetchone()
        assert row[0] is None
        assert row[1] is None
        assert row[2] == pytest.approx(-1.0)


def test_yoy_growth_requires_consecutive_years(tmp_path: Path):
    companies = load_companies(ROOT / "config/companies.yaml")
    metrics = load_metrics(ROOT / "config/sec_metrics.yaml")
    series = load_macro_series(ROOT / "config/macro_series.yaml")
    warehouse = tmp_path / "financial.db"
    run_demo(
        companies, metrics, series, 2021, 2025, warehouse,
        ROOT / "sql/schema.sql", ROOT / "sql/marts.sql", tmp_path / "output",
    )
    with sqlite3.connect(warehouse) as connection:
        connection.execute(
            "DELETE FROM fact_financial_metric WHERE company_key=1 AND fiscal_year=2024"
        )
        row = connection.execute(
            "SELECT revenue_growth_yoy, net_income_growth_yoy "
            "FROM mart_company_yearly WHERE ticker='AAPL' AND fiscal_year=2025"
        ).fetchone()
    assert row == (None, None)
