# Limitations

- **L1:** NSO adult losses are all causes (dzud, disease, accidents, predators), not dzud only. Disease deaths (table DT_NSO_1001_013V3) can be subtracted as a check.
- **L2:** No household-level loss data. Basis risk is measured between soum averages and triggers only, not for individual herders.
- **L3:** Climate is reanalysis (model output), not weather-station measurement. Snow depth over Mongolia is uncertain.
- **L4:** Association, not causation. Confounders: herd size, pasture condition, prices, policy changes, aid.
- **L5:** Timing: livestock census is year-end; a winter spans two calendar years. Alignment rule to be decided in Phase 1.
- **L6:** Soum names and borders change over time; some soum-years may be merged or dropped.
- **L7:** NSO units are thousand heads, but published with 3 decimals, so counts are exact to the head (checked 2026-11-20).
- **L8:** NSO revises recent years after first release. Figures for the latest year may change; every file records its download date.
- **L9:** Soum-level losses on the NSO portal start in 2012. Earlier dzuds (1999-2002, 2009/10) can be analysed at aimag level only, unless older soum data is found.
- **L10:** Before 2014 the portal's soum list is today's 341 soums; soums that were merged, split or renamed are missing, so soum totals fall 1-4% short of aimag totals. The 2009 national total (44,023.9 thousand) is 42.7 thousand above the sum of aimags; reason unknown.
- **L11:** For 2011-2013, NSO soum values are rounded to the nearest 100 head (0.1 thousand). Species may not add to the total by up to 200 head, and death rates for small losses in 2012-2013 are imprecise. From 2014, values are exact to the head.
- **L12:** (Mostly resolved by D11/D12.) Weather is now averaged over each soum's area. Averages hide differences inside large soums, and six small aimag-centre soums use a single grid cell.
- **L13:** Open-Meteo states that snow depth in ERA5-Land tends to be overestimated. Snow depth is only available hourly; we use each day's maximum. Triggers should not depend on exact snow depths.
- **L14:** Weather is monthly (D14). Short extreme events (a week of -40 C, a single heavy snowstorm, ice crust after a thaw) can be hidden inside monthly averages. Triggers built on monthly data may miss dzuds driven by short events.
- **L15:** The winter window is Nov-Mar, but NSO losses cover the whole calendar year and dzud deaths often peak in April-May (late snowstorms, weak animals before new grass). Several high-loss winters (2017/18, 2020/21, 2022/23) had below-normal Nov-Mar snow nationally. A first test (D16) found spring snow does not explain 2022/23; a cold spring and non-weather factors (record herd size, pasture) remain candidates.

## L16: Trigger results depend heavily on one winter (2023/24)
Headline catch rates fall from 67% to 46% on test years when 2023/24 is removed. Report results with and without it.

## L17: The rule fails on the earlier era and the 1999/2000 dzud (partly explained in D28)
At aimag level 1970/71-2010/11 the rule caught 40% of disasters and none in 1999/2000. Possible reasons, not yet separated: weather data less reliable in early decades (fewer stations feeding ERA5-Land; UNVERIFIED), different causes of that dzud (cold, storms, timing within the month), and changes in how deaths were recorded (collective era, transition years).

## L18: Reported deaths may respond to insurance and aid
Since insurance (from 2012) and dzud aid depend on official mortality, reporting incentives could change recorded deaths. A hypothesis only; not tested.

## L19: Anomalies use one fixed normal (1991-2020) in a warming climate
Older winters look "colder than normal" partly because the climate has warmed. Era comparisons of temperature-based rules must be read with this in mind (D28).

