"""Reliability and reporting regressions for offline financial analytics."""

from pathlib import Path
import sqlite3

import pandas as pd
import pytest

from financial_analytics.config import Company, MacroSeries, MetricDefinition
from financial_analytics.demo import make_demo_bls_payload, make_demo_sec_payload
from financial_analytics.pipeline import build_from_payloads, run_demo
from financial_analytics.quality import financial_quality_report, macro_quality_report
from financial_analytics.transform.bls import transform_bls_response
from financial_analytics.transform.sec import transform_company_facts
from financial_analytics.config import load_companies, load_macro_series, load_metrics

ROOT = Path(__file__).resolve().parents[1]
COMPANY = Company(1, "0000000001", "EXAMPLE", "Synthetic", "Demo")
REVENUE = MetricDefinition(1, "revenue", "Revenue", "Income", "USD", "duration", ("Revenues",))
BLS = MacroSeries(1, "CUUR0000SA0", "cpi_u", "CPI", "Index", "Monthly")


def _record(year=2024, **overrides):
    record = {
        "start": f"{year}-01-01", "end": f"{year}-12-31",
        "fy": year, "fp": "FY", "form": "10-K", "filed": f"{year + 1}-02-15",
        "accn": f"filing-{year}", "val": 100.0,
    }
    record.update(overrides)
    return record


def _payload(records):
    return {"facts": {"us-gaap": {"Revenues": {"units": {"USD": records}}}}}


def _run_small(payload, bls_payload, output, warehouse):
    return build_from_payloads(
        {COMPANY.ticker: payload}, bls_payload, [COMPANY], [REVENUE], [BLS],
        2024, 2024, warehouse, ROOT / "sql/schema.sql", ROOT / "sql/marts.sql", output,
    )


def test_sec_comparative_filing_uses_reported_period_year():
    # SEC's 'fy' can identify the filing carrying a comparative period.
    earlier = _record(val=100.0, filed="2025-02-01", accn="original")
    comparative = _record(
        fy=2025, val=110.0, filed="2026-02-01", accn="later-filing"
    )
    frame = transform_company_facts(
        _payload([earlier, comparative]), COMPANY, [REVENUE], 2024, 2024,
    )
    assert len(frame) == 1
    assert frame.loc[0, "fiscal_year"] == 2024
    assert frame.loc[0, "value"] == 110.0
    assert frame.loc[0, "accession_number"] == "later-filing"


def test_non_december_fiscal_year_end_is_included():
    record = _record(start="2023-10-01", end="2024-09-30", fy=2024)
    frame = transform_company_facts(_payload([record]), COMPANY, [REVENUE], 2024, 2024)
    assert len(frame) == 1
    assert frame.loc[0, "period_end"] == "2024-09-30"


def test_nonannual_duration_and_quarterly_form_excluded():
    frame = transform_company_facts(
        _payload([_record(start="2024-10-01"), _record(form="10-Q")]),
        COMPANY, [REVENUE], 2024, 2024,
    )
    assert frame.empty


def test_invalid_bls_months_and_annual_average_are_ignored():
    payload = {"Results": {"series": [{"seriesID": BLS.series_id, "data": [
        {"year": "2024", "period": "M00", "value": "2.0"},
        {"year": "2024", "period": "M14", "value": "2.0"},
        {"year": "2024", "period": "M13", "value": "2.0"},
        {"year": "2024", "period": "M01", "value": "100.0"},
    ]}]}}
    frame = transform_bls_response(payload, [BLS])
    assert frame["observation_date"].tolist() == ["2024-01-01"]


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -float("inf")])
def test_financial_quality_flags_nonfinite_values(value):
    data = pd.DataFrame([{
        "company_key": 1, "fiscal_year": 2024, "metric_key": 1, "value": value
    }])
    report = financial_quality_report(data, [COMPANY], [REVENUE], 2024, 2024)
    row = report.loc[report["check"] == "financial_values_not_null"].iloc[0]
    assert row["status"] == "FAIL"


def test_macro_quality_flags_infinity():
    data = pd.DataFrame([{
        "series_key": 1, "observation_date": "2024-01-01", "value": float("inf")
    }])
    report = macro_quality_report(data)
    assert report.loc[report["check"] == "macro_values_not_null", "status"].iloc[0] == "FAIL"


def test_bad_financial_data_fails_before_creating_warehouse(tmp_path: Path):
    invalid = _record(val=float("nan"))
    with pytest.raises(ValueError, match="Data quality validation failed"):
        _run_small(
            _payload([invalid]), make_demo_bls_payload([BLS], 2024, 2024),
            tmp_path / "output", tmp_path / "warehouse.db",
        )
    assert not (tmp_path / "warehouse.db").exists()
    report = pd.read_csv(tmp_path / "output/financial_quality_report.csv")
    assert "FAIL" in report["status"].values


def test_bad_macro_data_fails_before_overwriting_existing_warehouse(tmp_path: Path):
    db_path = tmp_path / "warehouse.db"
    output = tmp_path / "output"
    valid = make_demo_bls_payload([BLS], 2024, 2024)
    _run_small(_payload([_record()]), valid, output, db_path)
    with sqlite3.connect(db_path) as connection:
        previous = connection.execute("SELECT COUNT(*) FROM fact_financial_metric").fetchone()[0]
    invalid = make_demo_bls_payload([BLS], 2024, 2024)
    invalid["Results"]["series"][0]["data"][0]["value"] = "inf"
    with pytest.raises(ValueError, match="Data quality validation failed"):
        _run_small(_payload([_record()]), invalid, output, db_path)
    with sqlite3.connect(db_path) as connection:
        assert connection.execute("SELECT COUNT(*) FROM fact_financial_metric").fetchone()[0] == previous


def test_demo_rerun_preserves_row_counts_and_mart_measures(tmp_path: Path):
    companies = load_companies(ROOT / "config/companies.yaml")
    metrics = load_metrics(ROOT / "config/sec_metrics.yaml")
    macro = load_macro_series(ROOT / "config/macro_series.yaml")
    kw = dict(
        companies=companies, metrics=metrics, macro_series=macro,
        start_year=2021, end_year=2025,
        warehouse_path=tmp_path / "warehouse.db",
        schema_path=ROOT / "sql/schema.sql", marts_path=ROOT / "sql/marts.sql",
        output_dir=tmp_path / "output",
    )
    first = run_demo(**kw)
    second = run_demo(**kw)
    assert first == second
    with sqlite3.connect(kw["warehouse_path"]) as connection:
        assert connection.execute("SELECT COUNT(*) FROM fact_financial_metric").fetchone()[0] == 240
        assert connection.execute("SELECT COUNT(*) FROM fact_macro_indicator").fetchone()[0] == 120
        rows = connection.execute("SELECT revenue_growth_yoy FROM mart_company_yearly WHERE ticker = 'AAPL' AND fiscal_year = 2021").fetchone()
        assert rows[0] is None
        profitability = connection.execute("SELECT profit_margin FROM mart_company_yearly WHERE ticker = 'AAPL' AND fiscal_year = 2025").fetchone()[0]
        assert profitability == pytest.approx(0.144)
