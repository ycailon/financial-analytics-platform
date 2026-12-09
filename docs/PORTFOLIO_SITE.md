# Unified portfolio website

This repository temporarily hosts the **consolidated public portfolio landing page** in `docs/index.html`. It does not replace any project implementation or its existing documentation. The page links to six separately maintained public repositories and their own case studies.

## Local preview

No Node packages, network API keys, backend or build tool are required.

```bash
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000/`. External SVG previews are served from each **public** source repository and require internet; the financial analytics preview is local. Filtering and search operate entirely in the browser.

## Publish with GitHub Pages

1. Merge the portfolio site change into `main`.
2. Open **Settings → Pages** in `ycailon/financial-analytics-platform`.
3. Set **Source** to **Deploy from a branch**.
4. Select branch **main**, folder **/docs**, then **Save**.

Expected project-site URL after GitHub completes publication:

```text
https://ycailon.github.io/financial-analytics-platform/
```

GitHub Pages configuration is an account/repository setting: putting files in GitHub does **not** automatically enable the public site. No custom GitHub Actions workflows, paid packages or deployment tokens are added.

## Maintenance

Each project card has a direct GitHub source link and a `docs/case-study.md` link. Repository independence is preserved.

To update descriptions, asset URLs or add a repository, modify the project definition used to generate the markup in `docs/index.html` (each article has a stable project ID), keep counts and category tabs in sync, and verify public links and evidence disclosures. Do not imply synthetic outcomes are production results.

## Later move to a dedicated portfolio repository

A cleaner permanent home would be a separate **public** `ycailon.github.io` repository, published from the root, so the site URL becomes `https://ycailon.github.io/`. Copy `docs/index.html`, `docs/styles.css`, `docs/app.js`, `docs/favicon.svg`, and `docs/.nojekyll` to that repo's root. The financial analytics hero chart currently references `./assets/revenue-trend-synthetic.svg`; either copy this SVG or change it to its public raw GitHub URL first.

This move requires creating/configuring the separate repository and is **not** performed here.

## Scope and trust

All six linked repositories are public. Their published case studies and charts describe independent synthetic portfolio demonstrations, not real clients or cloud production deployments. No data processing code was changed for this website.
