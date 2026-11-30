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

## D8 (2026-11-22): Crosswalk from NSO soum codes to the OCHA/NSO boundary map
Map: OCHA COD-AB Mongolia v01 (source: National Statistical Office of Mongolia), 339 soums, valid from 2020-10-19, downloaded from HDX 2026-11-22. Script: scripts/04_crosswalk.py.
- 335 of 341 NSO soums match automatically: p-code = "MN" + NSO digits 2-5, confirmed by identical Mongolian names.
- 4 matched by hand: Umnugovi (Uvs) and the Bayankhongor and Bulgan aimag-centre soums differ only in spelling; Tsengel's map shape uses code MN8340.
- 2 NSO units have no map shape: Tsagaannuur (Bayan-Ulgii) and Khatgal (Khuvsgul). NSO's separate entries for both show zero livestock in every year, so leaving them off the map loses no data.
- Khatgal (checked 2026-11-22 after Delgerbat questioned it): Khatgal does have livestock. NSO lists "Хатгал тосгон" (Khatgal village) as a unit inside Alag-Erdene soum (code 2670461), so its animals are counted in Alag-Erdene's totals (26704 -> map MN6704). The separate soum-level Khatgal entry (26770) is empty. Wikipedia also describes Khatgal as administratively part of Alag-Erdene. Nothing is lost or double-counted.
- Tsagaannuur (checked 2026-11-22): a village (tosgon) inside Nogoonnuur soum. NSO lists '9-р баг, Цагааннуур' (code 1832567) inside Nogoonnuur (18325), so its livestock is counted in Nogoonnuur's totals (map MN8325). The separate soum-level entry (18340) is empty. Wikipedia describes Tsagaannuur as a tosgon within Nogoonnuur, and a 2005 parliament resolution placed the Tsagaannuur free zone on Nogoonnuur's territory (legalinfo.mn, lawId=6913).
- Tsengel: the map's MN8340 shape is named Цэнгэл and its area (6,459 km2) matches Tsengel, so the map's code 40 is a coding difference, not a different place.
- Both village notes are written into data/processed/places.csv (column 'note').

## D9 (2026-11-22): Weather source = Open-Meteo, two ERA5 products per soum
One point per soum: the centre of its map shape (crosswalk columns map_center_lat/lon). Period 2011-06-01 to 2025-05-31. Time zone Asia/Ulaanbaatar for all soums.
- Temperature (daily min/max) and snow depth (hourly, reduced to daily max): ERA5-Land, ~9 km grid (models=era5_land). Finer detail, and Open-Meteo marks snow depth as available only in ERA5-Land.
- Snowfall and precipitation (daily sums): ERA5, ~25 km grid (models=era5). The first test (2026-11-22) showed Open-Meteo's ERA5-Land returns no values for these two variables.
- A fixed model is requested on purpose: the default "best match" can switch data sources over time, which would make winters less comparable.

## D10 (2026-11-22): Missing data rules
- Never fill in, estimate or copy missing values. A blank stays blank and is counted.
- Every soum-winter gets in_analysis (1/0) and exclude_reason. Excluded (162 of 4,774): Ulaanbaatar districts (126), village entries counted inside another soum (Khatgal, Tsagaannuur; 28), no livestock count for the previous year (4: Bulgan-Khovd 2013-14 because NSO counts are blank for 2012-13; Ugtaaltsaidam-Tuv and Bor-Undur-Khentii 2012 because they first appear as units in 2012), deaths not published (4: Bayangol-Uvurkhangai 2012-13, Khuld and Erdenedalai-Dundgovi 2013).
- Kept but flagged, to test whether results change: flag_rounded_2012_2013 (NSO rounding, L11) and flag_very_low_deaths (deaths below 0.05% of a herd of 20,000+; 264 rows, mostly in mild winters such as 2021/22 and 2024/25, so many are likely genuine).
- Analysis results will be reported with and without flagged rows.

## D11 (2026-11-22): Weather grids from Copernicus CDS instead of Open-Meteo point requests
Open-Meteo counts long or multi-variable requests as many calls (free limit: under 10,000 per day, 5,000 per hour, 600 per minute). One soum with 14 years of data cost hundreds of calls, so 339 soums would take weeks. The run was stopped after 20 soums.
New source: ERA5-Land from the Copernicus Climate Data Store (same underlying data, CC BY 4.0), downloaded as grids for all of Mongolia (scripts/06b_download_era5land_cds.py):
- daily minimum 2 m temperature and daily maximum snow depth (derived-era5-land-daily-statistics), Jan-Mar and Nov-Dec, 2011-2025, time zone UTC+8;
- monthly total precipitation and snowfall (reanalysis-era5-land-monthly-means), 2011-2025.
Benefits: fast, and the grid lets us average weather over each soum's area instead of one centre point (addresses L12).
The 20 Open-Meteo soums are kept in data/raw/openmeteo/ as an independent cross-check.
Raw grids (large) are not stored on GitHub; the script rebuilds them.

