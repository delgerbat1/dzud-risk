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
- [ ] Crosswalk: NSO soum codes to boundary map (HDX / NSO 2021)
- [ ] Codebook
- [ ] Reproduce 2024 national total (57,647.9 thousand head)
- [ ] Audit: units, joins, missing values

## Phase 2: Climate merge
- [ ] Pull Open-Meteo data per soum
- [ ] Aggregate to winters; merge
- [ ] Codebook, README, publish repo, Zenodo DOI
