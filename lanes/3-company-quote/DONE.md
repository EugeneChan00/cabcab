# Lane 3: company and quote — DONE

**Artifact:** https://claude.ai/artifact/XwcbaDENqkEfvFe72WcqqW
**Slug:** `fa92429f-48ca-4dab-b060-a6d3ea3befa5` (private to the user)

## Summary

1. Researched three Calgary cabinet sellers from their public sites (Casa Flores Cabinetry, Bjornson Designs, Cabinet Express/Zen Living): products, options, intake questions, timelines, payment and warranty. None publishes prices. All ask for dimensions first. Fastest published reply: 2–3 business days.
2. Invented the mock company **Larchline Cabinet Co.** (fictional name, 555 phone, `.example` email, "000 Sample Street"). A web search found no real business by that name. Every quote is marked "SAMPLE QUOTE · FICTIONAL COMPANY".
3. `quote-template.pdf`: a 2-page quote for a co-working break room and office (9 lines, 7 cabinets, filler from the dimension gate, keyed-alike locks, stacked storage, install), CAD 5,620.27 with 5% GST, a 50/40/10 payment schedule and 8 terms modelled on the research.
4. `skill/cabinet-quote/`: SKILL.md workflow (intake, photo repair check, dimension gate first, product, options, delivery, price, act on status), lane 2's catalog, generated questions, pricing rules, company terms, and `quote.py`. The script turns a lane 2 spec into JSON plus quote HTML and returns ready (0), owner_review (1) or blocked (2).
5. Artifact page: research findings, the quote rendered in HTML, the field mapping to lane 2's catalog, and what the skill does.

## Files

- `research.md`: research with sources; every price marked sourced or estimated
- `quote-template.pdf`, `quote-template.html` (HTML source; produced by `quote.py`, printed with headless Chrome)
- `artifact.src.html` (page template), `artifact.html` (published page = template + quote fragment)
- `skill/cabinet-quote/SKILL.md`
- `skill/cabinet-quote/references/catalog.yaml` (byte-identical copy of lane 2's as of finishing), `company.yaml`, `pricing-rules.md`, `questions.md` (generated from lane 2's schema)
- `skill/cabinet-quote/scripts/quote.py`, `scripts/questions.py`
- `skill/cabinet-quote/examples/breakroom-office.yaml`, `breakroom-office.quote.json`

## Verified

- `quote.py` on lane 2's three example specs gives the same lines and totals as lane 2's `validate.py`, to the cent (3,925.36; 219.45; 3,743.25).
- Lane 2's five invalid specs are stopped: three blocked (exit 2), `missing-depth` blocked, `too-wide` held for owner review, which matches lane 2's owner_review label.
- My sample spec passes lane 2's `validate.py` (schema + catalog checks), run on a scratch copy of lane 2's folder. Lane 2's files were not changed. Its pricer gets the same total, 5,620.27.
- Hand-checked unit prices (e.g. STO-TALL 780 + 90 + 140 + 45 + 60 = 1,115).
- All YAML in the skill parses. I viewed the PDF and checked it: 2 pages, the table header repeats, and the totals block does not split.
- Artifact checked at 1280px. At phone size headless Chrome can only go down to 500px, and the page fits there with no horizontal scroll. Not checked on a real 390px phone.

## Not verified / estimated

- All prices are lane 2's illustrative estimates. The sample base run works out to about $310 per linear foot installed, below the converted custom-cabinet range ($686–1,646/ft), so we price like a stock-box shop.
- City (Calgary) and currency (CAD) are assumed.
- No shop was contacted. Bjornson's timelines, payment terms and warranty, and Cabinet Express's deposit, are not published.
- Larchline's warranty (2 years) and payment split (50/40/10) are our choices, modelled on the shops.

## Open questions for the team

1. Is the city really Calgary? If not, the GST rate (Alberta has no PST) and the research change.
2. Should catalog prices go up so the pitch can say "custom"? The current numbers sit at stock-box level.
3. Filler strips are noted on the quote line but not charged. Do we want a filler SKU and price (lane 2)?
4. `references/catalog.yaml` is a copy. If lane 2 changes the catalog after this, re-run the three sync commands at the end of SKILL.md.
5. How is the quote sent on each channel (PDF attachment, link, inline summary)? That belongs to lane 1 and Keiki. The skill only produces the HTML/PDF and the status.
