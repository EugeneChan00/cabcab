# Lane 2: cabinet schema — DONE

Artifact: https://claude.ai/artifact/MfeC8dcQ4EKupmc8pb2WCi
Slug: a75bf4f0-a7cd-42c0-8f1c-9c52b486cba3 (private to the owner)

## Summary

1. `catalog.schema.yaml` is a JSON Schema (2020-12, in YAML). It has two roots: `$defs/catalog` and `$defs/spec`. Every spec field carries `x-ask` (the question), `x-stage` (intake, gate, product, options, delivery) and `x-if-unknown`.
2. `catalog.yaml` has 9 products across all four families (kitchen, washroom, storage, room), modelled on the cabinets in the room. It also has 8 options with price effects, 7 repair services, 7 constraints, a size-gate policy, a repair-or-replace policy and 5% GST.
3. Three example specs pass and price out: a kitchen plus washroom job, a repair of the lateral file cabinet from photos, and a storage room with stacked units. Five invalid specs are each rejected for the intended reason.
4. `validate.py` checks parsing, the schema, catalog consistency, that every field has a question, the size gate, allowed options and constraints. It also prices each spec. Run `uv run --with pyyaml --with jsonschema python validate.py`; the output is in `validation-output.txt` (ALL CHECKS PASSED).
5. Cross-check with lane 3: their example `breakroom-office.yaml` passes my validator, and my pricer reproduces their quote total of $5,620.27 to the cent.

## Files

- `catalog.schema.yaml`: the schema
- `catalog.yaml`: the sample catalog, the field-name authority
- `examples/1-kitchen-and-washroom.yaml`, `examples/2-file-cabinet-repair.yaml`, `examples/3-storage-room.yaml`
- `examples/invalid/*.yaml`: 5 negative tests, each with an `expect_error`
- `validate.py`, `validation-output.txt`
- `build_page.py`, `page.template.html`, `artifact/index.html`: the page is generated from the YAML and the validator, so it cannot drift from the files

## Field names (shared vocabulary)

Item fields: `family, sku, width, height, depth, quantity, material, finish_colour, door_style, handle, key_lock, countertop, stack_count`.
Spec fields: `customer{name, channel, contact, postal_code}, job_type, dimension_source, installation, repairs[], unknowns[], compare_to_sku`.
`stackable` and `max_stack` are product attributes. The customer answers `stack_count`.

Changes made after the first draft, to match lane 3:
- `quantity` counts stacks, so cabinets = quantity × stack_count.
- Stacking is billed as `HW-STACK` per joint.
- Countertops are billed as `CT-WLAM` / `CT-WQTZ` per linear foot of the measured opening (so the top covers fillers). Feet are rounded half up.
- Delivery is billed as `SVC-DELV` and installation as `SVC-INST`.
- Installation value `not_needed` was added for repairs.

## Verified, and not verified

- Verified: every YAML file parses. The schema is valid 2020-12. The catalog and the 3 examples conform. The 5 invalid specs are rejected. Lane 3's example conforms and its total matches.
- Not verified: all prices are estimates, not sourced. Inches are an assumption. Product size ranges are plausible shop practice, not measured, because the stills are blurred. Washroom products are not in the stills; they are modelled on the kitchen base.
- I did not check lane 1's `flow.md` question by question against `x-ask`. Lane 1 uses these field names (checked by grep).

## Open questions for the team

1. Inches or millimetres? Lane 3's research should confirm what Calgary shops quote in.
2. Should the questions live only in the schema (`x-ask`), or should lane 1's flow be the source? Right now both exist and could drift.
3. Repair-or-replace threshold is 50% of a new cabinet: is that the right rule for the demo?
4. Does "room" (office or living-room furniture: the lateral file cabinet and the drawer run) match what the speaker meant by "room cabinets"?
5. Lane 3 keeps a copy at `skill/cabinet-quote/references/catalog.yaml`. Re-copy it from lane 2 before the demo; it was missing the latest SKU fields when I checked.