## D12 (2026-11-22): Verification of Copernicus weather data; units; area averaging
- Cross-check: daily minimum temperature for Baruun-Urt, January 2024, Copernicus grid vs Open-Meteo: average difference -0.02 C over 31 days, largest daily difference 1.1 C (scripts/06c_check_era5land.py). Both read ERA5-Land, so this confirms we read the files correctly; it is not an independent check against weather stations (still to do).
- Units: ERA5-Land monthly-averaged precipitation and snowfall are stored as metres per day. Monthly total (mm) = value x 1000 x days in month (ECMWF staff guidance on the ECMWF forum). Baruun-Urt 2024: about 360 mm.
- Soum weather = average over the 0.1-degree cells whose centre lies inside the soum shape (median 43 cells; list in data/processed/grid_cells_to_soum.csv). Six aimag-centre soums smaller than one cell use the nearest cell; that cell may also lie inside the surrounding soum. Cells over lakes have no land data and are skipped.
- Cold days and snow days count days when the soum AVERAGE crosses the threshold; parts of a soum can be colder or snowier.

## D13 (2026-11-22): Second verification of the livestock counts (manual Mongolian export)
Delgerbat exported table DT_NSO_1001_021V1 by hand from NSO's website in Mongolian (data/raw/nso/manual_exports/). Every national, regional, aimag and soum value for all species and years 1970-2025 was compared with our script download: 83,664 values, 0 differences (scripts/02b_check_manual_export.py). The export also gives NSO's official Mongolian terms: table title "МАЛЫН ТОО, малын төрөл, баг, хороо, жилээр"; species Бүгд, Адуу, Үхэр, Тэмээ, Хонь, Ямаа; unit "Мянган толгой"; source survey "Мал, тэжээвэр амьтад, хашаа, худгийн тооллого" (livestock and domestic animals, fences and wells census). Codebook updated.
- Update (same day): losses (DT_NSO_1001_029V1) and disease deaths (DT_NSO_1001_013V3) were also exported by hand in Mongolian and compared: 82,170 and 52,290 values, 0 differences in both.
- NSO's Mongolian definitions (from the exports):
  - Losses table title: "ТОМ МАЛЫН ЗҮЙ БУС ХОРОГДОЛ" (untimely losses of adult animals). Includes animals lost to natural hazards, disease (infectious and non-infectious), predators, theft and other causes; EXCLUDES young animals (төл).
  - Disease table title: "ӨВЧНӨӨР ХОРОГДСОН МАЛЫН ТОО". NSO notes that adult losses include disease, natural-hazard (snow, dzud, flood, fire, lightning) and other losses; this table records the disease part.
  - NSO's official loss rate: "Оны эхний малд том малын зүй бус хорогдлын эзлэх хувь" = untimely adult losses / livestock at the start of the year x 100. This is exactly our mortality_pct (D7), so our death rate matches NSO's own indicator.
- Update (2026-11-22, evening): a 5-month daily request sat in the CDS queue for 5+ hours, while a 1-month test took ~3 minutes. The script now requests one month at a time (70 winter months x 2 variables = 140 small requests, files named daily_<variable>_<statistic>_<year>_<month>.nc). Winter 2010/11 and 2025/26 months are skipped because they are outside the panel.

## D14 (2026-11-23): Monthly instead of daily weather (Delgerbat's decision)
The daily-statistics product is computed on request; on 2026-11-22/23 one month took 2+ hours in the CDS queue, and 140 months were needed. Copernicus's own warning also said multi-month daily requests are "significantly slower". The pre-computed monthly product arrived in about 2 minutes. Options were explained (switch to monthly / keep waiting / both); Delgerbat chose monthly.
- Source: reanalysis-era5-land-monthly-means, 1970-2025, 2 m temperature, snow depth, total precipitation, snowfall (6 requests).
- Winter indicators: average temperature, coldest month, average and peak-month snow depth, total snowfall, previous summer's rain, each also compared with the unit's own 1991-2020 normal (the standard 30-year climate period).
- Gain: weather for the aimag panel back to 1971 (covers 1999-2002 and 2009/10), and anomalies against a 30-year normal.
- Loss: no counts of individual extreme days (e.g., days below -30 C). Short cold snaps inside an otherwise mild month are averaged away (L14).
- Daily files already downloaded (2011) are kept but not used.