## L20: Inconsistencies inside NSO's own tables (found by 18_audit.py)
- Herd counts at the end of 2011-2013 (starting herds for 2011/12-2013/14): soum figures are rounded, and in a few aimags the soums do not add up to the aimag total (Khovd 7.6% and 6.7%, Tuv 3.6%, Khuvsgul 0.9-1.5%, Bayan-Ulgii 0.9%). From the end-2014 count on, soums and aimags match exactly. Death rates in those years use slightly uncertain herd sizes; dropping them changes the trigger result by about 1 point (D29).
- 1993: NSO's 22 aimag totals add up to 1.9% less than NSO's national total. Our panel follows the aimag figures.
- Species do not add up to the total beyond rounding in 8 aimag-years, notably Khuvsgul 1981 (6.4%) and code 343 in 2010 (2.8%). Left as published; flagged here.
We report these rather than "fixing" NSO's numbers, because we cannot know which figure is correct.

## L21: Insurance reality check is an approximation
- Insured value per soum is estimated from premiums using one national premium rate (3.33%, 2023). Real rates differ by soum and species (about 0.75%-8.6%, parliament study lawforum 5487, Table 1.2).
- Uses a 6% threshold everywhere; the government sets thresholds per soum and species.
- The insured species mix per soum is not public; we split by herd mix in sheep units (UNVERIFIED factors).
- The law pays on the June half-year census death rate per species; our panel uses the official year-end adult losses. These are close but not identical.
- Actual payouts are public only as national totals (2024: ₮16.8bn; cumulative ₮26.1bn), not by soum or year, so the check is national, not soum by soum.
- Insured households counts a household once per year; one household can insure several species.
- The NSO "insured households" count can include livestock-owning households that are not herder households, so in 14 of 5,424 soum-years (mostly aimag-centre soums such as Ölgii) more households are insured than there are herder households. Shown as is; the map puts them in the top colour band.
- Inside the NSO insurance table, aimag totals differ from the national total by up to 62 households in 2016-2019 and the Ulaanbaatar districts by up to 33. Too small to matter; flagged by 18_audit.py.
- The 2024 payout-size groups (13,017 / 3,983 / 4,805 / 228 households) come from National Reinsurance as reported in the news, not from a data table; the households not paid are worked out as NSO insured households (policy year 2023) minus those paid. The result, 62% paid, matches the share reported.

## L22: The 5% threshold test holds premiums and uptake fixed
- It answers "what would the same policies have paid", not a forecast. With a lower threshold the premium rate may rise (not public) and more or fewer herders may buy insurance.
- It inherits every simplification in L21 (one national premium rate, 6% -> 5% applied everywhere, herd mix as a stand-in for insured species mix).

## L23: Uptake patterns are associations across soums
- Herd size, goat share and usual death rate overlap; we do not separate them.
- Distance to the aimag centre, income, roads and phone coverage are not in our data.
- After-winter changes compare policy years; we do not know the month a policy was bought, so "after the payout" vs "after the losses" cannot be told apart.
- The 30%+ group outside 2023/24 is 8 soum-winters.

## L24: NDVI is one 10 x 10 km box per soum, summer only, from 2000
- Many soums are over 10,000 km2; one box can miss the pastures used in winter.
- MODIS starts in 2000: fine for the soum panel (summers 2011-2024), but the aimag history before 2000 has no NDVI.
- No pixel-reliability screening (D45); summer cloud and snow are rare, but not zero.
- NDVI measures greenness, not how much grass is left in autumn (grazing after August is not seen) or hay stocks.
- Two soums (Davst-Uvs, Khankh-Khuvsgul) have no NDVI: their box sits on a lake (D48).
- The NDVI normal is 2000-2024, not 1991-2020 like the weather columns.

## L25: ERA5-Land summer 2023 rain conflicts with other sources (D49)
- ERA5-Land: driest summer on record almost everywhere (median soum 50% of normal). NASA POWER (108%), MODIS NDVI (107%) and IRIMHE's summer review say dry only in the west and south.
- The 2023/24 weather-rule result leans on the rain part: without it the rule catches 58% of disasters over all winters, not 66%.
- Settled by 29 weather stations (D56): summer 2023 was dry only in the west, the Gobi and parts of the east; ERA5-Land put the whole country about 40 points too dry that summer. Other summers 2005-2025 agree with the stations.
- Stations are points (mostly aimag centres); soum-level rain still comes from ERA5-Land, so summer 2023 soum rain should not be used without the flag.

