#!/usr/bin/env python3
"""Validate the cabinet catalog and customer specs, and price each spec.

Run:  uv run --with pyyaml --with jsonschema python validate.py
Exit code 0 when catalog.yaml and every examples/*.yaml pass, and every
examples/invalid/*.yaml fails with the error named in its `expect_error` comment.

Checks:
  1. Every YAML file parses.
  2. catalog.yaml conforms to $defs/catalog; each example to $defs/spec (JSON Schema 2020-12).
  3. Catalog cross-checks: four families, unique SKUs, dimension ranges land on increments,
     defaults and allowed values exist in options, option ids match spec item fields,
     constraint fields exist.
  4. Every spec field carries an x-ask question.
  5. Each spec against the catalog: SKU and family, the feasibility gate on dimensions,
     allowed options, constraints. Then it prices the spec.
"""
import glob
import math
import os
import sys

from decimal import ROUND_HALF_UP, Decimal

import yaml
from jsonschema import Draft202012Validator

HERE = os.path.dirname(os.path.abspath(__file__))
DIMS = ("width", "height", "depth")
NON_OPTION_ITEM_FIELDS = {"family", "sku", "width", "height", "depth", "quantity", "line_note"}
ORDER_OPTIONS = {"installation"}


def r2(x):
    """Round half up to 2 decimals, as a shop's invoice does."""
    return float(Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def load(path):
    with open(path) as f:
        return yaml.safe_load(f)


def sub_validator(schema, name):
    return Draft202012Validator({"$schema": schema["$schema"], "$defs": schema["$defs"], "$ref": f"#/$defs/{name}"})


def schema_errors(validator, doc):
    return [f"{'/'.join(map(str, e.absolute_path)) or '<root>'}: {e.message}" for e in validator.iter_errors(doc)]


# ------------------------------------------------------------------ catalog checks
def check_catalog(cat, schema):
    errs = []
    fams = {f["id"] for f in cat["families"]}
    if fams != {"kitchen", "washroom", "storage", "room"}:
        errs.append(f"families must be the four named in the video, got {sorted(fams)}")
    skus = [p["sku"] for p in cat["products"]] + [s["sku"] for s in cat.get("services", [])]
    dup = {s for s in skus if skus.count(s) > 1}
    if dup:
        errs.append(f"duplicate SKUs: {sorted(dup)}")
    covered = {p["family"] for p in cat["products"]}
    if covered != fams:
        errs.append(f"families without a product: {sorted(fams - covered)}")

    opts = cat["options"]
    item_fields = set(schema["$defs"]["spec_item"]["properties"]) - NON_OPTION_ITEM_FIELDS
    if set(opts) - ORDER_OPTIONS != item_fields:
        errs.append(f"option ids {sorted(set(opts) - ORDER_OPTIONS)} != spec item option fields {sorted(item_fields)}")

    def values(oid):
        return {v["id"] for v in opts[oid].get("values", [])}

    for p in cat["products"]:
        sku = p["sku"]
        for d in DIMS:
            r = p["dimensions"][d]
            if r["min"] > r["max"]:
                errs.append(f"{sku}.{d}: min > max")
            elif r["increment"] == 0 and r["min"] != r["max"]:
                errs.append(f"{sku}.{d}: increment 0 needs min == max")
            elif r["increment"] and not math.isclose(((r["max"] - r["min"]) / r["increment"]) % 1, 0, abs_tol=1e-9):
                errs.append(f"{sku}.{d}: max is not min + n * increment")
        for oid, allowed in p["allowed"].items():
            if oid not in opts:
                errs.append(f"{sku}.allowed: unknown option {oid}")
                continue
            bad = set(allowed) - values(oid)
            if bad:
                errs.append(f"{sku}.allowed.{oid}: unknown values {sorted(bad)}")
        for oid in opts:
            if "values" in opts[oid] and oid not in p["allowed"]:
                errs.append(f"{sku}.allowed: missing option {oid}")
        for oid, v in p["defaults"].items():
            if oid not in opts:
                errs.append(f"{sku}.defaults: unknown option {oid}")
            elif "values" in opts[oid] and v not in p["allowed"].get(oid, []):
                errs.append(f"{sku}.defaults.{oid}={v} not in allowed")
            elif "integer" in opts[oid] and not opts[oid]["integer"]["min"] <= v <= p["max_stack"]:
                errs.append(f"{sku}.defaults.{oid}={v} out of range")
        if p["max_stack"] > 1 and not p["stackable"]:
            errs.append(f"{sku}: max_stack > 1 but not stackable")
    hp = {x["id"] for x in opts["handle_position"]["values"]}
    if set(cat["drilling"]["placement"]) != hp:
        errs.append(f"drilling.placement keys {sorted(cat['drilling']['placement'])} != handle_position values {sorted(hp)}")
    prod_attrs = set(schema["$defs"]["product"]["properties"])
    known = item_fields | NON_OPTION_ITEM_FIELDS | ORDER_OPTIONS
    for c in cat["constraints"]:
        for cond in c["if"] + c.get("then", []):
            for f in [cond["field"]] + ([cond["lte_ref"]] if "lte_ref" in cond else []):
                ok = f[len("product."):] in prod_attrs if f.startswith("product.") else f in known
                if not ok:
                    errs.append(f"constraint {c['id']}: unknown field {f}")
    return errs


def check_questions(schema):
    errs = []
    d = schema["$defs"]
    skip = {"spec": {"spec_version", "items", "repairs", "notes", "unknowns", "customer", "compare_to_sku"},
            "customer": set(), "spec_item": {"line_note"},
            "repair_finding": {"action", "service_sku", "quantity", "photo", "note"}}
    groups = [("spec", d["spec"]["properties"]), ("customer", d["spec"]["properties"]["customer"]["properties"]),
              ("spec_item", d["spec_item"]["properties"]), ("repair_finding", d["repair_finding"]["properties"])]
    for gname, props in groups:
        for f, s in props.items():
            if f in skip[gname]:
                continue
            if not s.get("x-ask"):
                errs.append(f"{gname}.{f}: no x-ask question")
    return errs


# ------------------------------------------------------------------ spec checks
def gate(p, item, cat):
    """Feasibility gate. Returns (errors, notes, built sizes)."""
    errs, notes, built = [], [], {}
    pol = cat["feasibility"]
    for d in DIMS:
        r, v = p["dimensions"][d], item[d]
        if v < r["min"] or v > r["max"] + (pol["max_filler"] if r["increment"] else 0):
            msg = f"{d} {v} outside {p['sku']} range {r['min']}-{r['max']}"
            errs.append(("gate", msg + (" (owner_review: custom size)" if pol["out_of_range"] == "owner_review" else "")))
            continue
        if r["increment"] == 0:
            b = r["min"]
        else:
            steps = math.floor((min(v, r["max"]) - r["min"]) / r["increment"] + 1e-9)
            b = r["min"] + steps * r["increment"]
        gap = round(v - b, 4)
        if gap > 0:
            if r["increment"] == 0 or pol["off_increment"] == "reject" or gap > pol["max_filler"]:
                errs.append(("gate", f"{d} {v} is not a size {p['sku']} is built in"))
                continue
            notes.append(f"gate: {d} {v} -> built at {b} with a {gap} in filler")
        built[d] = b
    return errs, notes, built


def cond_true(cond, item, p, order):
    def get(f):
        if f.startswith("product."):
            return p.get(f[len("product."):])
        return item.get(f, order.get(f))
    v = get(cond["field"])
    if "equals" in cond and v != cond["equals"]:
        return False
    if "in" in cond and v not in cond["in"]:
        return False
    if "not_in" in cond and v in cond["not_in"]:
        return False
    if "gte" in cond and not (v is not None and v >= cond["gte"]):
        return False
    if "lte" in cond and not (v is not None and v <= cond["lte"]):
        return False
    if "lte_ref" in cond and not (v is not None and v <= get(cond["lte_ref"])):
        return False
    return True


def effect(price, base, p, item, width):
    t, a = price["type"], price["amount"]
    return {
        "percent": base * a / 100,
        "flat": a,
        "per_front": a * p["fronts"],
        "per_linear_ft": a * r2(width / 12),
        "per_order": 0,
        "per_stack_joint": 0,
    }[t]


HANDLE_HOLES = {"knob": "single_hole", "push_to_open": "no_holes"}
CC_MM = {"cc_96mm": 96, "cc_128mm": 128, "cc_160mm": 160, "cc_192mm": 192, "cc_256mm": 256}


def with_fronts(p, width, cat):
    """A 2-door product narrower than drilling.single_door_below_in gets one door."""
    if p["front_type"] == "door" and p["fronts"] == 2 and width < cat["drilling"]["single_door_below_in"]:
        return {**p, "fronts": 1}
    return p


def drilling_plan(p, item, built, cat):
    """Where the shop drills, per cabinet. Returns (plan lines, errors)."""
    dr, plan, errs = cat["drilling"], [], []
    n = p["fronts"]
    if not n or len(built) < 3:
        return plan, errs
    W, H = built["width"] * 25.4, built["height"] * 25.4
    pos, hs, m = item["handle_position"], item["handle_size"], dr["handle_edge_margin"]
    locked = item["key_lock"] != "none"
    if p["front_type"] == "door":
        fw, fh = W / n, H
        hc = dr["hinge_cup"]
        hinges = next(h["hinges"] for h in hc["hinges_per_door"] if built["height"] <= h["max_height_in"])
        plan.append(f"{n} door(s), about {fw:.0f} x {fh:.0f} mm. Hinges: {hinges} cups per door, "
                    f"{hc['diameter']} mm wide x {hc['depth']} mm deep, {hc['edge_gap']} mm from the hinge edge, "
                    f"centres {hc['from_top_and_bottom']} mm from top and bottom"
                    + (", the rest evenly between." if hinges > 2 else "."))
        sp = dr["shelf_pins"]
        plan.append(f"Shelf pins: {sp['diameter']} mm holes, {sp['depth']} mm deep, every {sp['spacing']} mm "
                    f"up both sides, rows {sp['setback_front']} mm from the front and back.")
        vertical = pos == "standard"
        span = fh if vertical else fw
    else:
        fw, fh = W, H / n
        plan.append(f"{n} drawer front(s), about {fw:.0f} x {fh:.0f} mm.")
        vertical, span = False, fw
    where = dr["placement"][pos][p["front_type"]]
    where = where[0].lower() + where[1:]
    if pos == "standard" and p["front_type"] == "door":
        end = {"base": "top hole 64 mm below the top edge", "wall": "bottom hole 64 mm above the bottom edge",
               "tall": "centred 1000 mm above the floor"}[p["mount"]]
        where = f"vertical, hole line 51 mm in from the opening edge, {end}."
    if pos == "top_rail":
        where = (f"horizontal, centred, hole line {dr['top_rail_from_top']} mm below the top edge"
                 + (f"; {dr['top_rail_from_top_with_lock']} mm on the top front, so the lock sits above the pull."
                    if locked else "."))
    cc = CC_MM.get(hs)
    if hs == "single_hole":
        plan.append(f"Knob: one {dr['knob_hole']['diameter']} mm through-hole per front; {where}")
    elif cc:
        if cc + 2 * m > span:
            errs.append(("drilling", f"a {cc} mm handle does not fit a front {span:.0f} mm "
                                     f"{'tall' if vertical else 'wide'} ({m} mm clear at each end); choose a shorter handle"))
        plan.append(f"Handle: two {dr['handle_hole']['diameter']} mm through-holes {cc} mm apart on every front; {where}")
    else:
        plan.append("No handle holes (push-to-open latch).")
    if locked:
        lb = dr["lock_bore"]
        plan.append(f"Lock: one {lb['diameter']} mm bore in the top front, centred, {lb['from_top_edge']} mm below the top edge"
                    + (", keyed alike across the order." if item["key_lock"] == "keyed_alike" else "."))
    return plan, errs


def check_spec(spec, cat):
    """Returns (errors, reviews, notes, quote lines, totals)."""
    errs, reviews, notes, lines = [], [], [], []
    prods = {p["sku"]: p for p in cat["products"]}
    svcs = {s["sku"]: s for s in cat.get("services", [])}
    opts = cat["options"]
    inst = spec["installation"]
    if inst not in {v["id"] for v in opts["installation"]["values"]}:
        errs.append(("option", f"installation={inst} not offered"))
    order = {"installation": inst}
    cabinets = 0
    for i, raw in enumerate(spec["items"], 1):
        item = raw
        tag = f"item {i} ({item['sku']})"
        p = prods.get(item["sku"])
        if not p:
            errs.append(("sku", f"{tag}: unknown SKU"))
            continue
        if p["family"] != item["family"]:
            errs.append(("sku", f"{tag}: family {item['family']} but SKU is {p['family']}"))
        item = {**{k: v for k, v in p["defaults"].items() if k not in ORDER_OPTIONS}, **item}
        if "handle_size" not in raw:
            item["handle_size"] = HANDLE_HOLES.get(item["handle"], item["handle_size"])
        g_errs, g_notes, built = gate(p, item, cat)
        p = with_fronts(p, built.get("width", item["width"]), cat)
        errs += [(k, f"{tag}: {m}") for k, m in g_errs]
        notes += [f"{tag}: {n}" for n in g_notes]
        for oid, o in opts.items():
            if oid in ORDER_OPTIONS:
                continue
            v = item[oid]
            if "values" in o:
                if v not in p["allowed"][oid]:
                    errs.append(("option", f"{tag}: {oid}={v} not available on this product"))
                elif any(x["id"] == v and x.get("owner_review") for x in o["values"]):
                    reviews.append(f"{tag}: {oid}={v} needs owner review")
            elif not o["integer"]["min"] <= v <= o["integer"]["max"]:
                errs.append(("option", f"{tag}: {oid}={v} out of range"))
        if inst not in p["allowed"]["installation"]:
            errs.append(("option", f"{tag}: installation={inst} not available on this product"))
        for c in cat["constraints"]:
            if all(cond_true(x, item, p, order) for x in c["if"]):
                if not c.get("then") or not all(cond_true(x, item, p, order) for x in c["then"]):
                    (errs.append(("constraint:" + c["id"], f"{tag}: {c['message']}")) if c["severity"] == "block"
                     else reviews.append(f"{tag}: {c['message']} [{c['id']}]"))
        if len(built) < 3:
            continue
        # price
        sized = p["base_price"] + sum(
            (round((built[d] - p["dimensions"][d]["min"]) / p["dimensions"][d]["increment"])
             if p["dimensions"][d]["increment"] else 0) * p["dimensions"][d]["price_per_step"] for d in DIMS)
        unit = sized
        parts = [f"sized {sized:.2f}"]
        own_lines = []
        for oid, o in opts.items():
            if "values" not in o or oid in ORDER_OPTIONS:
                continue
            v = item[oid]
            val = next(x for x in o["values"] if x["id"] == v)
            if val.get("sku"):
                own_lines.append((val, oid, v))
                continue
            e = effect(val["price"], sized, p, item, item["width"])
            if e:
                unit += e
                parts.append(f"{oid}={v} {e:+.2f}")
        q = item["quantity"] * item["stack_count"]
        cabinets += q
        plan, d_errs = drilling_plan(p, item, built, cat)
        errs += [(k, f"{tag}: {m}") for k, m in d_errs]
        lines.append({"sku": p["sku"], "description": f"{p['name']}, {built['width']}x{built['height']}x{built['depth']} in",
                      "qty": q, "unit": r2(unit), "total": r2(unit * q), "build": "; ".join(parts),
                      "material": next(x for x in opts["material"]["values"] if x["id"] == item["material"]).get("details"),
                      "drilling": plan})
        for val, oid, v in own_lines:
            pr = val["price"]
            if pr["type"] == "per_linear_ft":
                qty, desc = r2(item["width"] / 12 * q), f"{val['label']}, {item['width']} in x {q}, lin ft"
            else:
                qty, desc = q, val["label"]
            if pr["amount"]:
                lines.append({"sku": val["sku"], "description": desc, "qty": qty, "unit": pr["amount"],
                              "total": r2(pr["amount"] * qty), "build": f"{oid}={v} for {p['sku']}"})
        joints = item["quantity"] * (item["stack_count"] - 1)
        if joints:
            so = opts["stack_count"]
            lines.append({"sku": so.get("sku", "STACK"), "description": f"Stacking kit for {p['sku']}, per joint",
                          "qty": joints, "unit": so["price"]["amount"], "total": joints * so["price"]["amount"],
                          "build": f"{item['quantity']} stack(s) of {item['stack_count']}"})
    # order-level installation: its own line, per cabinet (flat) or once (per_order)
    iv = next((x for x in opts["installation"]["values"] if x["id"] == inst), None)
    if iv and iv["price"]["amount"]:
        q = cabinets if iv["price"]["type"] == "flat" else 1
        if q:
            lines.append({"sku": iv.get("sku", "INSTALL"), "description": iv["label"], "qty": q,
                          "unit": iv["price"]["amount"], "total": iv["price"]["amount"] * q,
                          "build": iv["price"]["type"]})
    # repairs
    for r in spec.get("repairs", []):
        if r["action"] in ("repair", "replace_part"):
            s = svcs.get(r.get("service_sku"))
            if not s:
                errs.append(("repair", f"repair {r['component']}: needs a known service_sku"))
                continue
            q = r.get("quantity", 1)
            lines.append({"sku": s["sku"], "description": s["name"], "qty": q, "unit": s["price"]["amount"],
                          "total": s["price"]["amount"] * q, "build": f"{r['component']} {r['condition']}"})
        elif r["action"] == "replace_cabinet":
            reviews.append(f"repair {r['component']}: recommend replacing the cabinet")
        if r["condition"] == "not_checked":
            reviews.append(f"repair {r['component']}: not checked from photo")
    if spec["job_type"] == "repair" and any(l["sku"] in svcs for l in lines):
        co = svcs.get(cat["repair_policy"].get("call_out_sku"))
        if co:
            lines.append({"sku": co["sku"], "description": co["name"], "qty": 1, "unit": co["price"]["amount"],
                          "total": co["price"]["amount"], "build": "repair call-out"})
    if spec["job_type"] == "repair" and spec.get("repairs"):
        reviews.append("repair-or-replace from photos: owner confirms before sending (repair_policy)")
        ref = prods.get(spec.get("compare_to_sku"))
        if ref:
            new = ref["base_price"] + sum(effect(next(x for x in opts[o]["values"] if x["id"] == v)["price"],
                                                 ref["base_price"], ref, {}, ref["dimensions"]["width"]["min"])
                                          for o, v in ref["defaults"].items() if "values" in opts[o] and o not in ORDER_OPTIONS)
            fix = sum(l["total"] for l in lines)
            pct = 100 * fix / new
            limit = cat["repair_policy"]["replace_threshold_percent"]
            notes.append(f"repair {fix:.2f} = {pct:.0f}% of a new {ref['sku']} ({new:.2f}); "
                         f"{'repair' if pct <= limit else 'replace'} (threshold {limit}%)")
    if spec.get("dimension_source") in ("photo_estimate", None):
        reviews.append("dimensions not measured: quote marked 'subject to site measure'")
    for u in spec.get("unknowns", []):
        reviews.append(f"customer did not know: {u} (default used)")
    sub = r2(sum(l["total"] for l in lines))
    tax = r2(sub * cat["tax"]["percent"] / 100)
    return errs, reviews, notes, lines, {"subtotal": sub, "tax": tax, "total": r2(sub + tax)}


def main():
    ok = True
    schema = load(os.path.join(HERE, "catalog.schema.yaml"))
    Draft202012Validator.check_schema(schema)
    print("schema: catalog.schema.yaml is a valid JSON Schema 2020-12 document")
    cat_v, spec_v = sub_validator(schema, "catalog"), sub_validator(schema, "spec")
    cat = load(os.path.join(HERE, "catalog.yaml"))
    errs = schema_errors(cat_v, cat) or check_catalog(cat, schema)
    errs += check_questions(schema)
    print(f"catalog: {'PASS' if not errs else 'FAIL'} ({len(cat['products'])} products, "
          f"{len(cat.get('services', []))} services, {len(cat['constraints'])} constraints)")
    for e in errs:
        print("  -", e)
    ok &= not errs

    for path in sorted(glob.glob(os.path.join(HERE, "examples", "*.yaml"))):
        spec = load(path)
        name = os.path.relpath(path, HERE)
        s_errs = schema_errors(spec_v, spec)
        if s_errs:
            print(f"{name}: FAIL (schema)")
            for e in s_errs:
                print("  -", e)
            ok = False
            continue
        c_errs, reviews, notes, lines, tot = check_spec(spec, cat)
        print(f"{name}: {'PASS' if not c_errs else 'FAIL'}")
        for _, e in c_errs:
            print("  - ERROR", e)
        for n in notes:
            print("  - note:", n)
        for r in reviews:
            print("  - owner review:", r)
        for l in lines:
            print(f"    {l['sku']:<11} x{l['qty']:<5} {l['unit']:>9.2f} {l['total']:>10.2f}  {l['description']}")
            for d in l.get("drilling", []):
                print(f"{'':16}drill: {d}")
        print(f"    subtotal {tot['subtotal']:.2f}  GST {tot['tax']:.2f}  total CAD {tot['total']:.2f}")
        ok &= not c_errs

    for path in sorted(glob.glob(os.path.join(HERE, "examples", "invalid", "*.yaml"))):
        name = os.path.relpath(path, HERE)
        expect = next((ln.split("expect_error:", 1)[1].strip() for ln in open(path) if "expect_error:" in ln), None)
        spec = load(path)
        got = [("schema", e) for e in schema_errors(spec_v, spec)]
        if not got:
            got = check_spec(spec, cat)[0]
        hit = any(expect and (k == expect or k.startswith(expect)) for k, _ in got)
        print(f"{name}: {'PASS (rejected as expected: ' + expect + ')' if hit else 'FAIL (expected ' + str(expect) + ')'}")
        for k, e in got:
            print(f"  - {k}: {e}")
        ok &= hit
    print("ALL CHECKS PASSED" if ok else "CHECKS FAILED")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
