# Pricing Dzud Risk

An open, reproducible dataset of Mongolian livestock, livestock losses and winter climate by soum and year, plus an audit of insurance basis risk.

**Status:** Phase 0 (setup). Nothing here is final yet.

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

## Data sources (details in SOURCES.md)
- Livestock: National Statistics Office of Mongolia (Source: National Statistics Office of Mongolia), CC BY 4.0
- Climate: Open-Meteo Historical Weather API (ERA5 / ERA5-Land), CC BY 4.0

## Place notes
- **Khatgal** (Khuvsgul) is a village inside **Alag-Erdene** soum. Its livestock is counted in Alag-Erdene's numbers. NSO's separate Khatgal entry is always zero and is not mapped.
- **Tsagaannuur** (Bayan-Ulgii) is a village inside **Nogoonnuur** soum. Its livestock is counted in Nogoonnuur's numbers. NSO's separate Tsagaannuur entry is always zero and is not mapped.
- Full notes for every place are in the `note` column of `data/processed/places.csv`; reasons are in DECISIONS.md (D8).
