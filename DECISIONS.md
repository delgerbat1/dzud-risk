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

## D30 (2026-11-29): Herd pressure - do bigger herds make dry summers deadlier? (scripts/19_herd_pressure.py)
Measure: herd at the start of winter in sheep units (UNVERIFIED factors: horse 7, cattle 6, camel 5, sheep 1, goat 0.9) divided by the place's own average (1991-2020 for aimags; 2012-2025 for soums). Results are the same with cattle = 5 and with plain head counts.
- National herd: about 50 million sheep units in the 1970s-80s, 82 million in the 2010s, 117 million in the 2020s.
- Soum level 2012-2025: the death-rate link with summer rain is -0.49 where herds were above their usual size, -0.21 where below. Median deaths after a dry summer (< 70% rain): 5.1% vs 1.2%. Without 2023/24: 3.5% vs 1.0%; without both 2022/23 and 2023/24: 2.8% vs 1.0%.
- Aimag level: same direction in 1990/91-2010/11 (14.1% vs 2.7% after dry summers, few cases) and 2011/12-2024/25 (7.6% vs 3.9%); not in the collective era (herd sizes then were planned and smaller than the 1991-2020 reference, so the measure means something different).
- Caveat: within single winters, soums with bigger-than-usual herds died more after a dry summer in only 6 of 10 winters (yes in 2022/23: 6.0% vs 2.2%; 2023/24: 8.0% vs 5.2%). Part of the pooled link is that herds and dzud losses both grew over the same years.
Reading: supports D28 explanation (a), herd pressure makes dry summers matter more, but does not prove it. It also offers a candidate for the 2022/23 failure of weather-only triggers: a record herd. Suggests testing a trigger that adds "herd above usual" (known from the December census) as a non-weather input, while noting it would reward herd growth (moral hazard).

