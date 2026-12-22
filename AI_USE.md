# Use of AI in this project

I am not a programmer. I used Claude, an AI assistant made by Anthropic, throughout this
project. This note says what the AI did and what I did, so readers can judge the work.

## What the AI did
- Wrote the Python scripts in `scripts/`, explained each one before I ran it, and fixed errors.
- Searched for and summarised sources (data portals, documentation, reports), with links.
- Drafted documentation (README, DECISIONS, LIMITATIONS, codebook) from our decisions.
- Ran checks and produced first-look statistics and draft maps.
- Designed and built the website (code, charts, map, layout and both language versions) from my feedback.

## What I did
- Chose the research question and the project's direction.
- Ran the downloads and scripts on my own computer and checked their output.
- Read the Mongolian sources: exported NSO tables in Mongolian, checked official
  Mongolian terms, checked news and insurer sources, and judged which sources are neutral.
- Raised and resolved data questions (for example, whether Khatgal village has livestock),
  and made the decisions recorded in DECISIONS.md, such as switching to monthly weather.
- Decided in December 2026 to publish the work as an open database and website instead of
  a research paper, and directed the website's design and wording.

## How the work was checked
Every number in `data/processed/` is rebuilt from raw files by a saved script. The
livestock data was verified against NSO's published totals and against 218,124 values in
NSO's own Mongolian exports (DECISIONS.md D5, D13). Weather data was cross-checked between
two sources (D12). Limitations are listed in LIMITATIONS.md.

Delgerbat Gantulga, November 2026
