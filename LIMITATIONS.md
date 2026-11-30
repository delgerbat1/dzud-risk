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