## D15 (2026-11-23): Phase 2 audit and first look (scripts/09_first_look.py)
Audit: soum panel 4,774 rows; all 4,612 analysis rows have weather; no duplicate soum-years; weather missing only for the two village entries without a map shape (28 rows). Aimag panel 1,210 rows, weather complete 1971-2025. Value ranges plausible (largest monthly snow depth 117 cm in a mountain soum; ERA5-Land snow may be overestimated, L13).
First look (Spearman rank correlation with total death rate; association, not causation):
- Soums 2012-2025: colder than normal -0.25, coldest month -0.30, more snow than normal +0.25, snowiest month +0.34, dry previous summer -0.35 (lower rain, higher deaths), snowfall total +0.01.
- Same without 2012-13 and low-death flags: similar (-0.33, -0.30, +0.29, +0.30, -0.02, -0.36), so the flags do not drive the pattern.
- Aimags 1971-2025: colder -0.45, more snow +0.40, snowfall +0.24, previous summer rain -0.02.
Reading: weather is moderately associated with deaths, never close to perfectly. That gap is exactly what basis risk measures. Notable: 2022/23 (4.9 M deaths) had below-normal winter snow nationally (see L15).

## D16 (2026-11-23): Spring (Apr-May) test for L15
Added sp_temp_anom_c, sp_snow_anom_cm, sp_snowfall_pct_normal (scripts/07_build_weather.py). Re-run of 07 without the old duplicate precipitation file gave identical winter results.
- Soums 2012-2025: spring weather is barely associated with deaths (rho -0.04, -0.09, -0.07).
- Aimags 1971-2025: colder spring -0.36, snowier spring +0.30, spring snowfall +0.14.
- 2022/23 nationally: winter snow slightly below normal, spring snowfall only 54% of normal, but spring 2.2 C colder than normal (the coldest spring in the soum period). 2020/21: spring snowfall 129% of normal.
Reading: spring snow does not explain 2022/23; a cold spring might contribute. Non-weather factors are also candidates, e.g. record herd size (71.1 M at end of 2022) and pasture condition. Association only; to be examined in Phase 3.

## D17 (2026-11-23): Soil moisture and snow density added (scripts/06d, 07)
New columns: a_soil_moist_pct_normal (top-soil moisture Sep-Oct before the winter, % of 1991-2020 normal) and w_snow_density_kgm3 / w_snow_density_anom (Nov-Mar, months with at least 1 cm of snow).
- Soums 2012-2025: drier autumn soil goes with higher deaths, weakly (rho -0.19; -0.18 without flagged rows); denser snow weakly (+0.12; +0.16). Aimags 1971-2025: +0.09 and +0.19.
- 2022/23 nationally: autumn soil moisture 85% of normal (somewhat dry); snow density about normal (-1 kg/m3). So ice-crust snow does not explain 2022/23 in this data; a dry autumn might contribute a little.
- Caution: soil-moisture percentages can be extreme in very dry desert soums with a tiny normal (max 403%); snow density is blank for soum-winters with no snow-covered month (225 rows).
Running list of candidate explanations for 2022/23: cold spring (D16), dry autumn (weak), record herd size, pasture condition (to add: MODIS NDVI).

## D18 (2026-11-23): Daily data for key winters postponed
scripts/06e_download_daily_key_winters.py (daily minimum temperature and snow depth, Nov-May of 2022/23 and 2023/24) waited about 8 hours in the Copernicus queue without starting and was stopped. Daily data was optional: the project uses monthly ERA5-Land (D14). Limitation L14 (monthly averages can hide short extremes) remains. Revisit in Phase 3 only if a specific question needs daily data; the script is kept and can be rerun as is.
Evidence (CDS 'Your requests' page, 2026-11-23 09:40): the daily-statistics product allows 60 requests running at once and had 2,336 waiting; one one-month daily request submitted 2026-11-22 22:05 finished 9 h 22 min later. At that speed the 8 key-winter requests would take days.

