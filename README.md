# Pricing Dzud Risk

An open, reproducible dataset of Mongolian livestock, livestock losses and winter climate by soum and year, plus an audit of insurance basis risk.

**Status:** Phase 2 (dataset nearly complete; not yet published). Numbers may still change.

## Folders
- `data/raw/`: original downloads, never edited by hand
- `data/interim/`: partly cleaned files
- `data/processed/`: final tidy CSVs
- `scripts/`: Python scripts that rebuild everything from `data/raw/`
- `docs/`: codebook and notes
- `outputs/`: charts and tables

## Key files
- `DECISIONS.md`: what we chose and why
- `LIMITATIONS.md`: what the data can and cannot show
- `SOURCES.md`: every source, with access date and licence
- `TODO.md`: progress checklist
- `LICENSE.md`: data CC BY 4.0, code MIT, and the credit each source requires
- `AI_USE.md`: what the AI did and what I did
- `CITATION.cff`: how to cite this dataset

## Main files (data/processed/)
- `soum_panel_with_weather_2012_2025.csv` - one row per soum per winter (341 soums x 14 winters): livestock by species, adult losses, disease deaths, death rates, winter weather, analysis flags
- `aimag_panel_with_weather_1971_2025.csv` - one row per aimag per year (22 x 55), same columns
- `places.csv` - every place with NSO code, English and Mongolian names, notes
- `crosswalk_nso_to_map.csv` - NSO soum codes linked to the OCHA/NSO map shapes
- `grid_cells_to_soum.csv` - which weather grid cells were averaged for each soum
- `docs/codebook.csv` - every column explained, with units, sources and NSO's Mongolian terms

## Rebuilding everything
Scripts run in number order: 02 (NSO download) -> 03 (panels) -> 04 (crosswalk) -> 06b (weather download; needs a free Copernicus account) -> 07 (weather summary; needs xarray, netCDF4) -> 08 (codebook) -> 09 (audit and first look). 02b and 06c are verification checks; 05 draws the draft map; 10 runs the basis-risk analysis.
One command does it all: `pip install -r requirements.txt`, then `python scripts/run_all.py` (add `--download` to re-download the raw data).

## Verification so far
- National livestock totals reproduce NSO's published figures for 2021-2023 exactly (D5).
- All 218,124 values of the three NSO tables match NSO's own Mongolian Excel exports (D13).
- Copernicus and Open-Meteo give the same ERA5-Land temperatures (average difference -0.02 C; D12).

## Data sources (details in SOURCES.md)
- Livestock: National Statistics Office of Mongolia (Source: National Statistics Office of Mongolia), CC BY 4.0
- Weather: ERA5-Land monthly means, Copernicus Climate Data Store, CC BY 4.0
- Boundaries: OCHA COD-AB Mongolia v01 (source: NSO), CC BY-IGO

## Place notes
- **Khatgal** (Khuvsgul) is a village inside **Alag-Erdene** soum. Its livestock is counted in Alag-Erdene's numbers. NSO's separate Khatgal entry is always zero and is not mapped.
- **Tsagaannuur** (Bayan-Ulgii) is a village inside **Nogoonnuur** soum. Its livestock is counted in Nogoonnuur's numbers. NSO's separate Tsagaannuur entry is always zero and is not mapped.
- Full notes for every place are in the `note` column of `data/processed/places.csv`; reasons are in DECISIONS.md (D8).
