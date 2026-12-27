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
- [x] Search for soum-level losses before 2012 - not public (D43); leads: aimag NSO sites, NSO data request, National Reinsurance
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
- [x] Redesign for a general audience: tilted map, play button, plain wording (D31)
- [x] English / Mongolian toggle (D32)
- [x] 3D ger opening, chapters, dots map, personal details removed (D33)
- [ ] Delgerbat: decide whether CITATION.cff / .zenodo.json keep your name (needed for a DOI)
- [ ] Delgerbat: check the Mongolian subtitle and the "About" wording (it speaks in your voice)
- [x] Publishing files ready: .github/workflows/pages.yml (manual), .zenodo.json, docs/PUBLISH_CHECKLIST.md
- [ ] December: follow docs/PUBLISH_CHECKLIST.md
- [x] Later: add basis-risk map and charts once Phase 3 triggers are final (done; v1.0 adds the 2026 threshold map, D73)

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
- [x] Test D28 explanation (a) herd size (D30: supportive, not conclusive)
- [ ] Test D28 explanations (b) pre-1990 fodder reserves and (c) early rain data quality
- [x] Add basis-risk results to the website
- [ ] Delgerbat: read the introduction of Jensen, Barrett & Mude (2016) and the gogo.mn "зуд зунаас" article

## Practice (Delgerbat)
- [ ] Write 3 sentences, no notes: what is basis risk, and what did 2022/23 vs 2023/24 show? Send to Claude for feedback

## Phase 3 notes
- [x] First pass on insurance scheme sources (docs/insurance_scheme_notes.md)
- [ ] Delgerbat: check the Mongolian sources in docs/insurance_scheme_notes.md (translations, numbers, UNVERIFIED items)
- [x] First test of April-May (D16): little effect at soum level; cold spring may matter
- [x] Phase 3: add pasture condition (MODIS NDVI, D46) and herd size relative to pasture (D30) as candidate explanations
- [x] Extra monthly ERA5-Land: soil moisture + snow density 1970-2025 (D17)
- [ ] (Postponed, D18) Daily ERA5-Land for 2022/23 and 2023/24, Nov-May (scripts/06e): only if Phase 3 needs it
- [x] Basis-risk engine with example triggers (scripts/10_basis_risk.py, D20)
- [x] requirements.txt and scripts/run_all.py (one command rebuilds everything)
- [ ] Delgerbat: design the final 3-4 weather triggers (Phase 3) and a fair rule for choosing thresholds
- [ ] Species-level analysis (sheep/goats vs cattle/horses/camels)

## Insurance record (2026-12-10)
- [x] Official insurance uptake by soum, 2010-2025 (NSO API), with checks against published figures (D36)
- [x] Payout reality check: law's formula on our data vs ₮16.8bn paid in 2024 (D36)
- [x] Website chapter "How it has worked", map tab "Families insured", premium in calculator (D37)
- [ ] Delgerbat: read the new Mongolian text in chapter 06 and the map tab
- [ ] Later: ask National Reinsurance whether payouts by soum and year can be shared (would allow a soum-by-soum check)

## Extra analyses (Dec 2026)
- [x] 5% vs 6% threshold replay (scripts/21_threshold_5pct.py, D42)
- [x] Uptake patterns (scripts/22_uptake_patterns.py, D44)
- [x] NDVI download + test scripts, pilot on 2 soums (scripts/23, 24; D45)
- [x] Full NDVI download (2026-12-12; 339 soums x 26 summers)
- [x] NDVI test: adds little as a trigger; useful as context (D46)
- [x] NDVI columns in both panels + codebook (07c, D48)
- [ ] Optional: ask NSO / National Reinsurance for soum mortality 2006-2011 (D43)
- [x] 5% result, uptake and NDVI findings on the website (D50)
- [ ] Delgerbat: read the new Mongolian text (chapters 04, 06, 07, map tab, footer) - D50
- [ ] When NASA MODIS answers again: move Davst and Khankh NDVI points off the lakes and re-download (D48)
- [x] Summer 2023 settled with NSO station data (D56)
- [ ] Research note: report the 58% vs 66% sensitivity whenever the 2023/24 result is used (D49)
- [x] Rain robustness: NASA POWER for every soum; rule re-run (scripts/26, D51)
- [x] Station rain data: NSO publishes 29 stations; ERA5-Land wrong for summer 2023 only (D56)

## Data hub (from 2026-12-15)
- [x] Map NSO catalogue (scripts/27) and download 30 more tables (scripts/28, D55)
- [x] Weather stations vs ERA5-Land / POWER (scripts/30, D56)
- [x] Summer-2023 rain flag (07d) and website rain notes cite 29 stations
- [x] All 30 new tables tidied and checked: 4 verified, 26 consistent (scripts/31, 32; D57)
- [x] Official insurance thresholds for every soum 2015-2028 (D61), payout replay redone with them
- [x] Data catalogue on the website (D59)
- [ ] Soum explorer page (pick a soum, see all its tables)

- [x] Herd opening prototype (site/herd.html, D62)
- [x] Opening replaced: still herd picture with a short entrance (D69)
- [ ] Delgerbat: read the Mongolian text of the new "2026 thresholds" section and the "Terms used on this site" glossary aloud once; mark anything that sounds unnatural (D73)
- [ ] Optional: find an NSO methodology note defining "зүй бус хорогдол" and replace our plain-language definition (L29)
- [ ] Delgerbat: search 3 soums in the box above the map you know (home aimag, a Gobi soum, a soum hit in 2023/24) and check the numbers feel right (D74)

## Version 1.0 (2026-12-22)
- [x] Website live at https://delgerbat1.github.io/dzud-risk/ ; publishes on every push (D82)
- [x] Repo rebuilt from raw files and documents brought up to date (D83)
- [ ] Delgerbat: re-read AI_USE.md (it speaks in your voice)
- [ ] When GitHub Pro (Student Pack) shows on the account: make the repo private, then check the site still loads (D82)
- [ ] Zenodo DOI: upload by hand if the repo is private (the GitHub link needs a public repo)
- [ ] Early 2027: NSO year-end 2026 livestock count -> `python3 scripts/run_all.py --download`, then rebuild and push

## Reminder (added 2026-12-26)
- [ ] Write "Why I built this" (4-5 sentences, in your own words, not AI) for the website. Ask Claude to place it once written.
