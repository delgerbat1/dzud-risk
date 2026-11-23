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
- [ ] Delgerbat: check Mongolian terms marked UNVERIFIED in docs/codebook.csv against NSO's Mongolian tables
- [x] Missing-data rules and analysis flags (D10)
- [ ] Reproduce 2024 national total (57,647.9 thousand head)
- [ ] Audit: units, joins, missing values

## Phase 2: Climate merge
- [x] Weather download script (scripts/06_download_climate.py, D9)
- [ ] Full weather download for 339 soums (running 2026-11-22)
- [x] Winter weather summary + merge script (scripts/07_build_weather.py)
- [ ] Climate check vs published source (Rule 1)
- [ ] First look: deaths vs weather
- [ ] Pull Open-Meteo data per soum
- [ ] Aggregate to winters; merge
- [x] Codebook (docs/codebook.csv, scripts/08_make_codebook.py)
- [ ] Delgerbat: check Mongolian terms marked UNVERIFIED in docs/codebook.csv against NSO's Mongolian tables
- [x] Missing-data rules and analysis flags (D10), README, publish repo, Zenodo DOI
