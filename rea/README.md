# Vancouver firm research and quote-template mock-ups

Three Vancouver firms, one per kind, each reverse engineered from its public website
(reverse-engineer-anything / REA tools plus web fetches). Each folder has `research.md`
(facts with URLs), `design-notes.md` (fonts, hex colours, layout, REA tools used),
`mockup.html/.pdf/.png` (a Larchline quote in that design language) and `screenshots/`.
The mock-ups borrow only the design language: none uses a firm's name, logo, photos,
copy or address, and each is marked "SAMPLE QUOTE · FICTIONAL COMPANY". Local files
only; nothing was published.

| Option | Folder | Firm kind | Design language | How they quote |
| --- | --- | --- | --- | --- |
| A | `infinity-millwork-and-cabinetry/` | Custom cabinetry maker, North Vancouver | Navy #10151C masthead, gold hairlines, Playfair Display + Manrope, stats strip, numbered steps | Free consult, measure and 3D design; no prices; quotes by call, WhatsApp photos, email |
| B | `falken-reynolds-interiors/` | Interior design studio, Vancouver | Black on white, pale blue-grey wash, light sans, label-over-value grid | No form, no fees published; conversation first; millwork built by outside shops |
| C | `my-house-design-build-team/` | Kitchen + bath design-build, Langley / Vancouver | Near-black band, champagne gold #CBB680, serif display + Open Sans, staged payment cards | Investment ranges at feasibility, then itemised budget; light web form; 2/5/10 warranty |
| D | design canvas: https://claude.ai/artifact/QUqSVt92Wfg2fGuwETyFSB | Larchline's own (lane 3) | Forest green #24463d, Fraunces + Inter, PST badges per line | n/a |

## Before any option ships

- **Tax figures in A, B and C are out of date.** They show PST 7% on the whole subtotal
  (total $5,994.95). The BC rule now in `lanes/3-company-quote/skill/cabinet-quote/` charges
  PST only on goods that are not supplied-and-installed into the building: total $5,764.47
  (GST $267.63, PST $144.20 on $2,060.00). Option D and `quote.py` already use it.
- The picked design gets ported into `quote.py`'s renderer so every quote the agent makes uses it.
- B loads Google Fonts; offline it falls back to system fonts.
