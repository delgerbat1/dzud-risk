# Sources

| Source | URL | Accessed | Licence | Used for |
|---|---|---|---|---|
| NSO: Number of livestock, by bag/soum/aimag, 1970–2025 (DT_NSO_1001_021V1) | https://data.1212.mn/pxweb/en/NSO/NSO__Industry,%20service__Livestock/DT_NSO_1001_021V1.px/ | 2026-11-20 (page checked; not downloaded) | CC BY 4.0 | Head counts |
| NSO: Losses of adult animals, 1971–2025 (DT_NSO_1001_029V1) | https://data.1212.mn/pxweb/en/NSO/NSO__Industry,%20service__Livestock/DT_NSO_1001_029V1.px/ | 2026-11-20 (page checked; not downloaded) | CC BY 4.0 | Losses |
| NSO terms of use | https://www.nso.mn/en/terms_of_use | 2026-11-20 | — | Licence |
| NSO year-end 2024 livestock bulletin | https://downloads.1212.mn/LIw4s_EFj0rbSK-PjdqG-Ml32-0z_2eJB-caGto_.pdf | 2026-11-20 | — | Verification target (57,647.9 thousand head, 2024) |
| Open-Meteo Historical Weather API | https://open-meteo.com/en/docs/historical-weather-api | 2026-11-20 | CC BY 4.0 | Climate |
| OCHA COD-AB Mongolia v01, admin boundaries (source: National Statistical Office of Mongolia) | https://data.humdata.org/dataset/cod-ab-mng | 2026-11-22 | CC BY-IGO (confirmed on HDX Metadata page 2026-11-23; dataset modified 2026-01-26) | Soum and aimag map shapes |
| NSO DT_NSO_1001_021V1, manual Excel export in Mongolian (cross-check) | https://data.1212.mn/pxweb/en/NSO/NSO__Industry,%20service__Livestock/DT_NSO_1001_021V1.px/ | 2026-11-22 | CC BY 4.0 | Verification (D13) and official Mongolian terms |
| Copernicus ERA5-Land daily statistics and monthly means | https://cds.climate.copernicus.eu/datasets/derived-era5-land-daily-statistics ; https://cds.climate.copernicus.eu/datasets/reanalysis-era5-land-monthly-means | 2026-11-22 | CC BY 4.0 | Weather (D11) |

## MODIS NDVI (added 2026-12-12)
- ORNL DAAC. 2018. MODIS and VIIRS Land Product Subsets RESTful Web Service. ORNL DAAC, Oak Ridge, Tennessee, USA. https://doi.org/10.3334/ORNLDAAC/1600 . Product MOD13Q1 v061 (Didan, K., NASA EOSDIS LP DAAC), band 250m_16_days_NDVI. Accessed 2026-12-12 via scripts/23_download_ndvi.py. Free and open (NASA data policy), cite as above.

## NASA POWER rainfall (added 2026-12-12)
- NASA Langley Research Center (LaRC) POWER Project, funded through the NASA Earth Science Directorate Applied Science Program. Monthly point API, parameter PRECTOTCORR (MERRA-2 corrected with GPCP), community AG, 1991-2025. https://power.larc.nasa.gov . Accessed 2026-12-12 via scripts/25_rain_crosscheck_power.py (55 sample soums). Free, cite as above.
## Summer 2023 climate review (added 2026-12-12)
- Information and Research Institute of Meteorology, Hydrology and Environment (IRIMHE), "Review of Summer Climate over Mongolia, 2023", 11th East Asia Winter Climate Outlook Forum, 6-8 Nov 2023. https://ds.data.jma.go.jp/tcc/tcc/library/EASCOF/2023/2-4.pdf (accessed 2026-12-12).
- Ulaanbaatar July 2023 floods: Radio Free Asia, 7 Aug 2023, https://www.rfa.org/english/news/environment/climate-08072023121729.html ; IFRC 2023 annual report (ReliefWeb) (accessed 2026-12-12).

## 30 more NSO tables (added 2026-12-15)
- National Statistics Office of Mongolia, PxWeb tables listed in `outputs/nso_extra_summary.csv` (table code, title and rows) and on the website under "Everything else in the database", each with a link to its NSO page. Downloaded 2026-12-15 via scripts/28_download_nso_extra.py. CC BY 4.0.