## D19 (2026-11-28): Licences and AI statement for publication
- Data and documentation: CC BY 4.0, compatible with the NSO and Copernicus licences (CC BY 4.0) and with OCHA's CC BY-IGO boundaries, which require credit. Code: MIT. Details in LICENSE.md, including the credit lines each source requires.
- AI_USE.md states what the AI did and what Delgerbat did. CITATION.cff lets GitHub and Zenodo show how to cite the dataset.
- Confirmed by Delgerbat 2026-11-28. Publication (public repo + Zenodo DOI) deliberately waits until the December break (Delgerbat's choice).

## D20 (2026-11-28): Basis-risk engine built (scripts/10_basis_risk.py); EXAMPLE results only
Engine: for each of 4,612 soum-winters, a loss event = total death rate >= 6% (or 10%), the existing scheme's thresholds; a trigger = a weather rule. Outcomes: hit, missed payout, false payout, correct no-pay. Measures: hit rate, false-payout share, share of all deaths in soum-winters where the trigger paid. Also a region split and a fair train/test check (thresholds chosen on 2011/12-2017/18, judged on 2018/19-2024/25).
The four triggers in the script are PLACEHOLDERS to test the engine. Final triggers are Delgerbat's Phase 3 decision.
Example results (loss >= 6%, 584 loss events):
- snow >= +5 cm: hit rate 25.7%, 434 missed, 63.1% of payouts false, 30.7% of deaths covered.
- winter <= -2 C: hit rate 12.8%, 77.0% false.
- snow OR cold: hit rate 27.2%, 74.4% false, 33.0% of deaths covered.
- dry summer AND snow >= +3 cm: hit rate 23.6%, 38.7% false (fewest false payouts).
- By region (snow OR cold): Eastern best (hit 39.3%, 50.8% of deaths covered), Western worst (21.3%, 18.2%).
- Train/test: the simple selection rule (hit rate minus false-payout share) picked snow >= +1 cm; test hit rate 46.2%, false 57.5%. The rule itself needs a better design in Phase 3 (e.g., weighting misses and false payouts by their cost).
Reading: simple monthly weather triggers would have missed roughly 3 of every 4 soum-winters with 6%+ deaths. This is preliminary and depends on trigger design, monthly data (L14) and soum averages (L2).

## D21 (2026-11-28): Project website, first version (scripts/11_build_site.py -> site/index.html)
One page, built by a script from the data files, so no number on it is typed by hand: the 1970/71-2024/25 national death-rate chart (national adult losses in year Y / national count at end of Y-1, NSO "Total"), the interactive soum map, the 2022/23 vs 2023/24 four-map picture, what is in the dataset, how it was checked, limits, sources, AI use.
Deliberately left off: the basis-risk example results (D20), because the triggers are placeholders until Phase 3.
Private until December; hosted free on GitHub Pages once the repo is public. Download links point to the repo and work only after it is public.

## D22 (2026-11-28): Basis risk by species (scripts/12_species_basis_risk.py)
Why: the existing scheme pays per species, so losses must be judged per species too.
Rule: a species is counted in a soum-winter only if the soum had at least 1,000 head of it at the start of the year (MIN_HERD). Reason: with tiny herds one or two deaths swing the rate wildly. Cost: camels drop from most soums (1,126 of 4,612 soum-winters kept), so camel results are thin (33 loss events) and should not be over-read. The 1,000 cut-off is a judgment call; a sensitivity check (500 / 2,000) is on the TODO list.
EXAMPLE results (placeholder trigger "snow >= +5 cm OR winter <= -2 C", loss >= 6%):
- hit rates: horse 27.5%, cattle 25.4%, sheep 28.8%, goat 24.2%, camel 3.0%.
- Hidden losses: 192 of 686 cattle loss events (28%) and 70 of 477 horse events (15%) happened in soum-winters where the all-animal death rate stayed under 6%. Sheep only 27 of 552 (5%), because sheep dominate the total.
- Every species' death rate is most strongly linked to a dry previous summer (rho -0.34 to -0.38), then deep snow.
Reading: a trigger judged on all animals together would hide many cattle and horse disasters; per-species evaluation is necessary. Association, not causation.

## D23 (2026-11-28): Missed payouts count as the worse mistake (Delgerbat's decision)
Delgerbat: "losing animals and getting nothing is the worst." A missed payout hits a herder household when it is weakest; a false payout costs the insurer money, which shows up later as higher premiums.
Consequence for trigger design: the rule that picks cut-offs will weigh a missed payout more heavily than a false payout. How much more (the weight) is still to be decided (see TODO); it cannot be "infinitely worse", because a trigger that always pays has zero misses and is unaffordable.

## D24 (2026-11-28): Trigger selection rule = Option B (Delgerbat's choice)
Rule: "catch at least Y% of disasters (death rate >= 6%), and among the rules that do, pick the one with the lowest false-payout share." Chosen on 2011/12-2017/18, judged on 2018/19-2024/25. Script: scripts/13_trigger_search.py (309 candidate rules: snow, winter temperature, previous summer rain, alone or paired with OR / AND).
Why B over a weight: it is easy to say out loud ("it catches 6 in 10 disasters") and fits D23 (missed payouts are the worse mistake).
First search results (test winters): Y = 50/60% -> snow >= +5/+4 cm OR summer rain < 70% of normal: catches 66-67%, false-payout share 57%, pays in about 29% of soum-winters. Y = 80% catches only 70% on test while paying more often.
Cautions: many rules were tried, so some luck is possible; the train/test split guards against this. Training winters had few disasters, which is why training false-payout shares are higher (85%+) than test (57%). Y itself is still to be decided.

## D25 (2026-11-28): Target Y = 60% (Delgerbat's decision)
The trigger must catch at least 60% of disaster soum-winters (death rate >= 6%) on the training winters; among rules that do, the one with the lowest false-payout share wins.
Chosen rule (scripts/13_trigger_search.py): snow >= +4 cm vs normal OR previous summer rain < 70% of normal.
Test winters (2018/19-2024/25, unseen when choosing): caught 67.1% of disasters, false-payout share 57.5%, pays in 29.3% of soum-winters, 63.1% of deaths covered.
Why 60%: (1) reachable on unseen years; (2) higher targets (80%) did not raise test catch much (70%) but paid more often and more falsely; (3) same range as published livestock index insurance evidence: Jensen, Barrett & Mude (2016, AJAE 98(5):1450-1469) find Kenya's IBLI reduces exposure to large covariate losses by 63% on average (a different measure, so "same range", not "same").
Sensitivity: results for Y = 50% and 70% are reported alongside (outputs/trigger_search_targets.csv).
Fits D23 (missed payouts are the worse mistake) and the herders' saying "зуд зунаас" (docs/dzud_causes_sources.md).

## D26 (2026-11-28): Audit of the chosen trigger (scripts/14_chosen_trigger.py) - honest reading
Rule (D25): snow >= +4 cm vs normal OR previous summer rain < 70% of normal; disaster = death rate >= 6%.
- All soum-winters 2011/12-2024/25: caught 383 of 584 disasters (65.6%); 951 false payouts (71.3% of payouts); pays in 28.9% of soum-winters while disasters happen in 12.7% (pays 2.3x as often as disasters occur -> expensive).
- One winter carries the result: 2023/24 caught 168 of 168. Test years WITHOUT 2023/24: 46.0% caught. All years without 2023/24: 51.7%.
- 2022/23 fails: 79 of 139 disaster soums missed; missed soums had near-normal rain (median 92%) and snow (median -1.1 cm) but a colder spring (median -1.9 C).
- Independent era, aimag level 1970/71-2010/11 (never used to choose the rule): caught 39.8%; 1999/2000 dzud: 0 of 12 disaster aimags caught; 2009/10: 12 of 20.
- By region: Western 76% caught, Eastern 52%. By species: 61-69% (camel 97% of only 33 events, ignore).
- Timing: 86% of hits involved a dry summer, which is known by the end of September; 56% of all disasters followed a dry summer.
Reading: a simple weather trigger is NOT a good replacement for the current mortality-based insurance. Its possible value is as an EARLY FLAG (September-October) for fodder and cash, with many false alarms. D25's comparison with Kenya's IBLI (63%) is weaker than it first looked and must be stated with the 2023/24 caveat.

## D27 (2026-11-28): Early triggers - rules fixed in advance, not searched
Data: 07b exports month-by-month weather (data/processed/weather_monthly_1970_2025.csv, 242,592 rows). Check: the D25 rule rebuilt from it gives 67.4% caught on test years vs 67.1% from 07's output -> consistent.
Step 1 (scripts/15_early_trigger.py): let the computer search 163-1,020 rules per date with the D24/D25 method. Result: it over-fitted. The training winters (2011/12-2017/18) hold only 155 disasters, 68% of them in two winters (2015/16, 2017/18); the search picked a "summer heat" rule that fit them and then collapsed (e.g. by 1 Jan: 10% caught on test years without 2023/24). Lesson: with few disaster winters, searching many rules finds noise.
Decision: judge early triggers with rules WRITTEN DOWN IN ADVANCE from the UN definition and the herders' saying "зуд зунаас", using the D25 cut-offs, with no tuning (scripts/15b_fixed_early_rules.py):
- A, known by 1 Oct (dry summer only): 57% of soum disasters caught (41% without 2023/24); 14% at aimag level 1970/71-2010/11.
- B, known by 1 Jan (dry summer OR Oct-Dec snow >= +4 cm): 63% (49% without 2023/24); 25% aimag-era.
- C, known by 1 Apr (D25): 66% (52%); 39% aimag-era.
Reading: in the soum years, most of what a whole-winter weather rule can catch is already visible by 1 January (63 vs 66%) and more than half by 1 October. The current insurance pays in October of the FOLLOWING year. All rules work much worse before 2012 (L17).

## D28 (2026-11-28): Why triggers work worse before 2012 (scripts/16_era_check.py) - findings, partly explained
All checks at aimag level so eras are comparable.
1. The link between deaths and SUMMER RAIN only appears after 2012 (Spearman: 1970s-80s +0.07, 1990-2011 -0.02, 2012-2025 -0.42). Snow (+0.31 to +0.37) and winter cold (-0.32 to -0.39) are linked in every era.
2. Older big dzuds were mostly COLD winters: 1976/77 -4.2 C, 2000/01 -2.7 C, 2009/10 -3.1 C vs normal (disaster aimags). Recent ones are mostly DRY-summer winters (2015/16 62%, 2023/24 52% of normal rain). Our D25 rule has no cold part.
3. Adding cold (the UN definition: drought + snow + cold) raises the share caught to 68% in 1970/71-1989/90 (from 32%) and 58% in 1990/91-2010/11 (from 45%), with almost no change after 2012.
4. Warning: against the 1991-2020 normal, 1970s-80s winters were on average 1.5 C colder, so "2 C colder than normal" fires in 37% of those aimag-winters (5% since 2012). Part of the gain in (3) is the warming trend, not skill.
Possible reasons for (1), NOT yet tested (UNVERIFIED): (a) more and larger herds since the 1990s (about 25 million in 1990 to 71 million in 2022), so summer pasture matters more; (b) state collectives (negdel) held hay and fodder reserves before 1990, which buffered dry summers (partly supported: the fodder and transport system collapsed after 1990, see docs/dzud_causes_sources.md; but collectives also suffered dzud losses, Tomita 2021); (c) rain data in ERA5-Land may be less reliable in early decades; (d) 1999/2000: weather in our data looks normal in every measure (rain 101%, snow -0.4 cm, temp -0.1 C), so that dzud's cause is not visible in monthly averages at all.
Design lesson for real insurance: a trigger tied to a fixed "normal" will fire less and less often as winters warm, even if deadly cold spells still happen. Any weather-index scheme needs its baseline revisited.

## D22 addendum (2026-11-28): MIN_HERD sensitivity (scripts/12b_min_herd_sensitivity.py)
With 500 / 1,000 / 2,000 head: horse, cattle, sheep and goat results barely change (cattle hidden by the total 28.2% / 28.0% / 27.5%; trigger caught 60.6% / 60.6% / 59.7%). Only camels change (48 / 33 / 28 disasters), confirming camel results are too thin to interpret. Keep 1,000.

## D29 (2026-11-29): Audit and robustness (scripts/17_robustness.py, 18_audit.py)
Bug found and fixed: the aimag panel has no is_ulaanbaatar column, so scripts 14, 15, 15b and 16 included Ulaanbaatar (code 511) in aimag-level tests (09 already excluded it). Now excluded by NSO region code 5. Effect: aimag results move by at most about 1 point (e.g. chosen rule 1970/71-2010/11: 39.8% -> 39.9%); no conclusion changes.
New automatic audit (18_audit.py): 17 pass, 5 warn, 0 fail. All warnings are explained (NSO rounding and NSO-internal inconsistencies, L20; two soum-winters with mean snow above 80 cm in high mountains, plausible).
Robustness of the chosen rule (caught / false-payout share): main 65.6% / 71.3%; without rounded years 2011/12-2013/14 67.1% / 68.1%; without very-low-death flags 65.6% / 70.8%; non-disease deaths only 66.7% / 71.7% (disease deaths are 2.7% of adult losses). Leave one winter out: 51.7% (without 2023/24) to 72.6% (without 2022/23).
Reading: the result does not depend on our data-cleaning choices; it depends on WHICH winters happen. Report the leave-one-winter-out range alongside every headline number.
