# Local verification (no GitHub Actions and no payment method)

Run these commands from the repository root. No cloud subscription is needed.

## Windows PowerShell

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest -q
python -m ruff check src tests scripts
python scripts/build_portfolio_preview.py --verify
```

If you use a different compatible Python version, replace `py -3.11` with your executable. To avoid changing the PowerShell execution policy, call `.\.venv\Scripts\python.exe` instead of activating.

## Linux or macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -e '.[dev]'
python -m pytest -q
python -m ruff check src tests scripts
python scripts/build_portfolio_preview.py --verify
```

If you have `make`, use `make verify-local` after installing dependencies.

## What these checks mean

- `pytest` covers transformations, data quality, SEC annual and comparative periods, BLS month bounds, SQL ratio edge cases, and repeatable synthetic pipeline output.
- `ruff` performs static linting; this is distinct from the test suite.
- `--verify` reruns the offline demo and checks three committed SVG previews and `examples/preview_manifest.json` byte-for-byte against freshly generated outputs. Changes to demo logic may require `--write` followed by a reviewed change to the published assets.
- None of these tests uses a live SEC or BLS API, a Power BI Desktop instance, or an enterprise cloud warehouse.

## Limitations

The live SEC/BLS API integrations and Power BI Desktop report were not exercised by these offline checks. Source-data freshness, rate limits, corporate fiscal-calendar definitions, access control, end-to-end transactional rollback and production financial reconciliation require separate testing.
