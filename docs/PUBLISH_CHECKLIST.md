# December publishing checklist (do in this order)

UPDATE 2026-12-22 (D84): the website is now hosted on Cloudflare Pages at https://zud.pages.dev/ (free), built from this repo's site/ folder on every push to main. The repo can be made private at any time; GitHub Pages and GitHub Pro are no longer needed. Parts of the list below about GitHub Pages are kept for the record.

Decide first (Delgerbat, 2026-12-22):
- [ ] Anonymous or named? The address https://delgerbat1.github.io/dzud-risk/ shows your GitHub username, and a Zenodo DOI needs a creator name. For anonymity: a second GitHub account or organisation with a neutral name (e.g. "dzud-data"), or a custom domain.
- [ ] Which repo is public: this whole repo (code, data, docs), or a separate site-only repo.
- [ ] Then set SITE_URL in scripts/11_build_site.py to the final address (ending in "/"), run `python3 scripts/11_build_site.py`, commit.

Before (one sitting, about 1 hour):
- [ ] `python3 scripts/18_audit.py` shows 0 FAIL
- [ ] Re-read README, LIMITATIONS, AI_USE, LICENSE; check the Mongolian subtitle and "About" text on the site
- [ ] Search the repo for anything private (no internship data, no API keys): ~/.cdsapirc is NOT in the repo; data/raw/era5land is ignored
- [ ] Commit and sync

1. Make the repo public: GitHub > dzud-risk > Settings > General > Danger Zone > Change visibility > Public.
2. Website: Settings > Pages > Source: GitHub Actions. Then Actions > "Publish website" > Run workflow. The site appears at https://delgerbat1.github.io/dzud-risk/ (check it opens; the map and links work).
3. Zenodo DOI: log in at zenodo.org with GitHub > Account > GitHub > switch dzud-risk ON. Then on GitHub: Releases > Draft a new release > tag v1.0.0 > title "v1.0.0: first public dataset" > Publish. Zenodo reads .zenodo.json and creates a DOI within minutes.
4. Put the DOI badge in README and the DOI in CITATION.cff (I will do this with you).
5. Update the site footer with the DOI and rebuild (scripts/11_build_site.py), commit, run the website workflow again.

Note: Zenodo records are permanent. Anything in v1.0.0 stays public forever, so do step "Before" carefully.
