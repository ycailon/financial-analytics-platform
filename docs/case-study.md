# Case study: Reproducible financial reporting from public APIs

**Independent engineering portfolio demonstration — Python, SQL, financial-data quality and Power BI-ready exports**

> All financial results shown in the charts are **synthetic**. The demonstration uses public-company names and configuration identifiers for pipeline testing, but **the amounts and ratios are fictional**. This is not a commissioned client engagement, financial analysis of those issuers, or a validated Power BI report.

## The business problem

Finance teams frequently combine inconsistent corporate reporting concepts, economic indicators and spreadsheet extracts. Without standardized definitions, source evidence or data-quality checks, a number can appear trustworthy in a dashboard while its origin or reporting period is unclear.

The goal of this demonstration is to show a repeatable ingestion-to-reporting process, rather than a visualization with opaque Power Query logic.

## Solution architecture

1. Fetch SEC Company Facts XBRL JSON and BLS public time-series JSON for a live run, or generate a fully offline synthetic fixture for the demo.
2. Normalize the selected US-GAAP concepts into configured canonical financial metrics, retaining SEC source concept, filing date and accession number.
3. Transform monthly CPI-U and unemployment observations into a separate macro fact table.
4. Report duplicates, invalid amounts and coverage gaps before replacing warehouse facts; block a run on structural `FAIL` checks while preserving `WARN` coverage statuses.
5. Load SQLite dimensions and facts, then use SQL views for annual company performance and monthly macroeconomic context.
6. Export CSV datasets and a draft Power BI semantic model specification for a BI analyst to validate in Power BI Desktop.

See [architecture](architecture.md), [data contract](data-contract.md), [SQL marts](../sql/marts.sql) and [Power BI setup](../powerbi/README.md).

## Reproducible synthetic example

The local, offline demonstration produces:

| Metric | Synthetic demo output |
|---|---:|
| Configured companies | 6 |
| Annual financial fact rows | 240 |
| Monthly macro fact rows | 120 |
| Company-year SQL mart rows | 30 |
| Quality results | 22 PASS, 0 WARN, 0 FAIL |

The test range is 2021–2025. Those checks are intentionally satisfied by generated data; **they do not imply that real SEC/BLS feeds always have complete coverage**.

![Synthetic revenue trend](assets/revenue-trend-synthetic.svg)

![Synthetic profitability comparison](assets/profitability-comparison-synthetic.svg)

![Synthetic quality-check summary](assets/data-quality-synthetic.svg)

The charts and [machine-readable manifest](../examples/preview_manifest.json) are built from actual Python + SQL outputs, not manually invented graphic values. Run:

```bash
python scripts/build_portfolio_preview.py --verify
```

## Engineering decisions that matter to a client

- **Traceable numbers:** Annual facts retain the original SEC filing reference and mapped concept.
- **Safer refreshes:** Data-quality `FAIL` states abort *before* the SQLite warehouse's fact tables are replaced.
- **Consecutive-year YoY:** An annual growth rate is omitted when the immediately preceding year is missing.
- **Different reporting grains:** Company results follow annual financial-reporting period ends; macro indicators remain monthly calendar observations.
- **Testable offline:** The demonstration and visual artifacts can be regenerated without credentials, paid cloud services or API requests.

## Scope and limitations

The repository supports a small canonical metric set and 10-K/10-K/A annual facts, not a production-grade financial restatement ledger. For the current portfolio model, `fiscal_year` is keyed to the **calendar year of the reported period end**. That does not always equal an issuer's formal fiscal-year label; this must be reconciled to the issuer's reporting calendar before real financial decisions.

The mapping favors a configured US-GAAP concept before using filing date to choose a later observation. It does not resolve all company-specific extension tags, amended filing conflicts or corporate restatements. Real data may have missing years, different fiscal year-ends or incompatible definitions.

The SQL economic context aligns by year for comparison only. It **does not establish causality** between inflation/unemployment and company performance. The Power BI documents are an implementation plan, **not a validated PBIX/PBIP report**.

Pipeline records are replaced in the current SQLite warehouse. If validation succeeds but a downstream database or export error occurs, this example does not guarantee a full transactional rollback across all outputs. Production hardening would need transactional staging, run IDs, observability and retention policies.

## Possible scoped consulting work

For an authorized client environment, a first engagement could include documenting source contracts, defining common financial metrics, building a validated ingestion pipeline, publishing SQL marts, and delivering an auditable reporting model and handover.

**Source code:** [Financial Analytics Platform](https://github.com/ycailon/financial-analytics-platform)  
**Author:** [Ysmael Cailon](https://github.com/ycailon)
