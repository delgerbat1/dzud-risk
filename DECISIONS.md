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
