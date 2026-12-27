# DESIGN.md: the notebook look of zud.pages.dev

Rules for anyone (person or AI) changing the website. The goal is a careful field notebook kept by someone who knows this subject. It should feel closer to a statistics office bulletin than to a startup page. Decisions D80, D85 and D86 explain where these rules came from.

## Who the page is for
1. Herders and soum officials, mostly on cheap Android phones inside the Facebook app, often on slow data, reading in Mongolian.
2. Students and researchers who want the CSV files.
3. Admissions readers who open it once on a laptop.

The one job: type your soum's name, in Mongolian or Latin letters, and see its losses each winter and whether index insurance would pay.

## Tokens (light theme)
| Name | Value | Use |
|---|---|---|
| page | #f3f6f8 | background, with squared paper on the map |
| paper | #fbfcfd | cards and panels |
| ink | #14213a | text |
| slate / mute | #55647a / #69788a | secondary text |
| blue | #1f4e8c | links, insurance, focus rings |
| pen | #1f58a3 | handwritten notes (same hue as blue) |
| rust | #a8461a | loss numbers (dark end of the loss scale) |
| outline | #17202b | 1.5 px drawn outlines |
| highlight | rgba(240,190,80,.55) | marker behind "In short" numbers, extends past the text |
| loss scale | cream to dark brown, 5 steps | maps only; the slight hue shift is deliberate |

## Type
- Commissioner for everything, self-hosted, Latin and Cyrillic. Body 16-18 px, line length under about 75 characters, weight 400 or more on small text.
- Caveat, handwriting, only for the 3-4 blue-pen notes that are tied to the data (for example the hardest-hit soum).

## Layout
- The map comes first. Boldness is spent on the map; everything else stays quiet.
- Squared paper on the map, 1.5 px outlines, 3 px radius. Avoid grids of identical boxes: sequences are sketches with captions.
- Spacing is uneven on purpose: a section that continues the previous one sits closer to it.
- Long or technical material goes into an expandable "(show)" row, so first-time readers are not buried.

## Never
- Tracked-out ALL-CAPS labels, eyebrow labels above headings, status pills, glows, purple gradients, stock photos, emoji, illustrations of people.
- One word in a headline in a different colour. Arrows on every link. Middle-dot strings. 01/02/03 numbering on things that are not a sequence.
- Fade-and-slide animations on every section. Motion only when the reader does something; respect reduced motion.
- Red as the only signal: urgency is always said in words.
- Any number typed by hand. Every number comes from a saved script, through a build placeholder.

## Always check before publishing
- 320, 375, 768 and 1280 px wide, in English and in Mongolian (Mongolian words are longer).
- Nothing scrolls sideways; no button text wraps; tap targets 44 px on phones; a visible focus ring on every control.
- Soum search in Cyrillic and in Latin letters.
- `python3 scripts/18_audit.py` shows 0 fail.
