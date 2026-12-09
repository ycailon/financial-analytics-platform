# Unified portfolio website — development and publishing

This public portfolio currently lives in `docs/` within `ycailon/financial-analytics-platform`, as an interim host only. A dedicated public `ycailon.github.io` repository is the recommended permanent home. Each of the six engineering projects remains independently maintained.

## Preview locally

No package manager, build system, cloud token or paid service is required:

```bash
python -m http.server 8000 --directory docs
```

Open `http://localhost:8000/`. Visual previews use public SVGs from the source project repositories and require an internet connection, but the pages, search and filtering do not.

## Evidence links

For each project, the green **Reproducible evidence** panel links to an actual committed JSON demo summary/report. The separate **Reproduce locally** link opens that project's `docs/local-testing.md`. All files were checked for existence on their public repositories before linking them.

These reports contain synthetic/fictional examples only; they are not client results, production performance claims, or externally verified audits.

## Publishing from this temporary repository

After merging the change, open `https://github.com/ycailon/financial-analytics-platform/settings/pages` and select **Deploy from a branch**, **main**, **/docs**, then **Save**. The project site URL, if GitHub Pages is enabled and publishing succeeds, is:

```text
https://ycailon.github.io/financial-analytics-platform/
```

Pages administration must be configured in GitHub; committing the files alone does not activate public hosting.

## Recommended permanent move to a standalone portfolio repository

1. On your personal GitHub account `ycailon`, create a new **public** repository named exactly `ycailon.github.io`.
2. Copy these **five static site files** to the repository root: `docs/index.html`, `docs/styles.css`, `docs/app.js`, `docs/favicon.svg`, `docs/.nojekyll`.
3. Configure its **Settings → Pages** source as **Deploy from a branch**, branch **main**, folder **/(root)**.
4. When publishing completes, verify `https://ycailon.github.io/`, all six case-study links, evidence links, the filters, and image previews on mobile and desktop.
5. Update any Facebook, professional-profile or résumé links to the new address. Keep the old site during the transition, then optionally replace its homepage with a redirect once the new site is verified.

The financial analytics preview now uses an explicit public asset URL rather than a local `./assets/` path, so no charts have to be copied during migration. No proprietary data, paid CI setup or custom workflow is necessary.

**Note:** Creation of the new repository and activation of GitHub Pages are account-level operations. This repository's website files cannot create that separate repository by themselves.

## Maintenance

Project cards live in `index.html`, with stable project IDs, evidence URLs, tech stacks and category tags. When adding projects, update category counts and visible index totals. Assets are loaded from their original public repositories so project implementations remain independent.

## Scope

This site is an independently developed demonstration. Figures, charts and inputs are synthetic/fictional, and no commissioned client engagements or production deployments are implied. No data-pipeline or reporting logic changes are part of this website feature.
