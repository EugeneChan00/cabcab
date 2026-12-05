# Customer flow: quoting agent, customer and owner

From first contact to accepted quote. Three actors: the **customer**, the
**agent** (powered by Keiki, on every channel) and the **owner** (the
business). Steps are numbered; decision points are marked **D**; owner
touchpoints are marked **OWNER**.

Field names follow lane 2's `catalog.schema.yaml` (`$defs/spec`,
`$defs/spec_item`, `$defs/repair_finding`) and `catalog.yaml` v0.2.0, read on
2026-12-05. The question the agent asks for each field is that field's
`x-ask` in the schema; what it does when the customer does not know is its
`x-if-unknown`. Catalog units are **inches**. Anything this flow needs that the
schema does not have is marked *(proposed)*.

## 1. Intake (any channel)

1.1 Customer reaches the business by SMS, iMessage, WhatsApp, web chat, email
    or a missed call that triggers a text back. The agent answers within
    seconds, names the business, and says it is an assistant that prepares
    quotes and that the owner reviews every quote.
1.2 Agent captures `customer.name`, `customer.contact` and
    `customer.postal_code`; `customer.channel` is set from the channel used,
    not asked.
1.3 Agent asks `job_type`: "Is this for new cabinets, replacing ones you
    have, or fixing an existing cabinet?"

**D1. New or existing?** (`job_type`)
- `new` → step 2.
- `replace` or `repair` (broken, worn, lock not working) → step 3.
- Not sure → ask for a photo (step 3.1); the photo decides.

## 2. Family and use

2.1 Agent asks which room or use: kitchen, washroom, storage, or room
    (e.g. office, bedroom) → fills `family`.
2.2 Agent asks what it will hold and whether it must lock (files, tools,
    medicine). The answer points at a product with `lockable: true` and
    pre-fills `key_lock`.
2.3 Agent shows two or three products from the catalog for that family as
    photos and fills `sku` (e.g. the 2-drawer lateral file cabinet, the
    slab-door kitchen base, the drawer-base cabinet for a run, the tall
    storage cabinet).

## 3. Photo intake and repair-or-replace (existing cabinets)

3.1 Agent asks for three photos: the whole cabinet front, the damaged part
    close up, and the inside/hinge or lock if relevant.
