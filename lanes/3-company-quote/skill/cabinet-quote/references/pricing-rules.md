# Pricing rules

All prices are CAD and **estimated** (lane 2's illustrative catalog). `scripts/quote.py`
implements exactly these rules; if this file and the script disagree, the script
is what runs, and the disagreement is a bug.

## 1. Feasibility gate (run first, per item)

Each dimension in `catalog.yaml` has `min`, `max`, `increment`. Policy is in
`feasibility`: `max_filler` 3 in, `measure_tolerance` 0.125 in.

| Case | Result |
| --- | --- |
| Value below `min` | **block**: ask for another product or a re-measure |
| Width on an increment (within tolerance) | build that size |
| Width off increment | build the next size down; the gap becomes a filler strip if it is 3 in or less, else **block** |
| Width above `max` + 3 in | **owner_review**: custom size or a two-cabinet split |
| Height or depth larger than the box | build the largest step that fits; a smaller box fits a bigger space |
| Fixed dimension (`increment: 0`) | the space must be at least that size |

## 2. Cabinet unit price

```
sized   = base_price + sum over width, height, depth of
          ((built_size - min) / increment) * price_per_step
percent = sum of the percent effects of material, finish_colour, door_style
unit    = sized * (1 + percent / 100)
        + per_front effects * product.fronts      (handle, glass_insert)
        + flat effects                           (key_lock, custom_match)
quantity on the quote = item.quantity * stack_count
```

Example (STO-TALL, 30 W x 84 H x 24 D, melamine, espresso, slab, steel bar
pull, keyed alike): 780 + 1x90 + 2x70 + 1x45 = 1,055; percent 0; + 60 lock =
**$1,115.00**.

## 3. Lines priced outside the cabinet

These get their own quote lines. The SKUs are lane 3's; they are not in lane 2's
catalog yet (open question).

| Line | SKU | Rule |
| --- | --- | --- |
| Countertop | `CT-WLAM`, `CT-WQTZ` | `per_linear_ft` x measured width / 12 x quantity (cut to the opening, not the box) |
| Stacking kit | `HW-STACK` | `stack_count` price x (stack_count - 1) x quantity |
| Delivery only | `SVC-DELV` | `per_order`, once |
| Delivery and installation | `SVC-INST` | `flat` x number of cabinets |
| Repairs | catalog `services` SKUs | price x quantity, from `repairs[].service_sku` |

Filler strips are listed on the cabinet line and not charged (open question).

## 4. Constraints

Every constraint in `catalog.yaml` is evaluated per item, with the spec-level
`installation` and `product.<attribute>` of the chosen SKU in scope. `block`
stops the quote; `owner_review` holds it.

## 5. Totals and payment

- **Vancouver, BC** (`company.yaml` `taxes`, which overrides the catalog's GST-only `tax`):
  - GST 5% on the whole subtotal.
  - PST 7% only on lines that stay goods: freestanding SKUs, anything not installed by us
    (pickup or delivery only), repairs, and the install fee for those pieces. Cabinets in
    `affixed_when_installed` that we supply and install become part of the building: we pay
    PST on our materials and the customer is not charged PST
    ([BC PST for real property contractors](https://www2.gov.bc.ca/gov/content/taxes/sales-taxes/pst/charge-collect/pst-real-property-contractors/contractors-charging-pst)).
    Lines that carry PST are marked "PST" on the quote. Assumption: confirm with an accountant.
  - Sample: PST base $2,060.00 (file cabinet, stacked units, stacking kit, 3 installs) → $144.20.
- Payment: 50% deposit on acceptance, 40% on delivery or install, 10% holdback
  on completion (pattern from a Calgary shop's published terms; see research.md).
  The holdback absorbs rounding.
- Quote valid `quote_valid_days` (30). Lead time `lead_time_weeks`: 3 standard, 5 custom.

## 6. Status

| Status | Exit code | Agent action |
| --- | --- | --- |
| `ready` | 0 | send the quote |
| `owner_review` | 1 | send the draft to the owner with the listed reasons; tell the customer when to expect it |
| `blocked` | 2 | ask the customer the question that resolves each `block` issue, then re-run |

`owner_review` is raised by: owner_review constraints, a width over the
largest size, `unknowns` in the spec, `dimension_source: photo_estimate`, and
any repair findings from photos.
