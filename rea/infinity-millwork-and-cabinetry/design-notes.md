# Design notes: infinitymillwork.ca design system and how the mock-up uses it

Source: https://infinitymillwork.ca/ (single static page, served by Netlify). Tokens come from the page's inline `<style>` `:root` block. Rendered values were checked against REA and Chrome screenshots in `screenshots/`.

## Fonts
- Headings: **Playfair Display** (Google Fonts; weights 500/600/700, italic 500/600). The hero puts a roman first line over an *italic* second line in cream-gold: "Custom cabinets, / *built for the way you live.*"
- Body and UI: **Manrope** 400–800.
- Eyebrow labels: Manrope 700, uppercase, letter-spacing .22–.24em, gold (e.g. "WHAT WE BUILD", "GOOD TO KNOW", "FREE QUOTE").

## Colour palette (from `:root`)
| Token | Hex | Use |
|---|---|---|
| --bg | #10151C | page background (dark navy-black) |
| --bg-2 / --bg-3 | #131A23 / #16202C | alternating sections |
| --bg-deep / --charcoal | #0C1015 | stat strip, footer |
| --surface / --surface-2 | #141B24 / #1A232F | cards |
| --ink / --ink-2 | #EDF1F5 / #C9D2DC | text on dark |
| --muted | #93A1B0 | secondary text |
| --gold | #C9A227 | primary accent, CTA fill, eyebrows |
| --gold-soft | #E9D9A6 | italic headline line, link text |
| --gold-bright | #DDB84A | hover |
| --gold-line | rgba(201,162,39,.32) | 1px card borders and dividers |
| --navy | #2E4766 | header bar |
| --green | #1FA855 | WhatsApp button only |
| hero h1 | #F5EFE0 | warm cream heading |
| also seen | #F0E7CB, #171106 (text on gold buttons) | |

## Type scale (CSS)
h1 clamp(2.6rem, 6vw, 4.6rem) · h2 clamp(2rem, 4vw, 3rem) · h3 1.55rem · project heads clamp(1.6rem, 3vw, 2.1rem) · body about 1rem–1.13rem · small .78–.95rem · eyebrow/micro .66–.75rem. Headings use letter-spacing -.01em.

## Layout and spacing
- Container `.wrap` max-width 1180px. Sections are full-bleed bands that alternate #10151C and #131A23.
- Grids: services `.grid-3` repeat(3,1fr); stats and process `.steps` repeat(4,1fr); split 1.05fr/.95fr; quote section 1fr/1.1fr. Breakpoints at 960, 860, 700 and 600px.
- Radius 6px (cards), 8px (images), 999px (pills, rating badge). Shadow 0 18px 40px rgba(0,0,0,.45).
- Borders: 1px gold-tint hairlines on cards, FAQ rows and stat-strip dividers.

## How they present things
- **Hero:** full-bleed kitchen photo with a dark overlay, rating pill, 3 CTAs (green WhatsApp, outline phone, outline "See Our Work"), and gold check bullets.
- **Stat strip:** 4 cells (5.0 ★ / 100% / 3D / 2) with Playfair numerals over small uppercase labels and gold vertical dividers.
- **Services:** 6–7 cards, each with an outlined icon box, Playfair title, short paragraph and gold-check feature list.
- **Projects:** grouped galleries with "Before / In Progress / After / 3D Design" stage legends and captions. They tell the story of each project from shop to install.
- **Process:** 4 numbered cards, 01–04.
- **Quote/contact:** two cards. One is contact details with emoji icons. The other has stacked full-width buttons: gold Call, green WhatsApp, outline Email, outline Directions. There is no form.

## What the mock-up borrows (design language only)
- Navy masthead band (#10151C) with a 1px gold rule. Playfair title with an italic cream-gold second line ("…, *built to fit.*").
- Uppercase, wide-tracked gold eyebrows paired with Playfair section titles.
- A 4-cell **stat strip** with gold hairline dividers, reused for Quote no., Issued, Valid until and Total.
- Cards with 6px radius and 1px gold-tint borders (Prepared for / The job; step cards).
- **Numbered 01–04 steps** ("From quote to installed, in 4 steps"). The content is Larchline's own terms: deposit, site measure, build, install.
- Totals in a dark navy card with a gold border and a large Playfair total.
- Gold leading-zero numbering on line items and terms.

### Changes for print
- The body is white, not dark, to save toner and keep it legible. Dark navy appears only in the masthead, stat strip and totals card. `print-color-adjust: exact` keeps the bands when printing.
- Gold text on white uses a darkened gold (#8A6D12) for contrast. The bright #C9A227 is kept for rules, numerals and the sample badge.
- The logo is a new, simple larch-tree mark in a gold ring. Nothing is taken from the firm's logo.

### Hard-rule check
`grep -iE 'infinity|gholami|15th|yahoo|719-8394|708-8153|netlify|whatsapp|north van' mockup.html` finds nothing. No real name, logo, photo, copy or address is used. The page is marked "SAMPLE QUOTE · FICTIONAL COMPANY" in the masthead and footer. Address: 000 Sample Street, Vancouver, BC (fictional); 604-555-0142; quotes@larchline.example.

### Numbers
Subtotal $5,352.64 · GST 5% $267.63 · PST 7% $374.68 · Total $5,994.95 · Deposit 50% $2,997.48 · Progress 40% $2,397.98 · Holdback 10% $599.49 (the remainder, so the three add up exactly). "Tax treatment to be confirmed" is shown under the tax lines.

Render: `mockup.pdf` is 2 Letter pages (line items on page 1; totals, steps, terms and signatures on page 2). `mockup.png` is 1100×1500. Fonts load from Google Fonts at render time (network needed); without it the page falls back to Georgia and Helvetica.

## REA tools used and what they returned
Headless Chrome was started with `--remote-debugging-port=9333` and loaded https://infinitymillwork.ca/.
| Tool | Result |
|---|---|
| `list_browser_targets` | ev_d94fb463…: 1 page target (E74B2B29…), Chrome/158; 6 non-page targets excluded. |
| `capture_web_screenshot` | ev_3cc08099…: 1280×813 PNG, sha256 773740008bd5…, saved as `screenshots/rea-hero-1280.png` (hash matches). |
| `inspect_web_page` (observation 1000 ms) | ev_63cfc8f1…: 2 scripts (6,474-byte inline script plus the Netlify HUD script), 12 same-origin image resources under /images/, about 1,047 accessibility nodes counted. **The DOM, frames and accessibility text were not returned.** The DOM section said "unsupported_url", and accessibility text, script sources and storage were "not_approved" because they were not requested. Fonts and colours therefore came from the raw HTML `<style>` block via curl, not from REA. |
| Not used | `capture_browser_scenario`: not needed, since the page is static and has no form. |

Other captures: full-page Chrome screenshot (1280 wide), sliced into `screenshots/full-00.png` … `full-05.png`.
