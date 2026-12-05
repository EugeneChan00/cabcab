# Lane 2: cabinet schema — DONE

## Update v0.3.0 (after the first DONE): materials, top cabinet, drilling

Added at the team's request. **Backward compatible:** the new spec fields are optional, and their defaults add $0. Lane 3's `breakroom-office.yaml` still passes, and still totals $5,620.27.

- **Material:** each `material` value now carries `details` (box, fronts, edge, back, moisture_resistant). Thicknesses are typical shop practice, ASSUMED.
- **`top_cabinet`** (new optional item field): `none | open_hutch | matching_upper | glass_upper`. It is billed as its own line per linear foot under `TOP-HUT` / `TOP-UPR` / `TOP-GLS`. The hutch is modelled on the shelf unit sitting on the dark drawer run (frames t283s, t290s). Uppers require `delivery_install` (rule `upper-needs-install`).
- **`handle_size`** (new optional item field): the centre-to-centre hole spacing, `cc_96mm` to `cc_256mm`, `single_hole` or `no_holes`. If omitted: a knob gets `single_hole`, push-to-open gets `no_holes`, and anything else gets the product default. New rules: `knob-one-hole`, `pull-two-holes`, `push-open-no-holes`.
- **`handle_position`** (new optional item field): `standard | top_rail | centred | match_existing` (the last one is held for owner review).
- **`drilling`** (new catalog section, in mm): hinge cup 35 mm wide × 13 mm deep, 4 mm from the edge, centres 76 mm from the top and bottom, with 2/3/4 hinges by door height. Handle and knob holes 5 mm through. Cam lock bore 19 mm, 25 mm below the top edge. Shelf pins 5 mm, every 32 mm, 37 mm setback. Pulls keep 25 mm clear of the front's ends. Typical published values, ASSUMED; confirm against the chosen hardware's spec sheet.
- **Products** gain `front_type` (door/drawer) and `mount` (base/wall/tall). A 2-door product narrower than 24 in is built, drilled and priced with 1 door.
- `validate.py` now prints a drilling plan per cabinet, and rejects a pull too long for its front. There are 2 new negative tests: `pull-too-long`, `knob-two-holes`.
- Questions: lane 1 should add the asks for `handle_size`, `handle_position` and `top_cabinet` (the `x-ask` fields in the schema). Lane 3's quote.py should bill `top_cabinet` lines and the per-front `handle_size` surcharge, and should use the 1-door rule.


Artifact: https://claude.ai/artifact/MfeC8dcQ4EKupmc8pb2WCi
Slug: a75bf4f0-a7cd-42c0-8f1c-9c52b486cba3 (private to the owner)

## Summary

1. `catalog.schema.yaml` is a JSON Schema (2020-12, in YAML). It has two roots: `$defs/catalog` and `$defs/spec`. Every spec field carries `x-ask` (the question), `x-stage` (intake, gate, product, options, delivery) and `x-if-unknown`.
2. `catalog.yaml` has 9 products across all four families (kitchen, washroom, storage, room), modelled on the cabinets in the room. It also has 11 options with price effects, 7 repair services, 11 constraints, a drilling section, a size-gate policy, a repair-or-replace policy and 5% GST.
3. Three example specs pass and price out (v0.3 adds uppers, a hutch, longer pulls and a handle repair to them): a kitchen plus washroom job, a repair of the lateral file cabinet from photos, and a storage room with stacked units. Seven invalid specs are each rejected for the intended reason.
4. `validate.py` checks parsing, the schema, catalog consistency, that every field has a question, the size gate, allowed options and constraints. It also prices each spec. Run `uv run --with pyyaml --with jsonschema python validate.py`; the output is in `validation-output.txt` (ALL CHECKS PASSED).
5. Cross-check with lane 3: their example `breakroom-office.yaml` passes my validator, and my pricer reproduces their quote total of $5,620.27 to the cent.

## Files

- `catalog.schema.yaml`: the schema
- `catalog.yaml`: the sample catalog, the field-name authority
- `examples/1-kitchen-and-washroom.yaml`, `examples/2-file-cabinet-repair.yaml`, `examples/3-storage-room.yaml`
- `examples/invalid/*.yaml`: 7 negative tests, each with an `expect_error`
- `validate.py`, `validation-output.txt`
- `build_page.py`, `page.template.html`, `artifact/index.html`: the page is generated from the YAML and the validator, so it cannot drift from the files

## Field names (shared vocabulary)

Item fields: `family, sku, width, height, depth, quantity, material, finish_colour, door_style, handle, key_lock, countertop, stack_count`, plus optional `top_cabinet, handle_size, handle_position`.
Spec fields: `customer{name, channel, contact, postal_code}, job_type, dimension_source, installation, repairs[], unknowns[], compare_to_sku`.
`stackable` and `max_stack` are product attributes. The customer answers `stack_count`.

Changes made after the first draft, to match lane 3:
- `quantity` counts stacks, so cabinets = quantity × stack_count.
- Stacking is billed as `HW-STACK` per joint.
- Countertops are billed as `CT-WLAM` / `CT-WQTZ` per linear foot of the measured opening (so the top covers fillers). Feet are rounded half up.
- Delivery is billed as `SVC-DELV` and installation as `SVC-INST`.
- Installation value `not_needed` was added for repairs.

## Verified, and not verified

- Verified: every YAML file parses. The schema is valid 2020-12. The catalog and the 3 examples conform. The 7 invalid specs are rejected. Lane 3's example conforms and its total matches.
- Not verified: all prices are estimates, not sourced. Inches are an assumption. Product size ranges are plausible shop practice, not measured, because the stills are blurred. Washroom products are not in the stills; they are modelled on the kitchen base.
- I did not check lane 1's `flow.md` question by question against `x-ask`. Lane 1 uses these field names (checked by grep).

## Open questions for the team

1. Inches or millimetres? Lane 3's research should confirm what Calgary shops quote in.
2. Should the questions live only in the schema (`x-ask`), or should lane 1's flow be the source? Right now both exist and could drift.
3. Repair-or-replace threshold is 50% of a new cabinet: is that the right rule for the demo?
4. Does "room" (office or living-room furniture: the lateral file cabinet and the drawer run) match what the speaker meant by "room cabinets"?
5. Lane 3 keeps a copy at `skill/cabinet-quote/references/catalog.yaml`. Re-copy it from lane 2 before the demo; it was missing the latest SKU fields when I checked.
6. Drilling values are typical, not checked against a supplier sheet. Which hinge and pull brands will the mock company use?
7. "Top cabinet" is read as a hutch on top or an upper on the wall above. If it meant something else (for example the countertop, which already exists as `countertop`), say so.
