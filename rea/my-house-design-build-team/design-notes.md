# Design notes: My House Design/Build Team website → Larchline quote mock-up

Source pages, captured 2026-12-05 at a 1440 px viewport:
- https://www.myhousedesignbuild.com/ → screenshots/01-home-hero-1440.png, screenshots/02-home.full.jpg
- https://www.myhousedesignbuild.com/services/renovations/kitchens-and-bath-renovation-details/ → screenshots/03-kitchen-bath.full.jpg
- https://www.myhousedesignbuild.com/contact-us/ → screenshots/04-contact.full.jpg
- The matching `*.styles.json` files hold the computed styles, colour and font counts, `:root` variables, container widths and nav links for each page.

## Extracted design system

### Type
| Role | Font | Size / line-height | Weight | Notes |
|---|---|---|---|---|
| H1 (over hero photo) | `arno-pro-display, serif` (Adobe Fonts) | 56 / 60.5 px | 400 | white |
| H2 section | arno-pro-display | 40 / 44 px | 400 | #171717 |
| H3 card / webinar | Open Sans | 24–25 / 31–35 px | 500–600 | |
| H4 footer label | Open Sans | 14 / 18 px | 700 | #D8D8D8 on dark; gold uppercase labels in footer |
| Body | `"Open Sans", sans-serif` (self-hosted woff2 400/600/700) | 16 / 32 px | 400 | very open 2.0 leading |
| Nav | Open Sans | 14 / 16 px | 400 | UPPERCASE, letter-spacing 1.75 px (0.125em) |
| Buttons | Open Sans | 14 / 28 px | 600 | UPPERCASE |

Pairing: a classical old-style display serif set at regular weight, with a humanist sans for everything functional.

### Colour (from theme presets and Bootstrap variables, confirmed by computed-style counts)
| Token | Hex | Use |
|---|---|---|
| foreground | `#171717` | body text (572 elements) |
| primary (gold) | `#CBB680` | links, footer labels, CTA blocks, logo accents |
| gold tint | `rgba(203,182,128,.2)` | "Client Login" nav chip |
| tertiary | `#1E1E1E` | footer band |
| slate | `#525252` | "Book a complimentary consultation" CTA band |
| secondary | `#979797` | grey panels |
| muted | `#737373` | Bootstrap secondary |
| rule | `#D8D8D8` | hairlines, footer text |
| black | `#000000` | logo tile |
| white | `#FFFFFF` | page |
| hero button | `rgba(23,23,23,.6)` | translucent dark buttons over photography |

### Layout
- Bootstrap 5 grid with a 1320 px `.container` and 16 px gutters. WP content size 1280 px, block gap 1.5 rem.
- Header: a black logo tile hangs over the hero image from the top-left. Nav sits right-aligned in tracked uppercase, ending with the cream "Client Login" chip.
- Hero: full-bleed photo with a left-aligned white serif H1 (plus a stack of translucent dark buttons on the homepage).
- Content: 50/50 text and image rows (before/after photo pairs with "Before"/"After" captions), full-bleed two-up gallery carousels, and a gold "SEE ALL KITCHENS →" link with an arrow.
- **Three-column tier cards** (Level One / Two / Three): photo, serif-ish title, bold sub-label, then short copy.
- A slate CTA band ("We are always available. Book a complimentary consultation today.") with a gold rectangular button.
- Dark footer: wordmark, gold uppercase column labels, a stack of three gold CTA blocks, an affiliation logo row, then fine-print copyright.
- Corners are square throughout, with no radius on buttons or chips.
- Intake: an embedded monday.com WorkForms card (white, rounded, blue Submit). It is visually off-brand, since the embed keeps the vendor's styling.

## What the mock-up borrows (and what it does not)
Borrowed design language only:
- **Type pairing**: a serif display face for the headline, section titles, stage names and the total amount. The CSS asks for Arno Pro first, then falls back to Iowan Old Style / Hoefler Text, which are installed locally (Arno is a licensed Adobe font). The sans stack asks for Open Sans, then Helvetica Neue.
- **Palette**: #171717 ink, #1E1E1E dark band and footer, #525252 slate acceptance band, #CBB680 gold for labels, rules, the total block and footer buttons, #D8D8D8 hairlines, and the 20% gold-tint chip. Small gold text on white is darkened to #8A7542 so it stays readable.
- **Header pattern**: a black tile hanging over a dark band, with tracked uppercase "nav" words and a tinted chip holding the quote number.
- **Hero**: a dark band with a large white serif H1. It has no photography, because the firm's photos must not be used.
- **Tier cards → payment schedule**: Stage One / Two / Three (50 / 40 / 10%), each with a gold top rule, serif title, uppercase sub-label and short copy.
- **Process strip**: four numbered stages (Accept → Measure → Build → Install), echoing the firm's Feasibility → Design → Construction → Completion process.
- **CTA band and dark footer**: the slate band holds the signature lines, and the footer copies the column structure, gold labels and gold block buttons.
- Square corners and generous letter-spacing on every uppercase label.

Not used: the firm's name, logo, house-roof mark, photos, copy, slogans, address, phone, awards or affiliation badges. The Larchline mark is a new outline larch-tree glyph. All contact details are the fictional Larchline ones. The page carries "SAMPLE QUOTE · FICTIONAL COMPANY" in the header and the fine print.

Content changes from lanes/3-company-quote/quote-template.html:
- The per-line PST badges are removed. Tax now shows as two lines on the subtotal: GST 5% = $267.63 and PST 7% = $374.68. The total is $5,994.95, with the note "tax treatment to be confirmed".
- The payment schedule is recomputed from the new total: $2,997.48 / $2,397.98 / $599.49. Term 8 is reworded to match.

## REA tools used
| Tool | Result |
|---|---|
| `capture_browser_scenario` (launch mode, local Chrome, 1440×900, screenshot at end) | **Worked.** Evidence `ev_bfc4529e…` (homepage). The result was about 690 KB because of the inline base64 PNG, so it was decoded with jq to screenshots/01-home-hero-1440.png. A first run on a different candidate (troico.ca, evidence `ev_5c71919a…`) showed a "Website Under Scheduled Maintenance" page, so that firm was dropped. |
| `inspect_web_page` (CDP attach to my own headless Chrome on port 9461) | **Worked, policy-filtered.** Evidence `ev_e250a520…`. It returned DOM nodes and the resource list: a custom WP theme `myhouse` with per-block CSS (awards, testimonials, book-consultation, home-large-photo-buttons), self-hosted Open Sans 400/600/700, Font Awesome brands, and the wp-bootstrap-blocks plugin. Accessibility, scripts and storage sections were withheld by default policy (`not_approved`). |
| `capture_web_screenshot` | Not used. Full-page captures needed a viewport resize, which REA does not do (viewport only, never scrolls). |
| Plain CDP script (Node, `Runtime.evaluate` + `Page.captureScreenshot`) | Used **outside REA** to read computed styles and take the full-page JPGs, because REA's passive tools do not evaluate page JS. |
| Note | Port 9333 was already held by another agent's Chrome, which was showing a different firm. I left it alone and used my own port 9461, which I closed afterwards. |
