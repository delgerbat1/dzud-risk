# Decisions

Each entry: what we decided, why, and alternatives considered.

## D1 (2026-11-20): Geography = soum, fallback aimag
NSO tables DT_NSO_1001_021V1 (livestock counts, 1970–2025) and DT_NSO_1001_029V1 (adult losses, 1971–2025) go down to soum and bag level. Herder households not yet found at soum level (UNVERIFIED).

## D2 (2026-11-20): Climate source = Open-Meteo (ERA5-Land), one point per soum to start
No account needed, CC BY 4.0, has snow depth and snowfall. Alternative: Copernicus ERA5 for true area averages; revisit in Phase 2. NASA POWER not chosen because a snow-depth variable could not be confirmed (UNVERIFIED).

## D3 (2026-11-20): Benchmark for basis risk = NSO soum mortality rate with 6% and 10% thresholds
Mongolia's existing index insurance (IBLI) pays on soum-level mortality by species, not weather. Current operating details UNVERIFIED; check in Phase 3.

## D4 (2026-11-20): Do not claim "first" soum-level dataset
Colorado State University published soum-level livestock numbers 1970–2014 (Angerer & Jamiyansharav, 2020). Our contribution: to 2025, includes losses, climate merge, boundary crosswalk, English codebook.

## D5 (2026-11-20): Verification benchmark = final figures, not first releases
Test download (scripts/01_test_download.py) matched NSO's published national totals for 2021, 2022 and 2023 for every species (within 0.1 thousand head). 2024 differed slightly (Total +1.8 thousand head, 0.003%). Likely reason: the bulletin printed the first (preliminary) 2024 count, and the database (updated Aug 2026) holds a revised count. This reason is UNVERIFIED; confirm with a later NSO publication that shows a 2024 column. Rule: the database is our source of truth; we record its download date.

## D6 (2026-11-20): Two-level panel: soum 2012-2025, aimag 1971-2025
Full download (scripts/02_download_nso_livestock.py, 2026-11-20) showed:
- Adult losses (DT_NSO_1001_029V1): soum-level values exist only from 2012 (340 soums in 2012, 338 in 2013, all 341 from 2014). For 1971-2011 only aimag and national values exist; soum cells are "..".
- Livestock counts (DT_NSO_1001_021V1): soums add up exactly to aimags from 2014. For 1970-2013 soums cover about 96-99% of the aimag total and 11-36 soums have no value, because the portal lists today's 341 soums only.
- Disease deaths (DT_NSO_1001_013V3): 1991-2025, soum values for all years; small soum-vs-aimag gaps before 2012.
Decision: build (1) a soum-year panel for 2012-2025 (winters 2011/12 to 2024/25, incl. the 2023/24 dzud) and (2) an aimag-year panel for 1971-2025 (incl. 1999-2002 and 2009/10 dzuds). The soum panel is the main basis-risk analysis; the aimag panel gives the long history.
Open question (UNVERIFIED): soum-level losses before 2012 probably exist in older NSO databases or aimag yearbooks (the insurance scheme used soum mortality from 2006). Search later; do not assume.

## D7 (2026-11-22): Panel definitions
- Row year Y = winter (Y-1)/Y. Losses are counted per calendar year; the deadliest dzud months (Jan-Apr) fall in year Y.
- head_start = NSO count at the end of year Y-1 (the start of year Y). NSO defines the loss percentage against livestock counted at the beginning of the year (table DT_NSO_1001_029V1 metadata).
- mortality_pct = adult_losses / head_start x 100, per species and total. Left blank when head_start is 0 or missing (e.g., soums with no livestock recorded).
- Units converted from thousand heads to heads (NSO values have 3 decimals).
- English names = NSO's own English labels (table 029V1); Mongolian names = NSO labels (table 021V1). Same codes in both.
- Ulaanbaatar districts are kept but flagged (is_ulaanbaatar = 1) so analysis can exclude them.
