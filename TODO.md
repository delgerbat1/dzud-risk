# TODO

## Phase 0: Setup (Nov 2026)
- [x] Feasibility research
- [x] Check macOS version (26.6)
- [x] GitHub account (delgerbat1)
- [x] git (2.50.1)
- [x] Claude Code (2.1.330)
- [x] Python (3.15.2)
- [x] Project folder + starter files
- [x] Python virtual environment (.venv, Python 3.15.2)
- [x] Create GitHub repo `dzud-risk` (private for now) and upload (2026-11-20)
- [ ] Log in to Claude Code from this folder

## Phase 1: Livestock panel (Dec 2026 break)
- [x] Test whether the NSO PxWeb API works (yes, 2026-11-20; scripts/01_test_download.py)
- [x] Download counts (021V1), losses (029V1), disease deaths (013V3) - soum/aimag, all years (2026-11-20)
- [ ] Search for soum-level losses before 2012 (old NSO database, aimag yearbooks)
- [ ] Find herder household table
- [x] English + Mongolian names for all places (data/processed/places.csv)
- [x] Build soum panel 2012-2025 and aimag panel 1971-2025 (scripts/03_build_panels.py)
- [x] Crosswalk: NSO soum codes to boundary map (339/341; D8)
- [x] Codebook (docs/codebook.csv, scripts/08_make_codebook.py)
- [x] Mongolian terms checked against NSO's Mongolian exports; all three tables verified, 0 differences (D13)
- [x] Missing-data rules and analysis flags (D10)
- [x] Reproduce official national totals (2021-2023 exact; 2024 revised since first release, D5)
- [x] Audit: units, joins, missing values (D10, D15)

## Phase 2: Climate merge
- [x] Weather download script (scripts/06_download_climate.py, D9)
- [x] Monthly ERA5-Land download 1970-2025 (6 requests; D14)
- [x] Run scripts/07_build_weather.py on the Mac (2026-11-23; re-run once more after moving unused files - results should be identical)
- [x] Winter weather summary + merge script for soums and aimags (scripts/07_build_weather.py)
- [ ] Climate check vs published source (Rule 1)
- [x] First look and Phase 2 audit (scripts/09_first_look.py, D15)
- [x] Draft map with weather layers (outputs/draft_map.html)
- [x] README
- [x] Licence, AI-use statement, citation file (D19); licences confirmed 2026-11-28
- [ ] Make repo public; connect Zenodo; create a release -> DOI (December break)

## Website
- [x] First version built privately: `python3 scripts/11_build_site.py` (D21)
- [ ] Delgerbat: check the Mongolian subtitle and the "About" wording (it speaks in your voice)
- [ ] December: publish `site/` on GitHub Pages after the repo goes public (Pages only serves root or docs/ directly, so we will use a small Actions workflow; set up together)
- [ ] Later: add basis-risk map and charts once Phase 3 triggers are final

## Phase 3: species (D22)
- [x] Species basis-risk script: `python3 scripts/12_species_basis_risk.py`
- [x] Sensitivity check: MIN_HERD 500 and 2,000 (robust except camels)
- [x] Delgerbat: decide what matters most -> missed payouts are worse (D23), Option B (D24), Y = 60% (D25)
- [x] Run the chosen rule by region and species; make charts (D26)
- [x] Early-trigger test: what is known by 1 Oct / 1 Dec / 1 Jan (D27)
- [ ] Put the early-trigger result on the website
- [x] Check why the rules work worse before 2012 (D28: summer-rain link only since 2012; older dzuds were cold winters)
- [x] Full audit + robustness (D29, 18_audit.py: 0 fail)
- [ ] Delgerbat (optional): ask NSO about the 1993 and end-2011-2013 inconsistencies (L20)
- [ ] Test the D28 explanations: herd size, pre-1990 fodder reserves, early rain data quality
- [x] Add basis-risk results to the website
- [ ] Delgerbat: read the introduction of Jensen, Barrett & Mude (2016) and the gogo.mn "зуд зунаас" article

## Practice (Delgerbat)
- [ ] Write 3 sentences, no notes: what is basis risk, and what did 2022/23 vs 2023/24 show? Send to Claude for feedback

## Phase 3 notes
- [x] First pass on insurance scheme sources (docs/insurance_scheme_notes.md)
- [ ] Delgerbat: check the Mongolian sources in docs/insurance_scheme_notes.md (translations, numbers, UNVERIFIED items)
- [x] First test of April-May (D16): little effect at soum level; cold spring may matter
- [ ] Phase 3: add pasture condition (MODIS NDVI) and herd size relative to pasture as candidate explanations
- [x] Extra monthly ERA5-Land: soil moisture + snow density 1970-2025 (D17)
- [ ] (Postponed, D18) Daily ERA5-Land for 2022/23 and 2023/24, Nov-May (scripts/06e): only if Phase 3 needs it
- [x] Basis-risk engine with example triggers (scripts/10_basis_risk.py, D20)
- [x] requirements.txt and scripts/run_all.py (one command rebuilds everything)
- [ ] Delgerbat: design the final 3-4 weather triggers (Phase 3) and a fair rule for choosing thresholds
- [ ] Species-level analysis (sheep/goats vs cattle/horses/camels)
