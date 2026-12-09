"""Build and verify vector charts from the real offline pipeline outputs.

Only synthetic data is used. No external APIs, Power BI Desktop, or CI required.
"""

from __future__ import annotations

import argparse
import json
from html import escape
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from financial_analytics.config import load_companies, load_macro_series, load_metrics
from financial_analytics.pipeline import run_demo

ROOT = Path(__file__).resolve().parents[1]
YEARS = range(2021, 2026)
TARGETS = {
    "revenue": ROOT / "docs/assets/revenue-trend-synthetic.svg",
    "profit": ROOT / "docs/assets/profitability-comparison-synthetic.svg",
    "quality": ROOT / "docs/assets/data-quality-synthetic.svg",
    "manifest": ROOT / "examples/preview_manifest.json",
}


def _svg(elements: str, heading: str, description: str) -> str:
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 420" '
        'role="img" aria-labelledby="title desc">\n'
        f'<title id="title">{escape(heading)}</title>\n'
        f'<desc id="desc">{escape(description)}</desc>\n'
        '<rect width="940" height="420" rx="24" fill="#101b2a"/>\n'
        f'<text x="38" y="48" font-size="25" font-family="Arial,sans-serif" '
        f'fill="#f3f7fa" font-weight="700">{escape(heading)}</text>\n'
        '<text x="38" y="78" font-size="14" font-family="Arial,sans-serif" '
        'fill="#ffdc97">SYNTHETIC DATA · NOT ACTUAL COMPANY RESULTS</text>\n'
        f'{elements}\n'
        '<text x="38" y="391" font-size="13" font-family="Arial,sans-serif" '
        'fill="#9fb2c3">Generated from the reproducible Python + SQL offline demo</text>\n'
        '</svg>\n'
    )


def _text(x: float, y: float, label: str, size: int = 14,
          fill: str = "#d2dee9", anchor: str = "start") -> str:
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" '
        'font-family="Arial,sans-serif" '
        f'text-anchor="{anchor}" fill="{fill}">{escape(label)}</text>'
    )