3.2 Agent checks each photo is usable (in focus, whole cabinet in frame, lit).
    If not, it asks once more with a specific instruction ("step back so the
    whole front fits").
3.3 Agent records one `repairs[]` entry (`repair_finding`) per part it can
    judge: `component` (hinge, slide, lock, handle, front, carcass, top),
    `condition` (ok, worn, loose, broken, missing, not_checked), proposed
    `action`, and the `photo`. Hinge, slide, handle and lock are always
    checked (`repair_policy.always_check`).
3.4 Agent asks the customer the questions a photo cannot answer:
    - Does the key turn and the lock latch and release? Do you have the key?
    - Do drawers close fully? Does anything sag when loaded?
    - Water damage or swelling at the base (washroom, kitchen sink)?

**D2. Repair or replace?** The agent proposes; the owner decides.
- Minor: loose hinge, misaligned door, missing handle, lock cylinder fault
  with a sound carcass → **repair** line items (handle, lock, hinge, slide).
  Go to step 7 with a repair quote.
- Carcass cracked, swollen or out of square, or repair total above 50% of a
  new matching cabinet (`repair_policy.replace_if`,
  `replace_threshold_percent: 50`; the agent sets `compare_to_sku`) →
  **replace**. Go to step 4 with the old cabinet's measurements as the
  starting point.
- Every repair quote carries the call-out line (`call_out_sku: SVC-CALL`).
- Safety risk (cabinet tipping, shelf likely to fall when loaded, as the
  second speaker warned) → tell the customer to unload it now, and flag to
  the owner as urgent. **OWNER** takes over.
- Not confident from photos → **OWNER** review, or offer a site visit.

The agent never states a repair is safe; it says what it sees and that the
owner confirms.

## 4. Feasibility gate: dimensions first

This is the first gate for every new or replacement cabinet. Nothing about
colour or doors is asked until it passes.

4.1 Agent asks for `width`, `height`, `depth` of the space (or of the cabinet
    being replaced), plus any limit: under a window, beside an appliance,
    under a countertop, ceiling height for tall units.
4.2 Agent explains how to measure in one line and accepts any of: typed
    numbers, a screenshot of the iPhone Measure app, a photo of a tape on the
    cabinet. See `spike-dimension-capture.md`.
4.3 Agent records `dimension_source` (customer_tape, phone_ar,
    photo_estimate, site_visit), converts to inches (catalog unit), reads the
    numbers back in inches and mm, and asks the customer to confirm. If the
    source is `phone_ar` or `photo_estimate`, the quote is marked "subject to
    site measure": phone accuracy (about 1–2 cm) is far coarser than the
    catalog's `measure_tolerance` of 1/8 in.
4.4 Agent cross-checks the photo for plausibility (a 2 m wide "base cabinet"
    in a photo of a small washroom vanity is questioned).

**D3. Can this be done, given the dimensions?** Agent checks the numbers
against the catalog's dimension ranges and increments for the family.
- **On an increment within range** → note the size (and its
  `price_per_step` effect); go to step 5.
- **Within range, off-increment** → catalog policy `round_down_with_filler`:
  build the next size down and close the gap with a filler strip, if the gap
  is at most `max_filler` (3 in). A bigger gap fails this branch. Go to
  step 5.
- **Too big for one unit** → offer a run (`quantity` = run length ÷ width)
  or, for products with `stackable: true`, a stack (`stack_count` up to
  `max_stack`); re-check each unit; go to step 5.
- **Outside every range** → catalog policy `out_of_range: owner_review`:
  agent offers the nearest alternatives, and **OWNER** decides on a custom
  quote or a polite decline.
- **Numbers missing or doubtful** → step 6 (customer does not know).

## 5. Option walkthrough

Only after D3 passes. One question at a time, each with photos or swatches
and a default, each filling one field.

Order follows the schema's `x-order` within `x-stage: options`; only values in
the product's `allowed` list are offered.

5.0 `quantity` (product stage).
5.1 `material` (melamine, thermofoil, maple plywood, oak veneer). The
    catalog's constraints limit what follows.
5.2 `finish_colour`.
5.3 `door_style` (slab, shaker, glass insert).
5.4 `handle` (bar pull as in the room, knob, edge pull, push-to-open).
5.5 `key_lock` (only for lockable products; confirm if pre-filled in 2.2).
5.6 `countertop` (none, white laminate, white quartz; only for products that
    take a top).
5.7 `stack_count` (only for stackable products).
5.8 `installation` (pickup, delivery, delivery and installation; delivery
    stage). *(proposed: `removal_of_old` for replace jobs)*.
5.9 Agent shows a running estimate range after each answer that changes
    price, so the customer is not surprised at the end.

**D4. Option conflict?** If a choice breaks a catalog constraint (e.g. key
lock on a door style that cannot take one), the agent says why and offers the
nearest allowed choice.

## 6. When the customer does not know

At any step:

6.1 Offer the default and say what it is ("most people choose the bar
    handle; I'll put that in and you can change it").
6.2 Offer a picture choice instead of a word ("which looks more like yours?").
6.3 For dimensions: offer a measuring how-to, or book a measure visit.
6.4 Apply the field's `x-if-unknown` rule and add the field name to the
    spec's `unknowns` list, so the quote shows it as an assumption and the
    owner reviews it.
6.5 Never invent a value silently; never block the quote on a cosmetic
    choice. Dimensions are the exception: no confirmed or owner-measured
    dimensions, no final quote (an estimate range is allowed).

**D5. Enough to quote?**
- All required fields confirmed or safely assumed → step 7.
- Dimensions unknown → send an estimate range plus an offer to measure;
  **OWNER** books the visit.

## 7. Owner approval

7.1 Agent builds the quote from the filled spec (lane 3 skill: line items
    with SKU, description, quantity, unit price, total; terms).
7.2 Agent sends the owner a one-screen summary: spec, assumptions, photos,
    repair/replace call, price, margin flag.

**D6. Owner approval rules** *(proposed defaults; the owner sets them)*
- Auto-send allowed: standard catalog sizes, no repair judgment, no assumed
  dimensions, total under a set amount.
- Owner must approve: any custom size, any repair-or-replace call, any
  assumed field that affects price, any discount request, totals above the
  set amount.
- Owner takes over the conversation: safety risk, angry customer, outside
  range, or the customer asks for a person.

7.3 Owner approves, edits a line, or takes over. Edits go back into the spec
    so the next quote learns the change.

## 8. Send the quote

8.1 Agent sends the quote on the customer's channel as a short message plus
    a PDF/link: total, what is included, lead time (`lead_time_weeks`: 3
    standard, 5 custom), validity (`quote_valid_days`: 30), and the
    assumptions listed plainly.
8.2 Agent states the dimension basis: "based on your measurements; we confirm
    on site before cutting."
8.3 Agent offers clear next steps: accept, change something, or ask a
    question.

## 9. Follow-up and revision

**D7. Customer response?**
- **Accepts** → agent confirms, collects deposit details or hands payment to
  the owner's process, and books the site measure. **OWNER** confirms
  dimensions on site before production. Done.
- **Wants a change** → agent updates the spec, re-runs D3 if any dimension
  changed and D4 for options, issues a new quote version (v2, v3), and
  repeats step 7 if the change needs approval.
- **Questions** → agent answers from the catalog and the quote; anything it
  cannot answer goes to **OWNER**.
- **No reply** → follow up after 2 days and again after 7 days *(proposed
  timing)*, then once before the quote expires; stop after that.
- **Declines** → agent asks one optional question ("price, timing, or
  something else?") and logs the reason for the owner.

## Field coverage against lane 2's schema

Every required field in `$defs/spec` and `$defs/spec_item` is filled by a
step. Checked by reading `catalog.schema.yaml` on 2026-12-05.

| Step | Schema field |
| --- | --- |
| 1.2 | `customer.name`, `customer.contact`, `customer.postal_code`, `customer.channel` (set, not asked) |
| 1.3, D1 | `job_type` |
| 2.1 | `items[].family` |
| 2.3 | `items[].sku` |
| 2.2, 5.5 | `items[].key_lock` |
| 3.3–D2 | `repairs[]` (`component`, `condition`, `action`, `photo`), `compare_to_sku` |
| 4.1–4.3 | `items[].width`, `height`, `depth`, `dimension_source` |
| D3, 5.0 | `items[].quantity`, `items[].stack_count` |
| 5.1–5.4 | `items[].material`, `finish_colour`, `door_style`, `handle` |
| 5.6 | `items[].countertop` |
| 5.8 | `installation` |
| 6.4 | `unknowns` |
| any | `notes`, `items[].line_note` |

Proposed additions for lane 2: `removal_of_old` (replace jobs), a quote
version number for revisions (step 9), and a `safety_flag` on the spec for
the unsafe-cabinet handover in D2.