## L26: Rain sources disagree on long-term trends (D51)
- NASA POWER and ERA5-Land drift apart by about 45 points between the 1990s and the 2020s (median soum summer rain, % of normal). Any "trend in summer drought" claim from either source alone is unsafe.
- POWER is one ~50 km grid point per soum; ERA5-Land is ~9 km averaged over the soum.
- Weather-rule results should be quoted as a range (about 50-66% of disasters caught), not one number.

## L27: The new NSO tables (D57) carry NSO's own inconsistencies
- Before about 2014, soum figures often do not add up to their aimag; use aimag values for those years where the difference matters.
- Quarterly figures are running totals and the latest year is provisional; per-quarter deaths must be computed as differences.
- Young survival by soum starts in 1991; breeding stock has odd years (1995, 2000, 2005, 2010; no 1998 national total).
- Households with livestock (022V4) are not herder households, whatever the NSO title says.
- Monthly prices (67%) and snowstorm days (66%) are mostly blank as published.
- No official published figure was reproduced for most new tables yet; "consistent" means internally consistent, not externally verified.
- Agricultural land (2400_029V2) gives 134 million ha of agricultural land and 129 million ha of pasture for 2025, out of about 156 million ha for the whole country. We publish NSO's figures as they are, but we have not compared them with another source: UNVERIFIED.

## L28: Official insurance thresholds (D61)
- No official threshold table before the 2015 resolution; payout replays start with winter 2014/15.
- The 2015 and 2018 tables were read from legalinfo.mn web pages, not from a signed original; the 2020-2026 tables come from the Word files the site offers. None was compared with the printed government gazette: UNVERIFIED against the gazette.
- Aimag-wide rows were applied to every NSO soum, including Ulaanbaatar districts without herders (2023 says "districts with livestock" only); Ulaanbaatar is left out of the analysis anyway.
- Which year a resolution first applies to is our reading of the law's coverage period (art. 4.1.6); a resolution dated 30 March 2015 is assumed to apply to the June 2015 count.
- Payout replays still use one national premium rate and an UNVERIFIED species split of insured value (L-entries for scripts 20/21); only the threshold is now official.

## L29 (2026-12-21): Threshold map and replay
- Figure 7 shows only the first threshold. Second thresholds (25-30%) are in the CSV but not mapped.
- Soums not listed in Resolution No. 39 (e.g. the villages Tsagaannuur 18340 and Khatgal 26770, and boundary shapes without a statistics-office match) are grey.
- The replay keeps the policies and premiums of each past year. If premiums are raised for the lower thresholds, the gain to herders is smaller; we have no public 2026 premium rates per soum.
- The glossary definition of "том малын зүй бус хорогдол" (losses other than slaughter or sale) is our plain-language reading of how the statistics office uses the term, not a quoted official definition. UNVERIFIED against an NSO methodology document.

## L30 (2026-12-26): advance payouts and the history note
- Since the December 2025 amendment (law article 12.4) insurers may pay part of the compensation in advance once per contract. No advance payment has been reported in public data yet, so the site's payout timing ("September or October") describes the record up to 2025, not a rule for the future.
- The history note ("Before index insurance") summarises published studies; it is background, not an analysis of our data. The count of herding families in 1990-1997 is quoted from Mahul and Skees (2007), not computed from NSO data, because our NSO download of herder households starts in 2010.
- Sources disagree on the first IBLI year (World Bank 2015 says four aimags at launch; Mahul and Skees 2007 and World Bank 2009 say three). We use three.
- A January 2026 news report gave 4% in 120 soums and 5% in 155 soums under the new thresholds; our parse of the appendix to Resolution No. 39 gives 140, 165 and 25 (330 soums). We use the resolution appendix, the primary source.