def revenue_chart(mart: pd.DataFrame) -> str:
    labels = {"AAPL": ("Sample company A", "#70d8d3"),
              "MSFT": ("Sample company B", "#ffd28e")}
    subset = mart[mart["ticker"].isin(labels)]
    values = subset["revenue"].astype(float) / 1e9
    floor = max(0, int(values.min() // 20) * 20)
    ceiling = int(values.max() // 20 + 1) * 20
    def y_pos(v: float) -> float:
        return 321 - (v - floor) / (ceiling - floor) * 194

    marks = []
    for k in range(5):
        amount = floor + (ceiling - floor) * k / 4
        y = y_pos(amount)
        marks.append(f'<line x1="110" y1="{y:.1f}" x2="870" y2="{y:.1f}" stroke="#344657"/>')
        marks.append(_text(94, y + 5, f"${amount:.0f}B", 12, anchor="end"))
    for i, year in enumerate(YEARS):
        x = 120 + i * 180
        marks.append(_text(x, 349, str(year), 13, anchor="middle"))
    for ticker, (label, color) in labels.items():
        rows = subset[subset["ticker"] == ticker].sort_values("fiscal_year")
        if rows["fiscal_year"].tolist() != list(YEARS):
            raise ValueError(f"Missing demo years for {ticker}")
        coords = [(120 + i * 180, y_pos(float(v) / 1e9)) for i, v in enumerate(rows["revenue"])]
        points = " ".join(f"{x:.1f},{y:.1f}" for x, y in coords)
        marks.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>')
        marks.extend(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{color}"/>' for x, y in coords)
        legend_y = 105 if ticker == "AAPL" else 105
        legend_x = 515 if ticker == "AAPL" else 700
        marks.append(f'<circle cx="{legend_x}" cy="{legend_y}" r="5" fill="{color}"/>')
        marks.append(_text(legend_x + 12, legend_y + 5, label, 13))
    return _svg("\n".join(marks), "Synthetic annual revenue trend",
                "Two sample series constructed from synthetic records. USD billions, 2021–2025.")


def profit_chart(mart: pd.DataFrame) -> str:
    frame = mart[mart["fiscal_year"] == 2025].sort_values("ticker")
    if len(frame) != 6:
        raise ValueError("Expected six synthetic company rows for 2025")
    marks = []
    for i, (_, row) in enumerate(frame.iterrows()):
        y = 120 + i * 41
        margin = float(row["profit_margin"]) * 100
        bar_width = margin / 20 * 520
        marks.append(_text(56, y + 19, str(row["ticker"]), 14))
        marks.append(f'<rect x="153" y="{y}" width="520" height="24" rx="6" fill="#2a3f4e"/>')
        marks.append(f'<rect x="153" y="{y}" width="{bar_width:.1f}" height="24" rx="6" fill="#70d8d3"/>')
        marks.append(_text(700, y + 19, f"{margin:.1f}%", 14, "#f3f7fa"))
    return _svg("\n".join(marks), "Synthetic profit margin comparison",
                "Demo net income divided by demo revenue for each fictional financial series, 2025.")


def quality_chart(financial: pd.DataFrame, macro: pd.DataFrame) -> tuple[str, dict[str, int]]:
    combined = pd.concat([financial, macro], ignore_index=True)
    counts = {name: int((combined["status"] == name).sum())
              for name in ["PASS", "WARN", "FAIL"]}
    parts = []
    for index, (label, color) in enumerate([("PASS", "#76e0b5"),
                                            ("WARN", "#ffdb88"),
                                            ("FAIL", "#ff9995")]):
        x = 50 + index * 300
        parts.append(f'<rect x="{x}" y="128" width="274" height="200" rx="16" fill="#253449"/>')
        parts.append(_text(x + 137, 223, str(counts[label]), 70, color, "middle"))
        parts.append(_text(x + 137, 274, f"{label} checks", 17, "#e4ecf3", "middle"))
    return _svg("\n".join(parts), "Synthetic data-quality checks",
                "Status counts of financial and BLS macro quality checks for the synthetic demo."), counts


def generate() -> dict[str, str]:
    with TemporaryDirectory(prefix="financial-portfolio-") as tmp:
        output = Path(tmp) / "output"
        summary = run_demo(
            load_companies(ROOT / "config/companies.yaml"),
            load_metrics(ROOT / "config/sec_metrics.yaml"),
            load_macro_series(ROOT / "config/macro_series.yaml"),
            2021, 2025, Path(tmp) / "financial.db",
            ROOT / "sql/schema.sql", ROOT / "sql/marts.sql", output,
        )
        mart = pd.read_csv(output / "powerbi/mart_company_yearly.csv")
        financial = pd.read_csv(output / "financial_quality_report.csv")
        macro = pd.read_csv(output / "macro_quality_report.csv")
        graphic, counts = quality_chart(financial, macro)
        if summary != {"companies_configured": 6, "companies_loaded": 6,
                       "financial_fact_rows": 240, "macro_fact_rows": 120}:
            raise ValueError(f"Unexpected demo summary: {summary}")
        if len(mart) != 30:
            raise ValueError(f"Unexpected analytical mart length: {len(mart)}")
        manifest = {
            "data_classification": "synthetic_offline_demo",
            "financial_fact_rows": summary["financial_fact_rows"],
            "macro_fact_rows": summary["macro_fact_rows"],
            "company_year_rows": len(mart),
            "years": [2021, 2022, 2023, 2024, 2025],
            "quality_checks": counts,
            "charts": ["revenue", "profit", "quality"],
        }
        return {
            "revenue": revenue_chart(mart),
            "profit": profit_chart(mart),
            "quality": graphic,
            "manifest": json.dumps(manifest, indent=2) + "\n",
        }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Write checked-in preview assets")
    parser.add_argument("--verify", action="store_true", help="Compare checked-in assets to live demo output")
    args = parser.parse_args()
    if args.write == args.verify:
        parser.error("Choose exactly one of --write or --verify")
    content = generate()
    for name, data in content.items():
        path = TARGETS[name]
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(data, encoding="utf-8")
        elif path.read_text(encoding="utf-8") != data:
            raise AssertionError(f"Published preview is out of sync: {path}")
    print("Synthetic preview assets written." if args.write else
          "All four published synthetic assets match a fresh offline pipeline run.")


if __name__ == "__main__":
    main()
