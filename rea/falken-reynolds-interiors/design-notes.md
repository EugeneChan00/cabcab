# Falken Reynolds Interiors: design system and mock-up notes

## How it was extracted

| Step | Tool | Result |
|---|---|---|
| Home page capture | REA `capture_browser_scenario` (launch Chrome, 1440×900, 3 s settle, capture screenshot + DOM + URL at end) | Worked on the second try. The first call was rejected because `timeout_ms` is not a top-level key. Evidence `ev_557affcc4ccaff9fd34da41e759e5dfccc4fe4281538ef357bd3317327ed4463`, confidence `observed`, completeness `complete`. Final URL https://falkenreynolds.com/ (www redirects). The 2.2 MB result was too large for the client, so it was saved to a file and parsed with `jq`. The PNG was decoded to `screenshots/home-rea-1440x900.png`. The DOM (75 KB) gave the stylesheet links: theme `main.css` and Google Fonts Volkhov. |
| Theme CSS | `curl` of `/app/themes/falkenreynolds/dist/styles/main.css` (29 KB), grepped | Fonts, colours, type scale and container margins (below). |
| Other pages | headless Chrome `--screenshot` at 1440 wide | `screenshots/project-seawall-house-1440.png`, `contact-1440.png`, `profile-1440.png`, `projects-private-homes-1440.png` |
| Not used | REA `inspect_web_page`, `capture_web_screenshot` | Both need a running browser with a loopback CDP endpoint. The scenario tool covered the need. |

## Design system (observed)

**Fonts**
- `Flama-Book` is the body and everything else (self-hosted woff2). `Flama-Medium` is used for labels and h4/h5. `Flama-BookItalic` and `Flama-MediumItalic` also exist. Flama is a commercial DIN-like grotesque with soft, slightly rounded forms.
- `Volkhov` (Google Fonts, serif) is used only for h3 and centred blockquotes.
- Wordmark: lowercase, two stacked lines, light weight.

**Colours (hex from CSS)**
| Role | Hex |
|---|---|
| Text, link underline | `#000000` |
| Background | `#ffffff` |
| Secondary text (captions, meta) | `#515254` |
| Hover, muted labels | `#9b9b9b` |
| Page wash: vertical gradient fading to pale blue-grey | `#dce2e6` (also used at alpha 0.2 and 0.5) |
| Hairline | `#e4e4e4` |
| Form success accents (rare) | `#84bd68` |

**Type scale (desktop)**
| Element | Size / line height |
|---|---|
| Body | 17px / 27px, Flama Book |
| h2 / page titles / home category links | 48px / 52px (light, centred) |
| Feature h2 | 38px / 42px |
| h3 (serif) | 28px / 34px Volkhov, letter-spacing −0.23px |
| Blockquote | 30px, centred, max-width 700px |
| h4 | 21px / 30px; project-detail h4 is 16px Flama Medium |
| Nav | 19px, letter-spacing 0.25px, 70px gap |
| Detail values | 15px / 24px |
| Captions, footer | 14px / 20px; caption colour `#515254`, right-aligned |

**Layout**
- `.container` has 80px side margins (40px under 1024px). Breakpoints are at 767, 1023 and 1024px. Text measures are 560, 700 and 860px.
- Home page: a full-bleed photo with the wordmark top-left and four nav items top-right, in white over the image.
- Project page: centred title, full-bleed hero, then a 50/50 split of image and "Overview" text, then a **credits grid** of two narrow columns with a Medium label over a Book value (Location, Project, Interior Design, Architect, Client, Contractor, **Millwork**, Photographer).
- Links are plain text with `border-bottom:1px solid #000` and `padding-bottom:4px`, never coloured.
- Contact page: label/value stack with no form, beside a greyscale map, on the blue-grey wash.
- Tone: quiet, understated, generous whitespace, no colour accents, no icons.

## What the mock-up borrows (and what it does not)

Borrowed (design language only):
- Pairing of a light DIN-like sans and a serif accent. I used **Barlow** (free, OFL) in place of the commercial Flama and **Volkhov** (OFL, Google Fonts) for the single centred serif line. Fallbacks are DIN Alternate, Avenir Next and Georgia, used when the fonts cannot load offline.
- Lowercase stacked two-line wordmark with sparse, widely spaced contact "nav" on the right. The Larchline wordmark is our own text with no logo.
- Large light centred page title ("Quote").
- "Overview" label-left / paragraph-right block.
- Credits grid for quote metadata: Prepared for, Contact, Project, Received via, Quote no., Date, Valid until, Measurements.
- Palette: black, `#515254`, `#9b9b9b`, `#e4e4e4` hairlines and the `#dce2e6` wash. The wash appears only on screen; print stays white.
- Underlined plain-text link style for the email.
- Centred serif pull line between totals and terms, echoing their blockquotes.
- No boxes, badges or coloured pills. The PST badges and the green accent from our current template were removed.

Not used: their name, logo, photos, copy, address or project names. The copy in the mock-up is Larchline's own quote content.

## Quote content changes vs current template

- Both taxes are computed on the full subtotal as instructed. GST 5% is $267.63 and PST 7% is $374.68 (the current template uses $144.20 on a $2,060 base). Total: $5,994.95 CAD.
- The 50/40/10 schedule was recomputed to $2,997.48 / $2,397.98 / $599.49. The holdback absorbs the 1¢ rounding.
- A note was added: "tax treatment to be confirmed". Term 8 was reworded to match.
- Address: "000 Sample Street, Vancouver, BC (fictional)". Phone and email are unchanged.
- The stamp "SAMPLE QUOTE · FICTIONAL COMPANY" is at the top.

## Render

- `mockup.pdf` is 2 Letter pages. Page 1 holds the header, overview, credits and lines 01–05. Page 2 repeats the table header and holds lines 06–09, totals, the pull line, terms, signatures and the footer.
- `mockup.png` was taken at 1100×1500.
- Rendering needs network access for the Google Fonts link. Offline it falls back to DIN Alternate, Avenir Next and Georgia, which may change pagination slightly.