## D31 (2026-12-08): Website redesign for a general audience (scripts/site_template.html)
Layout moved out of 11_build_site.py into scripts/site_template.html; numbers still come only from the script.
Changes: plain-language wording; "What is a dzud" three-step explanation (dry summer, hard winter, spring losses; ACAPS notes most losses come in March-May); top navigation; bigger map tilted back slightly (CSS perspective, with a "Flat view" button), "Play winters" button, pointer tooltip, Ulaanbaatar marker; the old orange four-map picture replaced by four small maps drawn from the same data and colours; basis risk defined in plain words. Checked in a headless browser at desktop and phone widths: no script errors; buttons, map clicks and tilt work.
D31 update (same day, Delgerbat's feedback): tilt removed ("doesn't feel good"); "district" replaced by "soum" everywhere (21 aimags, 330 soums, as in Mongolian government releases). Added: smooth colour transitions between winters, hover and selection outlines drawn as a separate layer, custom tooltips on both charts, styled slider and Play/Pause button, solid sticky top bar, favicon. Mongolian text revised after reading Mongolian news and official releases (ikon.mn, gogo.mn): subtitle "Зудын эрсдэл ба малын даатгал: сумын түвшний нээлттэй мэдээллийн сан"; step terms "ган, зуншлага муу", "цас зузаан, хүйтэн", "хаваржилт хүндрэх"; dzud types цагаан, хар, төмөр зуд; the saying «зуд зунаас». Delgerbat to confirm the Mongolian reads naturally.

## D32 (2026-12-08): English / Mongolian toggle on the website (Delgerbat's choice)
Every text on the page has a Mongolian version stored next to the English in scripts/site_template.html (data-mn attributes), so both can be edited side by side. Map tooltips and the details box use Mongolian soum and aimag names (from places.csv), Mongolian winter format ("2023-2024 оны өвөл"), and Mongolian legends. The choice is remembered per visitor (browser storage, used only for this setting); a link ending in #mn opens the Mongolian version.
Register follows Mongolian news and official releases: "том малын зүй бус хорогдол" style terms, "олон жилийн дундаж" for "usual", "малын индексжүүлсэн даатгал" for the existing scheme. "Суурь эрсдэл" for basis risk is UNVERIFIED as the standard Mongolian term; Delgerbat to check.

## D33 (2026-12-08): Story-style website with a 3D opening; personal details removed (Delgerbat's request)
- Personal details removed from the website: no name, college or GitHub username. The About section is gone; the footer keeps a neutral AI-use note. Download links now point to copies of the tables inside site/data/, not to the GitHub repository. (CITATION.cff, .zenodo.json, LICENSE.md, AI_USE.md and DECISIONS.md still carry the author's name, which a DOI record needs; Delgerbat to decide before publishing.)
- Inspired by the chapter structure of neverjustabuilding.org (techniques only, no copied design): numbered chapters 01-06; a full-screen opening that turns night into day as you scroll.
- 3D opening (scripts/site_ger.js, three.js 0.187 stored in scripts/vendor/three, MIT licence): a ger with a warm door light and chimney smoke, a wooden corral with 24 sheep, falling snow, rounded ridges and a dusk sky. Data link: as the reader scrolls, 6 of 24 sheep fade (round(24 x 23.4%)), the share of adult livestock that died in 2009/10. Pauses when off screen; respects reduced motion.
- Map "Dots" view: one dot per 5,000 adult animals that died, placed at random inside the soum (fixed random seed so dots do not jump between visits).
- Preview needs a local web server because browsers block 3D modules from a double-clicked file: `cd site && python3 -m http.server 8000`, then open http://localhost:8000.

## D34 (2026-12-08): Insurance explained on the site; clearer opening (Delgerbat's feedback)
- Chapter 05 now explains today's index-based livestock insurance in five steps (insure by species; June census; threshold per soum and species; payout = (death rate - threshold) x insured value, with a worked example; paid September-October), plus key facts (started 2006, all aimags from 2010; threshold long 6%, 5% proposed; 11-18% of herder households covered; largest payout 16.8 billion MNT in 2024). Sources in docs/insurance_scheme_notes.md.
- Opening made easier to follow: three steps (title; "A herder family's winter camp" with on-scene labels for the ger and the corral; then the losses). Sheep that die now lie down and turn grey instead of disappearing, and the corral label counts them ("6 of 24 sheep died").

## D35 (2026-12-09): Second website redesign (replaces the D31 layout)
**What:** Rebuilt the public page around one idea per screen: a stylized 3D night-to-day opening (a ger and a corral of 24 sheep, where the share that die matches the real 2009/10 national death rate, 23.4%), short chapters with "Read more" folds, a map with simple tabs and winter chips, a payout calculator for today's index insurance, and a timeline for early triggers. English/Mongolian toggle. No personal information on the page.
**Why:** User feedback said the earlier version had too much text, looked like a report, had confusing charts and map, and a 3D scene that looked cheap. A general reader needs one number and one picture at a time; the full method stays in the repo and the research note.
**Defend it:** Every number on the page is still generated from the data by scripts/11_build_site.py, never typed by hand. The 24-sheep corral is an illustration of a percentage, not data about a real family.
**Debug pass:** Tested in a real browser (3D, labels, map Play, calculator, language switch). Fixed one swapped English/Mongolian label above the headline.
**Second pass (same day):** (1) The camera now rises from a low view of the camp to a higher view looking down into the corral, so the reader can see the sheep lie down; phones get their own framing with the corral centred. (2) Sheep now have legs, so "standing" vs "lying dead" reads at a glance; dead sheep fold their legs, drop their heads and turn grey, turned side-on to the viewer. (3) Each sheep falls exactly when the on-page counter ticks up, so picture and number agree (6 of 24 = 23.4%, rounded). (4) On phones, the two wide charts now open at the most recent winters, so 2000/01, 2009/10 and 2023/24 are visible without swiping, with a hint to slide for earlier years. (5) Labels in the scene hide instead of being cut off at the screen edge. (6) Fixed the corral label drawing in the wrong place for visitors who turn off animations.

## D36 (2026-12-10): Real insurance uptake data, and a check that our data reproduces real payouts
**What:** Added scripts/20_insurance_uptake.py. It downloads two official NSO tables (insured households, insured animals and premiums by soum, 2010-2025: DT_NSO_0700_007V2; herder households by soum: DT_NSO_1001_027V1), keeps the raw downloads in data/raw/nso/, and builds data/processed/insurance_uptake_2010_2025.csv.
**Timing choice:** a policy bought in year Y covers winter Y/Y+1 and is paid in autumn Y+1, so policy year Y is joined to panel year Y+1. Evidence: 22,033 households paid in 2024 = 62% of the 35,703 insured in policy year 2023, exactly the share reported (mass.mn).
**Verification:** the NSO table matches every independent figure found: 2012 (about 16,000 policies, CDKN), 2015 (10,317, Mongolian Re), 2020 (28,526 households and ₮3,478m, NSO report), 2023 premiums (₮4,965m, parliament study), 2024 premium per household (₮174,023, parliament study). Herder households are published in thousands; converted.
**Reality check:** applying the law's formula (insured value × (soum death rate − 6%)) to our soum death rates gives ₮16.0bn for 2023/24 vs ₮16.8bn actually paid (−5%), and about ₮27.3bn summed over 2014/15-2023/24 vs ₮26.1bn reported paid since 2014 (+5%). This supports both our mortality panel and our reading of how the scheme pays.
**Findings to use (association, not cause):** uptake 4-20% of herder households a year (2010-2025). In the 36 soums where 30%+ of animals died in 2023/24, only 25.9% of herder households were insured. Insured households fell 39-54% from policy year 2023 to 2024 in every group of soums, most in the hardest-hit ones; since soums with few deaths also fell sharply, something nationwide must also have changed (not explained by our data).
**Defend it:** every number comes from the saved script and raw files; published figures are used only as checks.

## D37 (2026-12-10): Website chapter "How it has worked" (real insurance record)
**What:** New chapter 06 between today's insurance and weather insurance (later chapters renumbered 07-09):
- Headline and stats generated from the data: share of herder households without insurance in soums where 30%+ died in 2023/24 (74%); uptake range across 2010-2025 (4-20%); insured households for the dzud winter (35,703) and the drop the next winter (−40%).
- Bar chart of insured households by the winter the policy covered (policy year Y = winter Y/Y+1, D36).
- 100-square chart of what the 35,703 insured households got in 2024 (largest-remainder rounding so it adds to exactly 100).
- "Our check": the law's formula on our data vs what was paid (2023/24 and all winters since the 2014 law).
- New map tab "Families insured" (share of herder households insured for each winter, by soum), and insured counts in every soum tooltip.
- Calculator now shows the premium for the example (3.3% of ₮10 million, the 2023 national average rate: national premiums / national insured value, parliament study lawforum 4624 Table 1). "Weather rule" replaces the tab name "Would insurance pay?", which was ambiguous now that real insurance is on the page.
- Insurance uptake table added to the downloads.
**Why:** Delgerbat asked for the insurance to be explained more, with real data on how it has worked. The most useful facts for a general reader are who is covered and what people actually received.
**Defend it:** All numbers come from 11_build_site.py reading the outputs of 20_insurance_uptake.py; the only hand-entered figures are the published payout totals and payout-size groups, each with its source in the script. 18_audit.py now checks the insurance data (5 checks).

## D38 (2026-12-10): Smooth ending to the opening scene
**What:** Replaced the "dawn" band (pale scene, hard edge, dark navy, then light) with one scroll-driven move. In the last part of the opening (scroll progress 0.84-0.99) a wash of snow-light rises from the bottom and dissolves the scene into the page colour; chapter 01 slides up into the opening (main overlaps the last 40vh, 34vh on phones) so its text rises in with the mist; the top bar turns light as the page colour takes over; once fully covered the 3D scene stops drawing and its layers are hidden (removes a 1-pixel seam). The opening is a little longer (360vh, 320vh on phones) so the deaths and the ending each get room. The soft glow under the ger is now computed pixel by pixel instead of drawn on a canvas, which showed coloured speckles in Safari.
**Why:** Delgerbat asked for this transition to be a smooth, high-quality animation. One continuous, reader-controlled move reads as more polished than a separate colour band, and it never leaves a blank screen.
**Checked:** frame-by-frame at 2560×1290 and 390×844; no seam at any scroll position after the opening; scrolling back up restores the scene and the dark bar; no page errors.

## D39 (2026-12-10): Foreground snow that continues past the 3D scene
**What:** A light canvas layer of soft snowflakes (45-150 depending on screen size) falls over the opening, keeps falling through the mist, and fades out over the last 140 px above the chapter 01 label. Flakes are white over the dark scene and turn blue-grey over the pale mist so they stay visible; nearer flakes move more with scrolling (depth); slow gusts move them sideways. The layer stops drawing once chapter 01 reaches the top of the screen, when the tab is hidden, and is off entirely for visitors who turn off animations.
**Why:** Delgerbat asked for snow to carry the dark 3D section down to just above chapter 01, tying the opening to the rest of the page.

## D40 (2026-12-10): Slower, heavier opening
**What:** The opening is longer (520vh, 440vh on phones; about 3,600 px of scrolling on a laptop), so each moment needs about 40% more scrolling. The story (headlines, labels, camera, falling sheep, counter) now follows the scroll with a gentle lag (time constant about 0.4 s) instead of jumping, so a fast flick glides; the mist and top bar still follow the real scroll so chapter 01 always rises with the mist. Headlines fade in more slowly (1.3-1.6 s) with a slight soft-focus blur. Native scrolling is not taken over. Reduced-motion visitors get no lag and no blur.
**Why:** Delgerbat felt the opening was too fast and easy to scroll past.

## D41 (2026-12-10): Full review and fixes (docs/REVIEW_2026-12-10.md)
Fixed: a wrong hand-typed number ("<50%" -> 52% across the other 13 winters, now generated); the weather headline no longer overclaims; causal wording replaced ("lines up with"); the death-rate definition now says "lost during the year, any cause"; basis risk explained as soum-level; "our check" shows the species estimate (₮14.9bn) and is worded as supportive, not proof; text contrast meets WCAG AA (grey #647382); Golos Text served locally (no Google request); map tabs keyboard-accessible; noscript note; codebook covers the insurance table (160 columns) and runs after it in run_all.py; unused image moved out of site/; unused GitHub constant removed. Open items and study weaknesses are listed in the review file.

## D42 (2026-12-12): What the 2026 threshold cut (6% -> 5%) would have meant in past winters (scripts/21_threshold_5pct.py)
Method: replay winters 2011/12-2024/25 with the law's formula (payout = insured value x (death rate - threshold), by species), holding who was insured and their premiums exactly as they were. Same method as the D36 reality check; the 6% results match script 20 exactly (2023/24: ₮14.89bn by species).
- All 14 winters: estimated payouts ₮26.2bn at 6% vs ₮28.7bn at 5% (+9%); premiums collected ₮38.1bn; payouts/premiums 0.69 -> 0.75.
- Without 2023/24: ₮11.3bn -> ₮12.9bn (+14%). The cut matters relatively more in ordinary bad winters than in a catastrophe.
- Soum-winters with any species above the threshold (all soums): 943 at 6% vs 1,120 at 5% (+177). Counting only species with 1,000+ head (to avoid rounding noise in tiny herds): 878 vs 1,046.
- 2023/24: ₮14.9bn -> ₮15.8bn; payouts already exceeded premiums 3x.
Reading: the cut pays more soums small amounts; over these years it would have cost about ₮2.5bn more in total (about ₮180m a year), and it pushes the average loss ratio from 0.69 to 0.75. Whether premiums were raised to match is not public (L22).

## D43 (2026-12-12): Soum panel stays 2012-2025; pre-2012 soum deaths not found
D6 already explains the 2012 start: NSO table DT_NSO_1001_029V1 has soum-level adult losses only from 2012 (cells ".." before), not a crosswalk problem. A new search (English and Mongolian, 2026-12-12) found no public soum-level loss table for 2000-2011. Losses cannot be rebuilt from head counts (births, slaughter and sales are unknown).
Leads for later (UNVERIFIED): aimag NSO branch websites post older files (e.g. tuv.nso.mn has livestock counts 1960-2013 by soum in PDF); a direct data request to NSO; the IBLI pilot (2006-) used soum mortality, so National Reinsurance or World Bank project files may hold 2006-2011 soum rates.
Decision: do not extend now. 2009/10 stays at aimag level.

## D44 (2026-12-12): Who insures, and what happens after a bad winter (scripts/22_uptake_patterns.py) - association only
A. Across 329 soums (mean share of herder households insured, policy years 2012-2023; median 14.1%):
- bigger herds per household -> more insurance (rho +0.30); median uptake 10.6% in the smallest-herd quarter vs 16.3% in the largest.
- soums that usually lose more animals insure slightly LESS (rho -0.13), the opposite of what risk-based demand would predict.
- more goats -> more insurance (rho +0.24) (goats and herd size overlap; not separated).
- Distance to the aimag centre was in the plan but is not in our data; not tested.
B. Next policy year after a winter, by soum death rate (median change in insured households, and vs the national change that year):
- under 6%: -2.7% (-4.3 vs national); 6-15%: +8.7% (+2.2); 15-30%: -10.6% (-1.4); 30%+: -52.8% (-19.6).
- After 30%+ winters herder households barely changed (median -0.5%) while the insured share fell 14.2 points, so the drop is not just families leaving herding.
- 30%+ winters are few outside 2023/24 (8 soum-winters, -40.7% vs national) - small sample.
Reading: moderate losses (which bring small payouts) go with slightly MORE insurance next year; catastrophic losses go with much less. Possible reasons (not tested): no money left for premiums, fewer animals to insure, payouts that felt too small or too late (October of the next year), distrust. Confounders: aid programmes, prices, herd loss.

## D45 (2026-12-12): Pasture greenness (MODIS NDVI) - source and method (scripts/23_download_ndvi.py, 24_ndvi_trigger.py)
Source: NASA ORNL DAAC MODIS/VIIRS Land Product Subsets web service (no account; doi:10.3334/ORNLDAAC/1600), product MOD13Q1 v061, 250 m, 16-day composites. Reachable from the Mac (tested 2026-12-12).
Method: one point per soum (the weather grid cell nearest the middle of the soum's cells), a 10 x 10 km box, the four composites from mid-July to end of August each year 2000-2025; box average; % of the soum's own 2000-2024 average. Summer Y-1 linked to winter (Y-1)/Y.
Quality: the separate pixel-reliability band is NOT downloaded (it doubles the time); MOD13Q1 already keeps each pixel's best-quality day in each 16-day window, and fill values are dropped. A pilot with the reliability band (outputs/_unused/ndvi_pilot_with_qa_2026-12-12.csv) had every pixel usable in summer.
Pre-set test (fixed before seeing results): NDVI < 90% of normal, alone and added to the D25 rule; disaster = death rate >= 6%; reported with and without 2023/24.
Status: pipeline tested on 2 soums only (numbers are not results). Full download (~8,600 requests) on the Mac; first try with 10 parallel requests overloaded the server (502/503), so 4 parallel requests, longer waits, and busy soum-years are skipped and retried on the next run (about 3-5 hours, resumable).

## D46 (2026-12-12): NDVI results (scripts/24_ndvi_trigger.py) - association only
Download complete 2026-12-12: 339 soums x 26 summers (2000-2025), 4 images each, no duplicates; 330 soums match the analysis panel (4,612 soum-winters). Plausibility: the three brownest national summers are 2002, 2007 and 2017, known drought years.
- Death rate vs previous summer greenness: rho -0.27; vs previous summer rain: -0.35. Greenness and rain overlap (rho +0.57).
- Greenness adds a little beyond rain: where rain was normal (>= 70%), brown summers (< 90% NDVI) were followed by disasters in 11.4% of soum-winters (median deaths 1.49%) vs 6.7% (0.80%) after green summers.
- Rules (disaster = death rate >= 6%): chosen rule 65.6% caught / 71.3% false / pays 28.9% of soum-winters; NDVI alone 33.6% / 72.2% / 15.3%; chosen OR NDVI 70.5% / 74.5% / 35.1%. Without 2023/24: 51.7% -> 58.7% caught, false 78.6% -> 81.1%.
- The 284 extra payouts NDVI adds catch 29 disasters (10.2%), LOWER than the 12.7% disaster rate in all soum-winters: the additions are no better than paying at random.
- 2022/23 (the winter the rule missed most): 60 -> 70 of 139 caught; most still missed.
- 2023/24 followed a GREEN summer (median 107% of normal): a snow dzud, not a pasture dzud. 2017/18 followed the brownest summer (92%); NDVI helps most there (46 -> 55 of 65).
Decision: keep the D25 rule unchanged. Report NDVI as a confounder/context variable and as evidence that dzuds differ in cause (drought-driven vs snow-driven), not as a trigger.

## D47 (2026-12-12): Website visual refresh ("more premium")
What: Spectral (serif, SIL OFL, self-hosted; its cyrillic-ext set has Mongolian Ө/Ү, checked) for headlines, chapter statements and big numbers; Golos Text stays for body, charts and controls. Ink taken from the opening's night sky (#14213a); slightly cooler page; hairline-framed panels instead of shadow cards; map layers as underlined text tabs instead of pills; stats set as light serif figures on a hairline (rows on phones); frosted top bar. The 3D opening, data, charts and all text are unchanged.
Why: Delgerbat asked for a more premium feel. One sans-serif did every job, so findings and controls looked the same; card shadows and pills read as a generic web kit.
How: one commented "premium layer" block at the end of the stylesheet in scripts/site_template.html, fonts in scripts/vendor/fonts. Previous template kept at outputs/_unused/site_template_before_premium_2026-12-12.html to undo.
Update (same day): Spectral dropped at Delgerbat's request ("too fancy"); headlines and numbers are back in Golos Text (weight 500). Kept: night-sky ink, cooler page, hairline frames, underlined map tabs, ledger-style stats, frosted top bar. Spectral files moved to outputs/_unused/spectral_fonts/.

## D48 (2026-12-12): NDVI added to the panels; two lake soums left blank; D46 corrections
What: scripts/07c_merge_ndvi.py (runs after 07/07b) turns the NDVI download into data/processed/ndvi_soum_summer_2000_2025.csv and adds two columns to both panels: s_prev_summer_ndvi and s_prev_summer_ndvi_pct_normal (summer Y-1 -> panel year Y, like s_prev_summer_rain_*). Aimag values = simple mean of the aimag's soums, from winter 2000/01. Normal = 2000-2024 (MODIS starts in 2000), unlike the 1991-2020 weather normal.
The panels are read and written as text, so every existing cell is unchanged (checked: byte-identical apart from the two new columns). A first version used pandas defaults and turned "200" into "200.0" in columns with blanks; caught by the site build and fixed the same day before anything was published.
Water check: in Davst (Uvs, 18510) and Khankh (Khuvsgul, 26746) more than half of the images had >10% no-data pixels: the 10 x 10 km box sits largely on Uvs Lake / Lake Khuvsgul, so NDVI measured water (values from -0.02, "% of normal" from -12 to 286). Their NDVI is left blank (28 soum-winters). Gobi soums with low NDVI (normal 0.07-0.10) are real desert and kept. To do when NASA's server answers: move these two points to the nearest all-land cell and re-download.
Corrections to D46: (1) brownest national summers measured per soum-summer are 2002 (0.306) and 2007 (0.313), then 2001, 2004 and 2017 almost tied (0.332-0.335); D46's "2002, 2007 and 2017" came from an average over images. (2) Script 24 now keeps all 4,612 analysis soum-winters (NDVI rule never fires where NDVI is blank), so its chosen-rule numbers equal D26 exactly; extra payouts from NDVI: 276, of which 10.5% disasters (D46: 284, 10.2%). Conclusions unchanged.

## D49 (2026-12-12): Summer 2023 rainfall - our sources disagree (scripts/25_rain_crosscheck_power.py)
Finding: ERA5-Land says June-August 2023 was the driest summer in its record (national mean 92 mm vs 176 mm normal; median soum 50% of normal; 98% of soums under 70%). The raw Copernicus file shows the same (final data, expver 0001), so it is not a processing error on our side. But:
- MODIS NDVI: summer 2023 greenness 107% of normal (median soum); brown only in the west and south.
- NASA POWER (independent rainfall, MERRA-2 corrected with GPCP; 55 sample soums, every 6th analysis soum): median 108% of normal; only 9 of 55 under 70% (ERA5-Land: 53 of 55). Dry in the west (Khovd 64%, Govi-Altai 64%), very wet in the centre (Tuv 179%).
- Mongolia's meteorology institute (IRIMHE summer 2023 review, EASCOF Nov 2023): warm and dry in the west and south.
- Ulaanbaatar had record July 2023 rain and floods (RFA, IFRC).
- Open-Meteo ERA5 (same model family, 22 western soums): 63% of other years - agrees with ERA5-Land, but those soums are in the west and the source is not independent.
Reading: three independent sources say summer 2023 was dry only in the west/south; ERA5-Land says dry everywhere. ERA5-Land 2023 summer rain is probably too dry in the centre and east. UNVERIFIED without station data (NAMEM).
What changes: in 2023/24 the D25 rule paid 327 of 330 soums, mostly because of the rain part. Deep snow alone caught 126 of 168 disaster soums. If summer 2023 rain is treated as unknown, the rule catches 58.4% of disasters (all winters) instead of 65.6% (outputs/ndvi_summary.csv). The "catches snowy dzuds" message holds; "2023/24 followed a dry summer" does not hold nationally.
Decision: keep ERA5-Land as the single weather source (consistent across 1970-2025, D9/D14) and report this conflict and the 58% figure everywhere the 2023/24 result is used (website chapters 04 and 07, research note). The website caption for 2023/24 no longer says "after a dry summer".
To do: ask NAMEM/IRIMHE for 2023 station rainfall; consider ERA5-Land vs station validation for other years.

## D50 (2026-12-12): Website - new findings added
- Map: "Summer greenness" layer (previous summer NDVI, % of normal; brown < 85 ... green > 115) and in the soum details; "Two dzuds" maps gain a greenness button.
- Chapter 06: "Who insures, and who stops" (D44) and "The 2026 change: paying from 5%" (D42).
- Chapter 07: "Not every dzud starts in summer" (D46/D48) and the summer-2023 rain check (D49) inside "The rule we tested".
- All numbers are placeholders filled by scripts/11_build_site.py from outputs/threshold_5pct_vs_6pct_totals.csv, uptake_by_herd_quarter.csv, uptake_after_bad_winters.csv, ndvi_summary.csv, rain_crosscheck_2023.csv. Mongolian text written by Claude: Delgerbat to check.
- Footer credits NASA MODIS (ORNL DAAC) and NASA POWER. Previous build script and template kept in outputs/_unused/ (*_before_findings_2026-12-12).

## D51 (2026-12-14): Rain-source robustness - NASA POWER for every soum (scripts/26_power_rain_all_soums.py)
What: NASA POWER monthly rain (PRECTOTCORR, 1991-2025) for all 330 analysis soums (one point each, the NDVI point); summer rain as % of each soum's 1991-2020 normal; D25 rule re-run with POWER rain.
Findings:
- The two sources drift apart over time: median soum, POWER minus ERA5-Land, -15 points (1991-2000), -3 (2001-2010), +19 (2011-2020), +29 (2021-2025); 2023 +55 (an outlier on top of the drift). One or both records carries a long-term artefact; we cannot tell which without station data (UNVERIFIED).
- Within each summer they agree on WHICH soums were drier (rank correlation 0.44-0.92; 0.84 in summer 2023), but not on the national level in 2023.
- A plain swap (POWER rain, same 70% line) catches 48.1% of disasters: unfair, because POWER's recent summers are almost never below 70% of its own normal in any year.
- Fair comparison: POWER dry line re-set to 84%, which flags the same share of soum-winters (16.0%) as ERA5-Land's 70% outside 2023/24. Caught: 59.1% all winters (ERA5-Land 65.6%); 49.0% without 2023/24 (ERA5-Land 51.7%); false-payout share 72.2% (71.3%).
- Deaths line up better with ERA5-Land rain (Spearman -0.35) than with POWER rain (-0.24).
Decision: ERA5-Land stays the main source (consistent 1970-2025, finer grid, stronger link with deaths). Report the weather-rule result as a RANGE: catches about 50-66% of disasters depending on rain source and on 2023/24, with about 7 in 10 payouts false. The conclusion (a weather rule cannot replace the mortality index; useful as an early flag) is unchanged. Website rain-check note now shows the POWER numbers.

## D52 (2026-12-14): Website quality pass (smoothness and layout)
Smoothness:
- 3D opening drawn at up to 1.5x screen resolution instead of 2x (the flat illustrated scene looks the same; about half the pixels). If frames still come slower than about 45 per second, it drops to 1x automatically.
- Headline fades in the opening use only opacity and movement (no blur filter, which is slow on large text).
- The foreground snow measures where chapter 01 starts once (and on resize / font load), not on every frame.
Layout:
- Laptops: the 3D camp sits further right and the opening headline is slightly smaller, so the headline no longer runs into the corral.
- Less empty space between chapters (128 px instead of 160 px above each).
- The three new findings blocks (who insures; the 2026 change; not every dzud starts in summer) lead with three numbers each and one short sentence; full detail stays in D42, D44, D46-D49. Mongolian rewritten to match (reuses approved wording).
- Data cards: download links aligned at the bottom. Footer line now matches the text width.
Checked: laptop 1440 and 1280 px, phone 390 px; no script errors; no sideways scrolling. Previous versions in outputs/_unused/*_before_polish_2026-12-14.

Update (same day): the AI-assistance sentence is removed from the Mongolian footer at Delgerbat's request; the English footer and AI_USE.md keep it.

## D53 (2026-12-14): "Polar night" redesign and smooth scrolling (Delgerbat's choice of three directions)
Look: the whole page continues the opening's night sky: page #0f1a2c, cards #14223a, text #e8edf3, secondary #b3bfcf / #8c9bb0, lines #22324a. Deaths in warm amber (#e0915a), insurance / "caught" in ice blue (#7fb2e5), false alarms sand (#d9b26a), missed red (#ee7a5e). The opening's closing mist now fades the scene into navy instead of white, so there is no jump from night scene to light page.
Maps and charts: ramps rebuilt for a dark page so that worse values glow brighter (deaths: dim slate -> amber -> pale gold; insured share: dim -> ice blue -> near white; diverging layers have a neutral close to the card colour). Same breaks and legends as before; only colours changed. Death-rate ramp in scripts/11_build_site.py (DEATH_STEPS) and map layers in the page script.
Scrolling: Lenis 1.3.30 (MIT, darkroom.engineering, served from site/vendor/lenis with its licence) gives mouse-wheel and trackpad scrolling a short glide; phones keep their own touch scrolling; off for "reduce motion". In-page links measure their target when clicked and glide there (checked: every menu link lands exactly 64 px below the top). The story easing in the opening was shortened (0.4 s -> 0.2 s) while Lenis runs, so the two do not add up to a sluggish feel.
Checked: laptop and phone screenshots of every chapter, map layers, Mongolian; no script errors; no sideways scrolling. Previous light version: outputs/_unused/*_before_dark_2026-12-14.

## D54 (2026-12-14): Light / dark switch
What: a sun/moon button in the top bar (next to EN/MOH) switches between the dark "polar night" theme (D53, the default, designed to continue the opening) and the earlier snow-light theme. The choice is remembered on the visitor's device (localStorage "dzud-theme") and applied before the page paints, so there is no flash of the wrong theme. Colours glide over about half a second when switching.
How: every colour, including all map ramps and the death-rate colours in the history chart, is now a named CSS variable defined once per theme (dark in the "polar night" block, light in the "light theme" block of scripts/site_template.html; the build script writes var(--d0..d4) instead of fixed colours). The 3D opening is the same night scene in both; in light mode the closing mist fades it into the light page as before.
Why dark stays the default: it is the designed experience; readers who prefer dark text on a light page (easier for long reading in bright rooms) can switch with one click.
Checked: both themes on laptop and phone; map layers including the "Animals lost" dots; Mongolian button label; choice kept after reload; no script errors. Previous version: outputs/_unused/*_before_toggle_2026-12-14.

## D55 (2026-12-15): NSO catalogue mapped; 30 more tables downloaded (scripts/27, 28, 29)
- scripts/27_nso_inventory.py walked the whole NSO PxWeb catalogue: 1,242 tables (outputs/nso_inventory.csv). Keyword flag (English + Mongolian) found 154; many were false matches (pensions, health insurance, crime damages, civil servants).
- Curated list of 30 tables kept (scripts/28_download_nso_extra.py): soum-level young-animal survival (1971-2025), miscarriages, barren females, breeding stock (1991-2025), yaks, herdsmen, herder households (1991-2025), herding-household indicators, wells/reservoirs, other domestic animals; aimag-level adult losses by quarter, young survival by quarter, survival per 100 females, herd-size groups, monthly livestock-product prices, hay and fodder laid in (1960-2025), handmade fodder, sown fodder crops, agricultural land, livestock theft; national disasters and damages by month (1996-2026), insurance premiums and compensation by quarter, livestock asset account; weather-station monthly precipitation, temperature (2005-2026) and snowstorm days; historical tables to 1992 (livestock by aimag from 1918, hay and fodder from 1940, young reared from 1933). Left out: duplicates of tables whose soum version already contains aimag rows.
- All raw answers saved untouched in data/raw/nso_extra/<table>/ (dated). Bag level skipped as in script 02. scripts/29_extra_tables_summary.py counts places, periods and blanks (outputs/nso_extra_summary.csv). Mostly blank as published: monthly prices (67%), snowstorm days (66%), wells (52%), young survival by soum (36%, mostly early years).
- Not yet cleaned or verified: each table gets its own cleaning and verification step before it enters the database.

## D56 (2026-12-15): Weather stations settle summer 2023 - ERA5-Land was wrong that summer (scripts/30_station_rain_check.py)
Source: NSO DT_NSO_2400_026V1, monthly precipitation measured at 29 stations (2005-2026; a 30th row, the first Ulaanbaatar entry, has no usable record). Each station placed in its aimag by geography (Ulgii 183, Altai 182, Uliastai and Tosontsengel 181, Ulaangom 185, Khovd 184, Tsetserleg 265, Bayankhongor 264, Bulgan 263, Erdenet 261, Arvaikheer and Kharkhorin 262, Murun and Khatgal 267, Choir 342, Darkhan 345, Sainshand and Zamiin-Uud 344, Mandalgovi 348, Dalanzadgad and Khanbogd 346, Sukhbaatar town, Baruunkharaa, Zuunkharaa 343, Zuunmod 341, Choibalsan 421, Baruun-Urt 422, Undurkhaan 423, Ulaanbaatar 511). Measure: June-August rain as % of the 2005-2022 average, for stations and, over the same years, the median of each aimag's soums in ERA5-Land and NASA POWER.
Summer 2023: stations median 95% (dry, under 70%, at 7 of 29: Ulgii, Altai, Sainshand, Zamiin-Uud, Dalanzadgad, Khanbogd, Undurkhaan; very wet in the centre, e.g. Mandalgovi 176%, Arvaikheer 154%); ERA5-Land 55% (29 of 29 dry); NASA POWER 104% (4 of 28 dry). Typical gap from the station: ERA5-Land 49 points, POWER 15.
Every other summer 2005-2025: ERA5-Land national median within a few points of the stations (e.g. 2017: 78 vs 78; 2022: 88 vs 88); typical gap 17 points (POWER 14); agreement on which places were drier 0.59 (POWER 0.69). In 2023 ERA5-Land still ranked places correctly (0.77) but put the whole country about 40 points too dry.
Decision: ERA5-Land stays the main weather source (consistent 1970-2025, fits deaths best, D51). Summer 2023 rain from ERA5-Land is flagged as wrong in level (to add as a quality flag column). The weather-rule result for 2023/24 is reported with summer-2023 rain treated as unknown: 58.4% of disasters caught over all winters (outputs/ndvi_summary.csv), not 65.6%. Supersedes the "UNVERIFIED" in D49. The station table becomes a dataset in the hub.

## D57 (2026-12-15): The 30 new tables cleaned and checked (scripts/31_tidy_nso_extra.py, 32_verify_extra.py)
Tidy format: data/processed/extra/<name>.csv, one row per place x period x category: place code, English and Mongolian names (Mongolian from NSO's Mongolian table descriptions), level, aimag code, each category in English and Mongolian, period as NSO writes it, year, value. Blank (unpublished) values dropped (counts in _manifest.csv). About 650,000 rows.
Findings while checking:
- NSO's quarterly tables are RUNNING TOTALS since January (quarter 4 = the year). Quarter 4 of adult deaths matches the verified yearly deaths to the 100 heads in 265 of 308 aimag-years; differences only in years revised after the quarterly report (2011, 2012, 2015, 2016); 2025 quarterly figures are still provisional. This gives, for the first time, WHEN animals died (e.g. 2024: about 6.3 million in January-March, 1.8 million in April-June).
- Table DT_NSO_1001_022V4 is titled "number of herder households", but NSO's own note says it counts households WITH LIVESTOCK (herder households are one part of these). 2025: 247,950 households with livestock vs 195,526 herder households (027V1). Renamed in our files to livestock_owning_households_soum.
- Young-animal survival by soum: soum values exist only from 1991 (before 1991 only 2 soums); aimag and national values from 1971.
- Before about 2014, soum figures in NSO's own tables often do not add up to the aimag figures (up to half of the groups in 1991; 10-20% in the 2000s); from 2014 they do. Breeding stock does not add up in 1995, 2000, 2005, 2010 and has no national total in 1998. Same pattern as L20. Kept as published, flagged (L27).
- Livestock theft: the national total is always about 100 cases higher than the aimags together (cases not assigned to an aimag; a definition, not an error).
Rules: duplicates; soums -> aimag and aimags -> national for count tables, judged from 2014 onward, allowed gap = NSO rounding (half the last digit per part added) or 0.5%, at most 10% of groups; cross-table checks (quarter 4 vs yearly tables; households with livestock >= herder households in 5,787 of 5,789 place-years); plausible ranges for station rain and temperature.
Result (outputs/extra_verification.csv): 4 verified by an independent table (adult deaths by quarter, young survival by quarter and by soum, households with livestock), 26 consistent, 0 failing.

## D58 (2026-12-15): Per-soum insurance thresholds - where they are, not yet extracted
The thresholds are set by government resolution every three years, each with an appendix ("Малын индексжүүлсэн даатгалын босго үзүүлэлт"): 2018 No. 33 (2018-2020), 2020 No. 219 of 16 Dec 2020 (2021-2023), 2023 No. 473 of 27 Dec 2023 (2024-2026), and the 4 Feb 2026 decision (2026-2028; first threshold 5%). Source: legalinfo.mn (lawId 16123495517411 and linked acts), accessed 2026-12-15.
The resolution text is public (Word file saved: data/raw/legal/threshold_resolution_2020_219_appendix.docx - despite the name it holds the resolution body only). The appendix with the numbers loads only inside the website (separate act id 1594091809248) and is not served as text; no gazette PDF with it was found. UPDATE same day: all five appendices found and read as text (not scans); see D61.

## D59 (2026-12-15): The website lists the whole database
Chapter 09 now has "Everything else in the database": the 30 extra NSO tables in 7 groups, each with plain English and Mongolian names (written by hand in scripts/site_catalogue.py), years, finest level, row count, check status, file size, a download link and a link to the original NSO table. Years, rows and status come from _manifest.csv and extra_verification.csv, so they cannot drift from the files. "Cross-checked" = matched against a separate table (D57); "Checked" = no duplicates and, where it applies, sums add up; hovering the status shows the exact checks. The tidy CSVs are copied to site/data/extra (56 MB; largest 13 MB, within GitHub Pages limits). Local only until the user decides to publish.

## D60 (2026-12-15): Codebook for the 30 extra tables; audit extended
docs/codebook_extra.csv (scripts/33_codebook_extra.py): every column of every extra table, meaning in English and Mongolian, unit of 'value' in both languages, NSO's own definition and link. Units come from NSO's metadata. Before trusting them, national values were compared with figures we already hold (e.g. the asset account's 2023 opening herd = 71.1 million = the end-2022 census; households with livestock 247.95 thousand = 247,950 in the herd-size table). Rewritten labels, each explained in 'unit_note': a misspelling ("thousan heads"), two units given only in Mongolian, survival rate labelled "Heads" (really young per 100 breeding females), theft "number" (= cases), snowstorm "Number" (= days), disasters "other" (unit is in each indicator name). Price units per kg / per piece are UNVERIFIED (not in the metadata).
18_audit.py now also checks the summer-2023 rain flag, that all 30 extra files exist with the row counts in the list, that none fails its checks, and that the website downloads equal the database files. Result 2026-12-15: 31 pass, 7 known warnings, 0 fail.

## D61 (2026-12-15): Official insurance thresholds for every soum, 2015-2028 (scripts/34, 35) - supersedes the flat 6% in D36 and the 6%->5% framing in D42
Sources (legalinfo.mn, accessed 2026-12-15; raw copies in data/raw/legal/): appendices of government resolutions 2015 No.123 (30 Mar 2015), 2018 No.33 (31 Jan 2018), 2020 No.219 (16 Dec 2020), 2023 No.473 (27 Dec 2023), 2026 No.39 (4 Feb 2026). 2015/2018 appendices are web pages (the site shows them with &showType=1); 2020/2023/2026 are Word files downloaded as published. Law: Index-based Livestock Insurance Law 2014, art. 7 (thresholds set per soum by government every 3 years; first threshold = herder's own risk, second = above it the state reinsurer pays, art. 11.1; default 5% / 30%, government may move them 1 / up to 5 points).
What the tables say: 2015-2025 one row per aimag ("all soums"); first threshold 5% or 6%, second 25% or 30%. 2026-2028 one row per soum (335 rows): first 4% in 140 rural soums, 5% in 165, 6% in 25; second 25% (223) or 30% (107). So the earlier site text "6% for many years, lowered to 5% in 2026" was wrong on both counts and is corrected.
Choices: insurance_year = year of the June count that measures the losses (= panel year; winter 2023/24 -> 2024), following the law's coverage period (art. 4.1.6). No.473 was set for 2024-2026 but replaced by No.39 on 4 Feb 2026, so it covers 2024-2025. Aimag-wide rows are given to every NSO soum of the aimag. Name matching by Mongolian name within the aimag; one spelling alias (resolution 'Дарви' in Govi-Altai = NSO 'Дарив', 18216). Villages Tsagaannuur and Khatgal (zero animals in NSO) are not in the 2026 table.
Effect on our numbers (scripts/35, same method as scripts 20/21, only the threshold changes): 2023/24 estimate ₮15.5bn vs ₮16.8bn paid (-7.8%; flat 6% by species gave -11.4%); 2014/15-2023/24 ₮27.2bn vs ₮26.1bn reported paid since 2014 (+4%). Of the 2023/24 amount ~₮4.7bn falls above the second threshold (state reinsurer layer). Replaying 2014/15-2024/25 with the 2026 soum thresholds: payouts +6% (₮27.2bn -> ₮28.8bn; +9% without 2023/24), soum-winters paid 965 -> 1,086, payouts per ₮100 premium ₮80 -> ₮85. The website's insurance chapter now uses these numbers; scripts 20/21 are kept (their flat-threshold results are still used in older D-records and the audit) but no longer shown on the site.

## D62 (2026-12-16): New opening "the herd that disappears" (scripts/site_herd.py), built as site/herd.html for comparison; index.html unchanged
What: a unit chart replaces the 3D ger opening. One dot = 100,000 adult animals, dots grouped in 10 x 10 squares (= 10 million). Steps: herd entering winter 1999/2000 -> 1999-2002 (three dzuds) -> 2009/10 -> 2023/24 -> all three together. In each step the animals that died move from the end of the herd into a pile below; the pile keeps earlier winters, one amber shade per winter. Numbers come from the same NSO national series as chapter 01 (build asserts 2009/10 is still the worst winter): herds 33.6 / 44.0 / 64.7 million (336 / 440 / 647 dots); deaths 11.2 (2000+2001+2002) / 10.3 / 9.4 million (112 / 103 / 94 dots); 30.9 million in all (309 dots). 1999-2002 is stated as "the equivalent of 33% of the herd that went into the first of them" because births in between are not shown.
Why (research, accessed 2026-12-16): pictograph/unit charts help memory and engagement without hurting accuracy (Haroz, Kosara & Franconeri, CHI 2015); large numbers stop being felt ("psychic numbing", Slovic), so the unit is fixed, grouped in 10 x 10 squares and stated in words; human-shaped charts have small effects on empathy (Boy et al. 2017; Morais et al. 2022), so no melodrama - real numbers only; scroll hijacking disorients readers (Nielsen Norman Group; Bostock), so normal scrolling, steps that play once when reached, visible step buttons to see the length and jump, "Explore the data" on the first screen; reduced-motion users get each step's end picture (WCAG 2.3.3); rural mobile internet in Mongolia is slow, so the 2.8 MB 3D library and snow/mist effects are not loaded on this page.
Design: same dot size in every step (piles comparable across winters); herd in the neutral text colour, deaths in the site's existing amber death ramp (no red); last frame dims the herd so the pile stands out. Mobile: chart above, text below, shorter text on small/short screens (checked at 390x844 and 375x667), key in short form. Drawing cost about 0.3 ms per frame; redraws only while dots move.
Checked: desktop 1440x900 dark and light, English and Mongolian, reduced motion, phone sizes, step buttons, theme/language switch mid-story, resize; no script errors.
Open: replace the 3D opening on index.html only after the owner compares both pages.

## D63 (2026-12-16): Herd opening rebuilt for smoothness and drama (owner: "clunky and buggy")
Causes of the clunky feel: each step restarted from scratch, scrolling back snapped instantly, the big number swapped instead of counting, text blocks cross-faded over each other, and survivors shuffled across the herd while it regrew (dots crossing).
New engine: every dot is a particle that keeps its position and glides to its next place, so any scroll (forward, back, fast, skipped steps) is continuous. A winter now plays in three beats: the herd regrows (survivors stay put, new animals appear at the end; the year rolls like an odometer, e.g. 2001/02 -> 2009/10); dots die at random places across the herd (each swells with a soft glow, turns amber and falls into the pile); survivors close ranks. The big number counts up 0.1 million per dot as each one lands, and rolls (never jumps) when going back or to the total; it is dimmed while the year rolls. Final step: herd fades back, a wave runs through the pile, total rolls to 30.9 million. Which dots die is random but fixed (seeded), so it plays the same every time.
Checked: frame-by-frame captures of a full winter and the ending; 40 random fast scrolls then each step's settled state is exact (herd 336 / 224 / 337 / 553 dots, pile 112 / 103 / 94, number 11.2 / 10.3 / 9.4 / 30.9); phone 390x844; reduced motion shows end states with no movement; no script errors. Variable names prefixed with h to avoid clashing with the page's other code.

## D64 (2026-12-16): Herd opening driven by scroll position, not by a timer (owner: "lagging", "too quick of a scroll")
The D63 version played a ~5 s animation on its own clock after each step was reached, so it ran behind the reader, and each winter had only ~0.5 screen of scroll, so normal scrolling skipped through it. Now the picture is a pure function of scroll position: each winter has about a screen of scroll (opening 560vh desktop, 520vh phone), split into regrow + rolling year (16%), deaths (50%), survivors close ranks (14%), and a still pause (20%) for reading. Stopping holds the picture; scrolling back rewinds it exactly; nothing plays by itself except the herd settling in on page load. The number counts dots as they land in the pile. Text: the outgoing block fades in 0.18 s before the next one appears (no overlapping text). Step buttons land on each step's finished picture. Reduced motion: each step's finished picture.
Checked: frames at 8 scroll positions through 2009/10, settled numbers 11.2 / 10.3 / 9.4 / 30.9 at the end of each step, 40 random fast scrolls with no errors, 0.26 ms per frame, phone 390x844.

## D65 (2026-12-16): Herd opening becomes a one-screen film (owner: "just one animation that takes up the whole screen and then goes to the main things")
The opening is now one screen tall and plays once on load as a ~20 s film on a single clock: title 3.2 s, then 1999-2002, 2009/10 and 2023/24 at 4.4 s each (regrow + rolling year, deaths, close ranks, pause), then the total 3.6 s. No scroll-driven steps. When it ends, the page glides to chapter 01 - only if the reader has not scrolled, clicked, touched or pressed a key. Controls: thin progress bar, step markers that jump to a step, Skip (goes straight to the site) which becomes Replay at the end. If the opening leaves the screen or the tab is hidden it stops drawing (finishes or pauses). Reduced motion: the finished picture, markers show each step's end, no automatic glide.
Checked: playback measured at a steady 60 frames per second (1,258 frames, every gap 16.7-16.8 ms); automatic glide lands on chapter 01; Skip works on a phone; numbers at the end of each step as before (11.2 / 10.3 / 9.4 / 30.9); no script errors.

## D66 (2026-12-16): The opening becomes a full-screen film (owner: "a whole cinematic, take up the entire screen")
A fixed overlay covers the whole screen (including the top bar) on first visit and plays a ~26 s film on one clock: a large centred title card, the herd assembling across the screen, each dzud with a large year (rolling between dzuds) and a large amber counter that counts the dead as they land, then the 30.9 million total. Then it fades out to the site and glides to chapter 01. Page scrolling is paused during the film; scrolling, swiping or pressing a key skips it, as does the "Skip intro" button; a thin progress line runs along the bottom. Plays once per visit (sessionStorage); not for reduced motion or when the link points to a section further down (e.g. #map). The top of the page keeps a still version (each winter selectable) with "Replay the film". One drawing engine (herdView) paints both canvases.
Checked: 60 frames per second during playback (1,599 frames, one 33 ms frame); ends with the site at chapter 01; reload in the same visit shows no film; a wheel on a phone skips to the site; no script errors.

## D67 (2026-12-16): First scroll explains the film instead of skipping it (owner: "a first-timer would scroll right past not knowing it is a movie")
A first scroll is a reflex, so it no longer skips. It shows "This is a 26-second film. Scroll again to skip." and pulses the Skip button; a seconds countdown sits next to Skip from the start, with the progress line at the bottom. A deliberate new scroll (a separate gesture, more than 2.2 s after the note appeared) skips, so nobody is trapped; one long flick or trackpad momentum counts as one gesture. Esc skips at once; arrow/page keys show the note. On phones the note sits under the Skip button so it does not cover the film's text.
Checked: reflex scroll -> film keeps playing with the note; scrolling again while reading -> still playing; a later separate scroll -> film ends and the site appears; Esc ends it; no script errors.

## D68 (2026-12-16): Back to a scroll-driven opening, full screen, with slow controlled scrolling (owner: "a scrollable animation ... make the scrolling slow and controlled")
Replaces the auto-playing film (D65-D67). The opening is a full-screen sticky stage (the top bar slides away while it fills the screen and returns after) whose picture is a pure function of scroll position, using the film's cinematic layout: title card, herd assembling, each dzud with a large rolling year and an amber counter, the total. Inside the opening the mouse wheel / trackpad moves half as far as normal (Lenis wheelMultiplier 0.5, smoother lerp 0.065; set on both Lenis and its internal virtualScroll copy, which Lenis 1.3 keeps separately) and returns to normal speed on the rest of the site. Length 400vh desktop (~54 wheel notches, about 11 per winter including a still pause), 480vh phones (native finger scrolling, not slowed). "Scroll slowly" cue on the first screen, progress line at the bottom, "Skip to the data" link top-right. Nothing plays on its own.
Checked: one 100 px wheel notch moves 50 px in the opening and 100 px after it; 60 fps while scrolling (all frames 16.7-16.8 ms); step numbers 11.2 / 10.3 / 9.4 / 30.9; phone 390x844; no script errors.

## D69 (2026-12-16): The opening is a still picture with a two-second entrance; the 3D ger opening is retired
After D62-D68 (animated and scroll-driven versions), the owner asked "do we really need this animation, be honest". Answer: no - the opening has one job (say what the site is and why it matters in a few seconds, then get out of the way), and long animations cost time and can feel laggy on some devices. Now: one screen with the headline, "30.9 million adult animals died in three dzuds", one line of context ("more than half the size of Mongolia's herd today, 58.1 million at the end of 2025" - latest NSO national count, so the comparison is between real figures, not a mixed-year frame), "Explore the data" and "Download the database". Right: the dot chart (herd today above, the dead of 1999-2002 / 2009/10 / 2023/24 below, 1 dot = 100,000). Motion: once on load, ~2 s - text rises in, the herd fades in as a wave, the dead drop in winter by winter while the number counts up to 30.9. Hover or focus a row of the ledger key to light only that winter's dots. Reduced motion: the finished picture. Built into site/index.html by scripts/site_herd.py; the 3D ger scene (three.js, site_ger.js) and the snow/mist are no longer shipped (moved to outputs/_unused/site_3d_opening_2026-12-16/; source kept in scripts/). Site without data: about 0.8 MB.

## D70 (2026-12-21): Restyle as a statistical bulletin to remove the "AI-generated" look
Owner: the site "still looks like AI"; the MNUMS website (mnums.edu.mn) has the same look. Check: MNUMS loads Golos Text + PT Serif + IBM Plex Mono from Google Fonts - Golos Text was our font. Research on AI-looking sites (Adrian Krebs' scoring of 1,590 Show HN sites; a benchmark of Claude's unguided pages; design anti-pattern lists, accessed 2026-12-21) matched our page on: permanent dark theme with grey text; banner rows of big number + small label (24 on the page); numbered section labels over every heading; numbered step timelines with dots; boxed cards everywhere; the same skeleton in all nine sections; short dramatic headline fragments; no date, version, citation or visible sources.
Changes: font Commissioner (OFL; self-hosted; covers Mongolian Cyrillic incl. Ө Ү and the tögrög sign ₮; owner chose it over Literata+Commissioner and Vollkorn+Commissioner from a specimen sheet; Fira Sans dropped because it lacks ₮). Light page by default (dark kept as a switch). Numbered labels removed; headlines rewritten as one plain, specific sentence (EN and MN) at reading size; number banners turned into table rows; step timelines turned into plain rows; card boxes removed; controls squared; "show/hide" notes instead of chevron accordions; every chart is a numbered figure (Figure 1-6) with a visible source line; masthead in the opening (what the dataset is, version 0.4, data date, "How to cite"); a "How to cite" block (anonymous, no author name, address filled from the page) and version/date in the footer. Opening headline: "In three dzuds since 1999, Mongolia lost 30.9 million adult animals" with a standfirst instead of a giant number; text no longer rises in (only the dot entrance remains). SITE_VERSION and DATA_UPDATED (2026-12-15, the latest download, not the build date) are set in 11_build_site.py. Golos files moved to outputs/_unused/golos_font_2026-12-21/; the earlier template is at outputs/_unused/site_template_before_bulletin_2026-12-21.html.
Checked: desktop light and dark, Mongolian, phone 390 px; no script errors; audit 34 pass, 7 known warnings, 0 fail.

## D71 (2026-12-21): Underline in the top menu
Menu links (Dzud, Map, Insurance, Data) get a thin underline on hover/focus and under the section being read (sections without their own link count under the nearest linked section above: Two dzuds -> Map; weather insurance and early warning -> Insurance). Marked with aria-current for screen readers. Checked at every section.

## D72 (2026-12-21): Dzud types follow the official definition
The site said herders name three kinds of dzud. Government Resolution No. 286 of 2015 ("Ган, зудын байдалд үнэлгээ хийх журам", section 3.3; copy saved in data/raw/legal/) names five - цагаан, хар, туурайн, шуурган, төмөр буюу мөсөн - and defines white, black and iron/ice dzud and "near-dzud" (зудархуу) with snow depth/density and temperature thresholds (white dzud: density >= 0.25 g/cm3; depth > 25 cm mountain/forest steppe, > 22 cm steppe, > 12 cm Gobi; temperature >= 3 C below normal). The "Kinds of dzud" note now quotes these, cites the resolution, and states that our "6% of adult animals died" definition is loss-based and different. The saying "зуд зунаас" was taken out of this note to keep it to the official definition; it is still sourced in docs/dzud_causes_sources.md (gogo.mn, accessed 2026-11-28) and used in D25-D27. (Correction 2026-12-21: an earlier version of this entry wrongly said it had no source.) Idea for later: test our weather rule against these official criteria.

## D73 (2026-12-21): Final version 1.0 - the 2026 thresholds get their own section; wording checked against official Mongolian texts
- New section #thresholds after the insurance record, with Figure 7 (first threshold by soum, 2026-2028, from the Resolution No. 39 appendix) and the replay of past winters with the new thresholds (moved from #record). Headline: 1,086 paid soum-winters instead of 965 since 2014/15. Compared with 2025: lower in 186 soums, same in 131, higher in 13 (Ulaanbaatar districts excluded, as in the other counts).
- The map is drawn in the browser from the interactive map's soum shapes (no second copy of the boundaries); tooltips give each soum's 2026 and 2025 threshold.
- Terminology, from the official texts:
  - "Basis risk" in Mongolian is "суурь зөрүү", the term used in Parliament's impact assessments for index insurance (lawforum.parliament.mn), not "суурь эрсдэл".
  - Our 6% loss definition is called "их хорогдол" in Mongolian, not "зуд", because Resolution No. 286 of 2015 defines зуд by weather criteria. English keeps "disaster".
  - "Snow dzud" is "цагаан зуд" (the official name).
  - The insurance index is "сумын малын хорогдол" from the year-end and half-year counts (Law on Index-Based Livestock Insurance, art. 4.1.2); added to a new "Terms used on this site" glossary (8 terms, EN/MN).
- Hero text no longer says the dataset has "insurance payouts for every soum" (soum payouts are not public); it now lists uptake and official thresholds.
- Insurance history: "began as a World Bank-supported pilot in 2006 and became law on 13 June 2014".
- Removed the last template tells: colon-style headings ("Our check: ...", "The 2026 change: ..."), the arrow in "66% -> 70%", middle dots. The MN footer now carries the same AI-assistance credit as the English one; MN details toggles read (харах)/(хураах).
- SITE_VERSION 1.0; DATA_UPDATED 2026-12-21 (Resolution No. 286 downloaded that day).

## D74 (2026-12-21): Separate pages and a "Your soum" page
Delgerbat's feedback on v1.0: too long and dense, no clear logic from one part to the next; wants it to feel like a data product (search a soum, see its story), for herders and officials as well as everyone else.
- The one long page is now six pages in the same file (scripts/site_pages.py, called last by 11_build_site.py):
  Home (opening figure + where to start) | Your soum | Part 1 Dzud | Part 2 Insurance | Part 3 Early warning | Data.
  Each part opens with its question as a title, and ends with a link to the next part, so there is one reading order.
- "Your soum": search in Mongolian or English (soum or aimag name). Shows herd size, 2023/24 losses vs the national figure, the worst winter, the 2026 threshold vs 2025, insured households, a chart of losses each winter against the soum's own threshold of that year (national figure marked), which winters passed the threshold, and the weather of the worst winter. Shareable link #soum/<NSO code>. The map's soum panel links to it.
  Rules: total losses above the threshold are shown as "above the threshold"; the text says insurance pays species by species, so this is not the same as a payout. Summer 2023 rain is not shown (ERA5-Land error, see L-entries on the rain check).
- Links use #page-<name>; old section links (#cite, #thresholds, #map...) still work and open the right page. Back and forward buttons work. Without JavaScript all pages show one after another.
- Phones get a bottom tab bar (the top menu was hidden on phones before).
- The scroll-following menu underline (D71) is replaced by the current page's underline.
- The map panel's Mongolian weather-rule words now use "их хорогдол" (D73).

## D75 (2026-12-21): Back to one page, with the map first (supersedes the page split in D74)
Delgerbat: did not like separate pages ("it just lost it"); the map is the strongest part and should lead; everything else stays.
- One continuous page again. Order: map (now Figure 1, with the masthead, title and soum search) -> soum profile (appears under the map) -> herd figure (Figure 2) -> history (Figure 3) -> how a dzud builds -> two dzuds -> insurance -> what it paid -> 2026 thresholds -> weather rule -> early warning -> data.
- Kept from D74: the soum search (Mongolian or English), the soum profile, the #soum/<code> link, the phone tab bar, the map panel's "Open this soum's profile" link. Choosing a soum also outlines it on the map.
- Dropped from D74: page headers ("Part 1 of 3"), "Next" links, the start list.
- The scroll-following menu underline (D71) is back and also covers the phone tab bar.
- On a 1440x900 screen the map now starts about 600 px down (the title, search box and controls sit above it).
- scripts/site_pages.py is generated from the D74 version by outputs/_unused/make_site_pages_D75.py; the D74 file is kept in outputs/_unused/site_pages_separate_pages_D74.py.

## D76 (2026-12-21): Soum search works the same in both languages
Delgerbat: "find a soum is messed up with different languages". Tested 21 searches in each language; fixes:
- The hint text in the box was half English, half Mongolian. Now one language at a time ("Find a soum or aimag, in English or Mongolian" / "Сум, аймгийн нэрээр хайх (монгол, англи)"), also when the page opens in Mongolian.
- Results are in the page language; when the typed name is in the other script, that spelling is shown in brackets (e.g. "Bayan-Ovoo (Баян-Овоо)").
- Latin spellings of Ө/Ү are folded: Öndör, Ondor, Undur and Өндөр all find Bayan-Undur; Hentii finds Khentii (Cyrillic names are also matched through a simple romanisation, two variants).
- Exact name matches come first (Murun before Bukhmurun), then names that start with the search, then names containing it, then aimag matches.
- Ulaanbaatar's units are districts: "Sukhbaatar district, Ulaanbaatar city" / "Сүхбаатар дүүрэг, Улаанбаатар хот" in the search, the soum profile and the map's pop-up (they were labelled "soum, Ulaanbaatar aimag").

## D77 (2026-12-21): Read-through as a first-time visitor
Delgerbat asked whether everything makes sense. Fixes after reading the whole page top to bottom (EN and MN):
- The opening never said what a dzud or a soum is. The map's subtitle now defines both in one sentence each.
- The herd figure kept its old opening buttons ("Read the findings", "Download the data") in the middle of the page; removed.
- Figure numbers were out of order (7 before 6); now 1-7 in reading order.
- "Deep snow explains..." was causal language (rule: association, not causation). Now "The 2023/24 losses follow the deep snow; the 2022/23 losses do not." The 2023/24 caption was rewritten in plain order.
- Threshold headline used the word "soum-winters" before defining it. Now "Under the 2026 thresholds, insurance would have paid out 121 more times since 2014/15", and the subtitle defines the count.
- The weather section showed results before saying what the rule is or why anyone would use weather. A subtitle now gives both (weather is known sooner; the rule: snow > 4 cm deeper than usual, or summer rain < 70% of usual).
- The pasture-greenness numbers now say what they are (% of normal), and the "10% vs 13%" figure is explained in words.
Left as is (judgment calls, raised with Delgerbat): the map's "Weather rule" tab appears before the rule is explained further down; the insurance part is the densest part of the page.

## D78 (2026-12-22): Warmer, more tactile, easier for a first-time reader
Delgerbat: likes the clean design, but wants more premium and human touch (bulkier, rounded, some depth), simpler for a first-timer, and some visuals; chose to fold the dense insurance extras; not a fan of the weather rule on the map.
- New build step scripts/site_visuals.py (after site_pages.py):
  - "In short" (after the map): four rounded tiles with the key numbers in plain words, each linking to its part of the page. The numbers are read from the built page, so they always match their sections (30.9 million; 74%; +121; 63% by 1 January, "along with many false alarms").
  - Small flat illustrations (inline SVG, no external images) for the three stages of a dzud (dry summer, hard winter, spring) and the four steps of insurance (losses, count, threshold, payout). Light and dark versions.
  - Rounded panels with soft depth for the tools only: map, soum profile (white, raised); calculator, threshold map, two-dzud maps (soft grey). Text sections stay flat, so the page does not become a wall of cards.
  - Pill-shaped controls (map options, winters, thresholds, toggles); search box raised.
- "Our check against real payouts" and "Who insures, and who stops" are folded behind one "More: ..." link in the insurance record.
- The "Weather rule" option is removed from the map (the rule is still explained and tested in its own section).

## D79 (2026-12-22): A simpler opening
Delgerbat: the opening had too much at first. Before the map, a visitor met a project line, a title, a three-sentence subtitle, a search box, seven option buttons, a figure label and fifteen winter buttons.
Now: title, one sentence (what a dzud is, 330 soums), the search box ("Find your soum or aimag"), then the map panel with two controls:
- "Show" dropdown (the seven map options, same order, both languages), next to "Winter 2023/24".
- One winter slider under the map (first and last winter at its ends) with Play. The old buttons stay in the page, hidden, and still drive the map; the slider and dropdown press them (scripts/site_visuals.py, CTL_JS).
- The project line (version, date, how to cite) is no longer at the top; it remains in the footer and in "How to cite" under Data.
- "Figure 1" caption moved under the map.

## D80 (2026-12-22): Notebook theme
Delgerbat's girlfriend: the site still looked "AI / Claude design". Agreed: D78's rounded cards, soft shadows, pill buttons and stat tiles are the standard AI-site kit. Two mockups were made on the real page ("poster": deep blue, heavy type; "notebook": squared paper, handwritten notes); Delgerbat chose the notebook.
- Squared-paper background (like a Mongolian school дэвтэр) behind the opening only.
- Drawn outlines (1.5 px ink, 3 px corners) instead of soft cards; no shadows; controls square-cornered instead of pills.
- Key numbers in "In short" highlighted as with a marker.
- Handwritten notes in blue pen (Caveat, SIL OFL, self-hosted with Cyrillic incl. Ө/Ү; scripts/vendor/fonts/caveat.css), kept to four, all in both languages:
  1. above the search: "start with your own soum";
  2. on the map: names the hardest-hit soum of the winter on screen, with a drawn arrow to it (computed from the data each time the winter changes; only on the "Share that died" view; soums with fewer than 5,000 adult animals and Ulaanbaatar districts are skipped; hidden on phones);
  3. by the payout calculator: "try moving the slider";
  4. by the threshold map: "darker blue: the family carries more of the loss itself".
- Illustrations from D78 kept (they fit a hand-made notebook).

## D81 (2026-12-22): Release candidate for deployment
Checks run on the built page (Playwright): no script errors or console errors; no requests to other sites (fonts, scripts and data are all served with the page); every in-page link has a target; all 38 local download links exist; no "localhost" and no root-absolute paths (works in a GitHub Pages subfolder); every input labelled; every chart has a text label; Mongolian mode has no untranslated text (only the English glosses in the glossary, on purpose). Audit 34 pass, 7 warn, 0 fail.
Changes:
- Weather part shortened: "Not every dzud starts in summer" now sits with the exact rule behind one "More" link.
- The 30-table list sits behind "Show all 30 tables".
- Page title and descriptions rewritten (they predated the insurance work); link-preview tags added (og:type, og:image, twitter:card). Preview image share.png (1200x630, the 2023/24 map on squared paper), stored in scripts/vendor/ and copied by the build.
- SITE_URL setting in 11_build_site.py: once the public address is known, set it and rebuild, so link previews get an absolute image address (Facebook, LinkedIn need one) plus og:url and canonical.
- Tab icon redrawn in the notebook palette (ink square, white ger, rust door).
Not done (needs Delgerbat): deciding where and under what name the site is published (see docs/PUBLISH_CHECKLIST.md, "Decide first").

## D82 (2026-12-22): Going live; only the website public
- The live site (https://delgerbat1.github.io/dzud-risk/) was the 15 December version. SITE_URL set to that address so link previews work; change it if a custom domain is bought later (GitHub Pages then redirects the github.io address to the domain).
- The publish workflow now runs on every push to main that changes site/ (and can still be run by hand).
- Delgerbat wants only the website public, not the repository. GitHub Pages works from a private repository only with GitHub Pro (free for verified students via the GitHub Student Developer Pack). Order matters: get Pro first, then make the repo private; making it private on the free plan takes the site down.
- Note: the site's download links make the data files public anyway (that is the point); scripts, raw downloads and notes become private.

## D83 (2026-12-22): Repository brought up to date for version 1.0
- Full rebuild from raw files (`run_all.py`, no downloads; 35 steps): no failures; audit 34 pass, 7 warn, 0 fail. Of 137 data/output/doc files, 135 rebuilt byte-for-byte identical; 2 differed only in the committed copy being stale: `outputs/nso_extra_summary.csv` (old table name before the D57 rename) and `outputs/rain_crosscheck_2023.csv` (same numbers, "34" instead of "34.0"). Rebuilt copies committed.
- README (status, website, new files, rebuild order 27-35, verification, sources), SOURCES.md (30 NSO tables, the law, five threshold resolutions, Resolution 286, payout news, fonts), CITATION.cff and .zenodo.json (version 1.0.0, thresholds and extra tables) and AI_USE.md (website; database instead of a paper) updated. AI_USE is in Delgerbat's voice: he should re-read it.
- Privacy scan of tracked files: no keys, passwords or credentials; no internship data. Largest tracked file 13 MB.
- Data are as of the 21 December 2026 downloads; NSO's year-end 2026 livestock count is the next update (expected early 2027; check then with `run_all.py --download`).

## D84 (2026-12-22): Website moved to Cloudflare Pages: https://zud.pages.dev/
Delgerbat did not want his GitHub username in the address and has no budget for a domain. Cloudflare Pages (free plan) publishes the site/ folder from this repo on every push to main, at zud.pages.dev, and works with a private repository, so GitHub Pro is no longer needed to keep the code private. Settings: project "zud", branch main, no build command, output directory "site". Limits checked: 25 MiB per file (largest 13 MB), 20,000 files, 500 builds a month.
SITE_URL, README, CITATION.cff and .zenodo.json now use https://zud.pages.dev/. The GitHub Pages copy stops working once the repo is private; nothing important links to it yet.

## D85 (2026-12-24): polish pass against a design checklist
- Fixed: the calculator's handwritten note pushed phones (375 px and narrower) into sideways scrolling; it now sits inside the screen, and `overflow-x:clip` guards the page.
- Removed the full-width rules between sections and the row rules in the number lists; spacing separates them. Card outlines and the squared paper stay (the notebook look of D80).
- Buttons, tabs and the layer menu never wrap their text; the three-button switch tightens on very small phones instead.
- The yellow highlight in "In short" now extends a little past the number on both sides, so the number stays aligned with the text below it.
- The handwritten-note blue was moved onto the same hue as the site blue (#1f58a3, 214 degrees).
- Added twitter:title, twitter:description, twitter:image, og:site_name, og:locale (en_US, alternate mn_MN) and a 180 px home-screen icon (scripts/vendor/apple-touch-icon.png).
- Checked and already fine: focus rings (2 px on every control), no thin weights on small text, shadows tinted navy, no CSS animations (the year Play steps by winter), no fading gradients, no code blocks or quotation blocks, red always paired with words. Kept: the map's cream-to-brown loss scale shifts hue slightly on purpose so its five steps stay distinguishable.
- Audit after the change: 34 pass, 7 warn, 0 fail.

## D86 (2026-12-24): "not vibe-coded" pass
Checked at 320/375/768/1280 px in English and Mongolian. Changed:
- The map heading ("2023-2024 оны өвөл") broke into four stacked words on phones in Mongolian; it now stays on one line and the layer menu moves below it.
- "How a dzud builds" and the insurance steps were grids of identical outlined boxes; they are now outlined sketches with captions, and on phones a sketch beside its caption (a much shorter page).
- Section spacing is uneven on purpose: sections that continue the previous one ("In short", the two dzuds, the insurance record, early warning) sit closer.
- The map hint told phone users to hover a mouse; phones now read "Tap a soum for its numbers" / "Сум дээр дарж тоог нь харна уу" ("Сумын дээр" corrected to "Сум дээр").
- Touch targets on phones reach 44 px (language, theme, Play, chart switch, threshold buttons, sliders, disclosure rows, catalogue links) without changing how they look.
- The phone tab bar wrapped its Mongolian labels; it now has four one-line labels (Map/Сумд, Dzud, Insurance, Data). Early warning stays in the top menu.
Kept on purpose: the four "In short" tiles (requested), the "(show)" hint on expandable rows, the rust colour for loss numbers (it is the dark end of the loss map's scale). No number or finding changed; audit 34 pass, 7 warn, 0 fail.

## D87 (2026-12-26): full content audit, MLA 9 works cited, history note, byline
Every sentence of the page was read against its data or source. Fixed:
- The December 2025 amendment (article 12.4) allows one advance payment per contract; the insurance headline and the "In short" tile now say payouts have come in September or October "so far", and the amendment is described.
- Thresholds: "every three years" is now tied to law article 7.3, and the early 2026 reset is noted. "State-owned" / "state reinsurer" removed: no reachable source confirmed the ownership of National Reinsurance.
- Glossary: the statistics office also publishes livestock counts for bags; the old line said soums were the smallest unit with official counts.
- Rain cross-check: "in every other summer ERA5-Land agrees with the stations" overstated it (2013 also had a large gap); reworded without new numbers.
- Greenness example: 2017/18 was called "a dzud", but national losses that winter were 4.0%, near the 1971-2025 median (3.6%). Replaced with summer 2009 before the 2009/10 dzud (median soum greenness 92% of normal, added to scripts/24 output).
- Catalogue button said "Show all 30 tables" but lists 31 (30 statistics-office tables plus the thresholds table); now "Show the full list of tables".
- Added: author byline (Delgerbat Gantulga, independent researcher; no college named), an MLA 9 "How to cite" line, a "Works cited (MLA 9)" list of 20 sources with DOIs checked through Crossref or DataCite, and a short expandable history note ("Before index insurance: who carried the risk?") built only from sources that were checked, reusing the site's own 74% and -40% figures through the same placeholders.
- Checked and unchanged: Galshar 89% (346,320 head at the start, 308,457 adult losses), the cold spring of 2023 (herd-weighted spring temperature anomaly -2.1 C, the coldest in 2012-2025), "most deaths in winter and spring" (January-June held 79-86% of the year's adult losses in 2018, 2021, 2023 and 2024, the years since 2011 with national losses above 3.9%; quarterly table adult_losses_by_quarter_aimag), the payout arithmetic, all download links and row counts, and codebook coverage of every column in the three main tables.
- Later the same night: removed the version number and every pointer to GitHub/CITATION.cff/DOI from the website (the repository stays private; no Zenodo record for now). Removed "North Seattle College" from .zenodo.json so no future archive would carry it; it remains only in two old commits of a private repository.