## Index-based livestock insurance: law, thresholds and payouts (added 2026-12-15 to 2026-12-21)
Copies of every page and appendix are saved in `data/raw/legal/`. All accessed on legalinfo.mn (Legal Information System of Mongolia) between 2026-12-15 and 2026-12-21.
- Law on Index-Based Livestock Insurance (Малын индексжүүлсэн даатгалын тухай хууль), 13 June 2014, as amended: https://legalinfo.mn/mn/detail/10485
- Government Resolution No. 123 of 2015 (thresholds 2015-2017), appendix: https://legalinfo.mn/mn/detail?lawId=206693&showType=1
- Government Resolution No. 33 of 31 January 2018 (thresholds 2018-2020), appendix: https://legalinfo.mn/mn/detail?lawId=208238&showType=1
- Government Resolution No. 219 of 16 December 2020 (thresholds 2021-2023): https://legalinfo.mn/mn/detail?lawId=16123495517411
- Government Resolution No. 473 of 27 December 2023 (thresholds 2024-2026, used for 2024-2025): https://legalinfo.mn/mn/detail?lawId=17047839492511
- Government Resolution No. 39 of 4 February 2026 (thresholds 2026-2028, by soum): https://legalinfo.mn/mn/detail?lawId=17435366495272
- Government Resolution No. 286 of 2015, Procedure for assessing drought and dzud conditions (definitions of dzud types), accessed 2026-12-21: https://legalinfo.mn/mn/detail?lawId=206861
- Payouts for the 2023/24 dzud (₮16.8 billion; payouts by size), announced by National Reinsurance: mass.mn https://mass.mn/n/96793 and itoim.mn https://itoim.mn/a/2024/10/10/economy/rot (October 2024). Total paid since the 2014 law (₮26.1 billion, as of January 2025): ikon.mn https://ikon.mn/n/3bsi.
- Herders' saying "зуд зунаас": gogo.mn https://gogo.mn/r/wox3j1 (accessed 2026-11-28).

## Website fonts and libraries
- Commissioner (Kostas Bartsokas) and Caveat (Impallari Type), SIL Open Font License 1.1, via Fontsource; licence files in scripts/vendor/fonts/.
- Lenis (darkroom.engineering), MIT licence, in site/vendor/lenis/.

## December 2025 amendment, history note and works cited (added 2026-12-26, D87)
- Law on Index-Based Livestock Insurance, article 12.4 (added by the law of 12 December 2025): insurers may pay compensation in advance once during the contract period, based on preliminary weather information and statistics released before the article 6.1 deadline. Text in the saved copy `data/raw/legal/law_10485_index_insurance.html`. News: Zindaa, "Зудын нөхөн төлбөрийг нэг удаа урьдчилан олгож болно", 21 Jan 2026, https://news.zindaa.mn/57y9 (accessed 2026-12-26).
- Mahul, O. and J. R. Skees (2007). Managing Agricultural Risk at the Country Level: The Case of Index-Based Livestock Insurance in Mongolia. World Bank Policy Research Working Paper 4325. https://doi.org/10.1596/1813-9450-4325 (DOI checked via Crossref 2026-12-26; text read from a draft copy at https://ipcc.ch/apps/njlite/srex/njlite_download.php?id=6769). Used for: communist-era social livestock insurance; three pilot aimags from 2006; herding families doubled 1990-1997; risk layers.
- PALD (1991). Liberalisation of the Mongolian Pastoral Livestock Economy: Policy Issues and Options. Working Paper No. 3. https://core.ac.uk/download/286039049.pdf (accessed 2026-12-26). Used for: "negdels and the state carry most of the risk, but with privatisation this risk will be transferred to herders".
- World Bank (2009). Index-Based Livestock Insurance Project. https://www.worldbank.org/en/news/feature/2009/09/23/index-based-livestock-insurance-project (accessed 2026-12-26). Used for: layers (herders, private insurers, government catastrophic layer); three pilot aimags, a fourth added in 2009.
- World Bank (2015). New Insurance Model Protects Mongolian Herders from Losses. https://www.worldbank.org/en/news/feature/2015/03/04/new-insurance-model-protects-mongolian-herders-from-losses (accessed 2026-12-26). Used for: all 21 aimags from 2010. NOTE: this page says "initially in four aimags", which conflicts with Mahul and Skees (2007) and World Bank (2009); the site follows the two earlier sources (three pilot aimags).
- Murphy, D. J. and B. Ichinkhorloo (2023). Index insurance and the moral economy of pastoral risk management in Mongolia. The Journal of Peasant Studies 51(5): 1185-1207. https://doi.org/10.1080/03066150.2023.2284972 (metadata checked via Crossref 2026-12-26; text read from https://par.nsf.gov/servlets/purl/10554268).
- Muñoz-Sabater, J. et al. (2021). ERA5-Land: a state-of-the-art global reanalysis dataset for land applications. Earth System Science Data 13(9): 4349-4383. https://doi.org/10.5194/essd-13-4349-2021 (Crossref, 2026-12-26).
- Didan, K. (2021). MODIS/Terra Vegetation Indices 16-Day L3 Global 250m SIN Grid V061. NASA LP DAAC. https://doi.org/10.5067/MODIS/MOD13Q1.061 (DataCite, 2026-12-26).
- The website's "Works cited (MLA 9)" list is the reader-facing version of this file.
