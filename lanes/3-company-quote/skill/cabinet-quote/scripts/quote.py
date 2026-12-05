#!/usr/bin/env python3
"""Price a filled-in customer spec against the catalog and render the quote.

Usage:
  python3 quote.py SPEC.yaml [--catalog CATALOG.yaml] [--company COMPANY.yaml]
                   [--quote-id Q-2026-0001] [--date 2026-12-05]
                   [--html OUT.html] [--json OUT.json]

Reads lane 2's spec shape ($defs/spec in catalog.schema.yaml) and catalog.yaml.
Prints a JSON result to stdout (or --json). Writes the quote page with --html.

Exit codes:
  0  quote ready to send
  1  quote priced but held for owner review (owner_review constraints,
     sizes off the catalog, unknowns, repairs from photos)
  2  blocked: an answer must change before a quote can be priced
     (dimension fails the feasibility gate, option not allowed, block constraint)
"""

import argparse
import datetime as dt
import html
import json
import math
import sys
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parent
REF = HERE.parent / "references"

# Lane 3 SKUs for lines the catalog prices as options of an order
# (countertop run, delivery, installation, stacking kit). See pricing-rules.md.
COUNTERTOP_SKU = {"white_laminate": "CT-WLAM", "white_quartz": "CT-WQTZ"}
STACK_SKU = "HW-STACK"
DELIVERY_SKU = "SVC-DELV"
INSTALL_SKU = "SVC-INST"

CHANNEL_LABEL = {"sms": "SMS", "imessage": "iMessage", "whatsapp": "WhatsApp", "email": "Email",
                 "phone": "Phone", "web_chat": "Web chat", "instagram": "Instagram"}
REQUIRED_ITEM_FIELDS = ["family", "sku", "width", "height", "depth", "quantity", "material", "finish_colour",
                        "door_style", "handle", "key_lock", "countertop", "stack_count"]
PERCENT_FIELDS = ["material", "finish_colour", "door_style"]
CABINET_OPTION_FIELDS = ["material", "finish_colour", "door_style", "handle", "key_lock"]


def money(x):
    return round(x + 1e-9, 2)


def load(path):
    with open(path) as f:
        return yaml.safe_load(f)


def option_value(catalog, field, value_id):
    opt = catalog["options"].get(field)
    if not opt or "values" not in opt:
        return None
    for v in opt["values"]:
        if v["id"] == value_id:
            return v
    return None


# ---------------------------------------------------------------- feasibility
def gate_dimension(name, wanted, rng, policy):
    """Return (built_size, filler, issue or None). Units: catalog unit (in)."""
    lo, hi, inc = rng["min"], rng["max"], rng["increment"]
    tol = policy.get("measure_tolerance", 0)
    max_filler = policy.get("max_filler", 0)
    if wanted < lo - tol:
        return None, 0, ("block", f"{name} {fmt_in(wanted)} in is below the smallest size we build ({lo} in).")
    if inc == 0:
        if abs(wanted - lo) <= tol:
            return lo, 0, None
        if wanted > lo and name == "width":
            gap = wanted - lo
            if gap <= max_filler:
                return lo, gap, None
        if wanted > lo and name != "width":
            # fixed height/depth: the cabinet is smaller than the space, which fits
            return lo, 0, None
        return None, 0, ("block", f"{name} is fixed at {lo} in for this cabinet; {fmt_in(wanted)} in does not fit.")
    if name != "width" and wanted > hi:
        return hi, 0, None  # the tallest/deepest box we build still fits the space
    if wanted > hi + max_filler:
        return None, 0, ("owner_review", f"{name} {fmt_in(wanted)} in is larger than we build ({hi} in max). Owner to review a custom size or a two-cabinet split.")
    built = min(hi, lo + math.floor((wanted - lo + tol) / inc) * inc)
    gap = round(wanted - built, 3)
    if gap <= tol:
        return built, 0, None
    if name == "width":
        if gap <= max_filler:
            return built, gap, None
        return None, 0, ("block", f"width {fmt_in(wanted)} in leaves a {gap} in gap after the nearest size ({built} in), more than the {max_filler} in filler we allow.")
    # height/depth: a smaller box in a bigger space still fits
    return built, 0, None


# ---------------------------------------------------------------- constraints
def cond_matches(cond, ctx):
    val = ctx.get(cond["field"])
    if "equals" in cond and val != cond["equals"]:
        return False
    if "in" in cond and val not in cond["in"]:
        return False
    if "not_in" in cond and val in cond["not_in"]:
        return False
    if "gte" in cond and not (val is not None and val >= cond["gte"]):
        return False
    if "lte" in cond and not (val is not None and val <= cond["lte"]):
        return False
    if "lte_ref" in cond:
        ref = ctx.get(cond["lte_ref"])
        if val is None or ref is None or val > ref:
            return False
    return True


def check_constraints(catalog, ctx):
    hits = []
    for c in catalog.get("constraints", []):
        if all(cond_matches(x, ctx) for x in c["if"]):
            then = c.get("then")
            if not then or not all(cond_matches(x, ctx) for x in then):
                hits.append((c["severity"], c["message"], c["id"]))
    return hits


# ---------------------------------------------------------------- pricing
def price_spec(catalog, spec, company=None):
    products = {p["sku"]: p for p in catalog["products"]}
    services = {s["sku"]: s for s in catalog.get("services", [])}
    policy = catalog.get("feasibility", {})
    installation = spec.get("installation")
    lines, issues, cabinet_count = [], [], 0
    company = company or {}
    affixed_skus = set(company.get("affixed_when_installed", []))
    loose_count = 0  # cabinets that stay goods (PST-taxable) rather than becoming part of the building
    lineno = 0

    def issue(sev, msg, where):
        issues.append({"severity": sev, "where": where, "message": msg})

    inst = option_value(catalog, "installation", installation)
    if inst is None:
        issue("block", f"installation '{installation}' is not a catalog value.", "installation")

    for i, item in enumerate(spec.get("items", []), start=1):
        where = f"item {i} ({item.get('sku')})"
        missing = [f for f in REQUIRED_ITEM_FIELDS if f not in item]
        if missing:
            issue("block", f"missing {', '.join(missing)}: ask the customer before pricing.", where)
            continue
        p = products.get(item.get("sku"))
        if p is None:
            issue("block", f"SKU {item.get('sku')} is not in the catalog.", where)
            continue
        if item.get("family") != p["family"]:
            issue("block", f"family '{item.get('family')}' does not match {p['sku']} ({p['family']}).", where)
        if installation not in p["allowed"].get("installation", [installation]):
            issue("block", f"installation '{installation}' is not offered for {p['sku']}.", where)

        # feasibility gate: dimensions first
        built, fillers, ok = {}, {}, True
        for dim in ("width", "height", "depth"):
            size, gap, prob = gate_dimension(dim, float(item[dim]), p["dimensions"][dim], policy)
            if prob:
                issue(prob[0], prob[1], where)
                ok = False
            built[dim], fillers[dim] = size, gap
        if not ok:
            continue

        # allowed options
        for field in CABINET_OPTION_FIELDS + ["countertop"]:
            allowed = p["allowed"].get(field)
            if allowed is not None and item[field] not in allowed:
                issue("block", f"{field} '{item[field]}' is not available on {p['sku']} (choose from {', '.join(allowed)}).", where)
                ok = False

        ctx = dict(item)
        ctx["installation"] = installation
        ctx.update({f"product.{k}": v for k, v in p.items() if not isinstance(v, (dict, list))})
        for sev, msg, cid in check_constraints(catalog, ctx):
            issue(sev, msg, where)
            if sev == "block":
                ok = False
        if not ok:
            continue

        # sized price
        sized = p["base_price"]
        for dim in ("width", "height", "depth"):
            rng = p["dimensions"][dim]
            if rng["increment"]:
                sized += round((built[dim] - rng["min"]) / rng["increment"]) * rng["price_per_step"]
        pct = sum(option_value(catalog, f, item[f])["price"]["amount"]
                  for f in PERCENT_FIELDS
                  if option_value(catalog, f, item[f])["price"]["type"] == "percent")
        unit = sized * (1 + pct / 100)
        for f in CABINET_OPTION_FIELDS:
            pr = option_value(catalog, f, item[f])["price"]
            if pr["type"] == "per_front":
                unit += pr["amount"] * p["fronts"]
            elif pr["type"] == "flat":
                unit += pr["amount"]
        unit = money(unit)

        stack = int(item.get("stack_count", 1))
        qty = int(item["quantity"]) * stack
        cabinet_count += qty
        # BC rule: supplied AND installed into the building -> real property, the shop pays PST on
        # its materials and the customer is not charged PST. Freestanding or supply-only -> goods, PST charged.
        affixed = installation == "delivery_install" and p["sku"] in affixed_skus
        if not affixed:
            loose_count += qty
        labels = [option_value(catalog, f, item[f])["label"] for f in CABINET_OPTION_FIELDS
                  if not (f == "key_lock" and item[f] == "none")]
        size_txt = f'{fmt_in(built["width"])} W x {fmt_in(built["height"])} H x {fmt_in(built["depth"])} D in'
        detail = [size_txt] + labels
        if fillers["width"]:
            detail.append(f'{fmt_in(fillers["width"])} in filler strip to close the {fmt_in(item["width"])} in opening')
        if stack > 1:
            detail.append(f"{item['quantity']} x stacked {stack} high")
        if item.get("line_note"):
            detail.append(item["line_note"])
        lineno += 1
        lines.append({"line": lineno, "sku": p["sku"], "description": p["name"], "detail": detail,
                      "quantity": qty, "unit": "ea", "unit_price": unit, "total": money(unit * qty),
                      "pst": not affixed})

        if stack > 1:
            joints = int(item["quantity"]) * (stack - 1)
            amt = catalog["options"]["stack_count"]["price"]["amount"]
            lineno += 1
            lines.append({"line": lineno, "sku": catalog["options"]["stack_count"].get("sku", STACK_SKU), "description": "Stacking kit (connectors and anti-tip bracket)",
                          "detail": [f"for {p['sku']}"], "quantity": joints, "unit": "ea",
                          "unit_price": money(amt), "total": money(amt * joints), "pst": not affixed})

        ct = item.get("countertop", "none")
        if ct != "none":
            pr = option_value(catalog, "countertop", ct)
            feet = money(float(item["width"]) / 12 * int(item["quantity"]))
            lineno += 1
            lines.append({"line": lineno, "sku": pr.get("sku") or COUNTERTOP_SKU.get(ct, "CT-" + ct[:4].upper()),
                          "description": pr["label"].split(" (")[0],
                          "detail": [f"cut to {fmt_in(item['width'])} in x {int(item['quantity'])} for {p['sku']}"],
                          "quantity": feet, "unit": "lin ft", "unit_price": money(pr["price"]["amount"]),
                          "total": money(pr["price"]["amount"] * feet), "pst": not affixed})

    # repairs from photos
    for r in spec.get("repairs", []) or []:
        sku = r.get("service_sku")
        if r.get("condition") == "not_checked":
            issue("owner_review", f"{r['component']} not checked from the photo; owner checks on the call-out.", "repairs")
        if r.get("action") == "replace_cabinet":
            issue("owner_review", f"{r['component']}: recommend replacing the cabinet; owner confirms.", "repairs")
            continue
        if r.get("action") not in ("repair", "replace_part"):
            continue
        if not sku:
            issue("block", f"repair of {r['component']} needs a service_sku.", "repairs")
            continue
        s = services.get(sku)
        if not s:
            issue("block", f"service SKU {sku} is not in the catalog.", "repairs")
            continue
        q = int(r.get("quantity", 1))
        lineno += 1
        lines.append({"line": lineno, "sku": sku, "description": s["name"],
                      "detail": [f"{r['component']}: {r['condition']}"] + ([r["note"]] if r.get("note") else []),
                      "quantity": q, "unit": "ea", "unit_price": money(s["price"]["amount"]),
                      "total": money(s["price"]["amount"] * q), "pst": True})
    co = services.get(catalog.get("repair_policy", {}).get("call_out_sku"))
    if co and spec.get("job_type") == "repair" and any(l["sku"] in services for l in lines):
        lineno += 1
        lines.append({"line": lineno, "sku": co["sku"], "description": co["name"], "detail": ["once per repair visit"],
                      "quantity": 1, "unit": "visit", "unit_price": money(co["price"]["amount"]),
                      "total": money(co["price"]["amount"]), "pst": True})
    if spec.get("repairs"):
        issue("owner_review", "Repair findings come from photos; the owner confirms them before the quote is sent.", "repairs")

    # delivery / installation
    if inst:
        pr = inst["price"]
        if pr["type"] == "per_order" and pr["amount"]:
            lineno += 1
            lines.append({"line": lineno, "sku": inst.get("sku", DELIVERY_SKU), "description": inst["label"], "detail": [company.get("service_area", "local area")],
                          "quantity": 1, "unit": "order", "unit_price": money(pr["amount"]), "total": money(pr["amount"]),
                          "pst": False})
        elif pr["type"] == "flat" and cabinet_count:
            lineno += 1
            lines.append({"line": lineno, "sku": inst.get("sku", INSTALL_SKU), "description": inst["label"],
                          "detail": ["level, fasten to wall and adjust doors; includes delivery"],
                          "quantity": cabinet_count, "unit": "cabinet", "unit_price": money(pr["amount"]),
                          "total": money(pr["amount"] * cabinet_count),
                          "pst_amount": money(pr["amount"] * loose_count)})

    for u in spec.get("unknowns", []) or []:
        issue("owner_review", f"Customer did not know '{u}'; the product default was used.", "unknowns")
    if spec.get("dimension_source") in (None, "photo_estimate", "phone_ar"):
        issue("owner_review" if spec.get("dimension_source") == "photo_estimate" else "note",
              f"Sizes came from '{spec.get('dimension_source', 'unknown')}'; quote is subject to site measure.", "dimension_source")
    return lines, issues


def fmt_in(x):
    x = float(x)
    return str(int(x)) if x == int(x) else f"{x:g}"


def pst_base(l):
    if "pst_amount" in l:
        return l["pst_amount"]
    return l["total"] if l.get("pst") else 0


def totals(lines, company):
    sub = money(sum(l["total"] for l in lines))
    taxes = []
    for t in company["taxes"]:
        base = sub if t["base"] == "all" else money(sum(pst_base(l) for l in lines))
        taxes.append({"name": t["name"], "rate": t["rate"], "base": base, "amount": money(base * t["rate"])})
    total = money(sub + sum(t["amount"] for t in taxes))
    pay = company["payment"]
    dep = money(total * pay["deposit_percent"] / 100)
    prog = money(total * pay["progress_percent"] / 100)
    hold = money(total - dep - prog)
    return {"subtotal": sub, "taxes": taxes, "total": total, "deposit": dep, "progress": prog, "holdback": hold}


# ---------------------------------------------------------------- render
CSS = """
.lq{--ink:#1d2321;--muted:#5c6763;--line:#d9dfdb;--accent:#2f5d50;--accent-soft:#e8f0ec;--paper:#fff;
 font:13px/1.45 "Helvetica Neue",Arial,sans-serif;color:var(--ink);background:var(--paper);
 max-width:8.5in;margin:0 auto;padding:.55in .6in;box-sizing:border-box;position:relative}
.lq *{box-sizing:border-box}
.lq .sample{position:absolute;top:.2in;right:.6in;font:700 10px/1 Arial,sans-serif;letter-spacing:.14em;
 color:#9a3b1e;border:1.5px solid #9a3b1e;padding:4px 8px;border-radius:3px}
.lq header{display:flex;justify-content:space-between;align-items:flex-end;border-bottom:3px solid var(--accent);padding-bottom:14px;margin-top:10px}
.lq .brand{display:flex;gap:12px;align-items:center}
.lq .mark{width:38px;height:38px}
.lq .name{font:700 22px/1.1 Georgia,"Times New Roman",serif;letter-spacing:.01em}
.lq .tag{color:var(--muted);font-size:11.5px}
.lq .co{text-align:right;color:var(--muted);font-size:11.5px;line-height:1.5}
.lq h1{font:700 15px/1 Arial,sans-serif;letter-spacing:.18em;color:var(--accent);margin:22px 0 12px}
.lq .meta{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin-bottom:18px}
.lq .box{border:1px solid var(--line);border-radius:4px;padding:10px 12px}
.lq .box b{display:block;font-size:10.5px;letter-spacing:.1em;color:var(--muted);text-transform:uppercase;margin-bottom:4px}
.lq .kv{display:grid;grid-template-columns:auto 1fr;gap:2px 12px}
.lq .kv span:nth-child(odd){color:var(--muted)}
.lq table{width:100%;border-collapse:collapse;margin-top:4px}
.lq th{font-size:10.5px;letter-spacing:.08em;text-transform:uppercase;text-align:left;color:var(--muted);
 border-bottom:1.5px solid var(--ink);padding:6px 6px}
.lq td{border-bottom:1px solid var(--line);padding:7px 6px;vertical-align:top}
.lq td.n,.lq th.n{text-align:right;white-space:nowrap;font-variant-numeric:tabular-nums}
.lq td.sku{font-family:Menlo,Consolas,monospace;font-size:11.5px;white-space:nowrap}
.lq .d{color:var(--muted);font-size:11.5px}
.lq tr{page-break-inside:avoid}
.lq .sum{display:flex;justify-content:space-between;gap:24px;margin-top:14px;break-inside:avoid;page-break-inside:avoid}
.lq .sum .pay{flex:1}
.lq .tot{min-width:2.9in}
.lq .tot div{display:flex;justify-content:space-between;padding:4px 6px;font-variant-numeric:tabular-nums}
.lq .tot .grand{border-top:1.5px solid var(--ink);font-weight:700;font-size:15px;background:var(--accent-soft);margin-top:4px;padding:8px 6px}
.lq .p{font-size:9.5px;font-weight:700;color:var(--accent);border:1px solid var(--accent);border-radius:2px;padding:0 3px;margin-left:4px;vertical-align:1px}
.lq .flag{border-left:3px solid #b7791f;background:#fdf6e7;padding:8px 12px;margin:14px 0;font-size:12px}
.lq h2{font:700 11px/1 Arial,sans-serif;letter-spacing:.12em;text-transform:uppercase;color:var(--accent);margin:20px 0 8px}
.lq ol{margin:0;padding-left:18px}.lq li{margin:3px 0;font-size:11.5px}
.lq .sign{display:grid;grid-template-columns:1fr 1fr 1fr;gap:20px;margin-top:22px;page-break-inside:avoid}
.lq .sign div{border-top:1px solid var(--ink);padding-top:4px;font-size:11px;color:var(--muted)}
.lq footer{margin-top:20px;font-size:10.5px;color:var(--muted);text-align:center}
"""

MARK_SVG = ('<svg class="mark" viewBox="0 0 40 40" aria-hidden="true"><rect x="1" y="1" width="38" height="38" rx="4" '
            'fill="#2f5d50"/><path d="M20 7 L30 22 H24 L31 32 H9 L16 22 H10 Z" fill="#e8f0ec"/>'
            '<rect x="18.5" y="32" width="3" height="4" fill="#e8f0ec"/></svg>')


def cad(x):
    return f"${x:,.2f}"


def render_html(spec, catalog, company, lines, issues, tot, quote_id, date, standalone=True):
    e = html.escape
    valid = catalog.get("quote_valid_days", 30)
    lead = catalog.get("lead_time_weeks", {"standard": 3, "custom": 5})
    expires = (dt.date.fromisoformat(date) + dt.timedelta(days=valid)).isoformat()
    pay = company["payment"]
    fmt = dict(deposit_percent=pay["deposit_percent"], progress_percent=pay["progress_percent"],
               holdback_percent=pay["holdback_percent"], lead_standard=lead["standard"],
               lead_custom=lead["custom"], valid_days=valid)
    held = [i for i in issues if i["severity"] in ("owner_review", "block")]
    cust = spec["customer"]
    rows = "\n".join(
        f'<tr><td>{l["line"]}</td><td class="sku">{e(l["sku"])}</td><td><div>{e(l["description"])}'
        f'{" <span class=p>PST</span>" if l.get("pst") or l.get("pst_amount") else ""}</div>'
        f'<div class="d">{e("; ".join(str(x) for x in l["detail"]))}</div></td>'
        f'<td class="n">{l["quantity"]:g} {e(l["unit"])}</td><td class="n">{cad(l["unit_price"])}</td>'
        f'<td class="n">{cad(l["total"])}</td></tr>' for l in lines)
    notes = "".join(f"<li>{e(i['message'])}</li>" for i in issues if i["severity"] == "note")
    flag = ""
    if held:
        flag = ('<div class="flag"><b>Held for owner review before sending:</b><ul>'
                + "".join(f"<li>{e(i['where'])}: {e(i['message'])}</li>" for i in held) + "</ul></div>")
    tax_rows = "".join(
        f"<div><span>{e(t['name'])} {t['rate']*100:g}%" + ("" if t["base"] == tot["subtotal"] else f" on {cad(t['base'])}")
        + f"</span><span>{cad(t['amount'])}</span></div>" for t in tot["taxes"])
    terms = "".join(f"<li>{e(t.format(**fmt))}</li>" for t in company["terms"])
    body = f"""<div class="lq">
<div class="sample">SAMPLE QUOTE · FICTIONAL COMPANY</div>
<header><div class="brand">{MARK_SVG}<div><div class="name">{e(company['name'])}</div>
<div class="tag">{e(company['tagline'])}</div></div></div>
<div class="co">{e(company['address'])}<br>{e(company['phone'])} · {e(company['email'])}<br>GST {e(company['gst_number'])}</div></header>
<h1>QUOTE</h1>
<div class="meta"><div class="box"><b>Prepared for</b><div class="kv">
<span>Customer</span><span>{e(cust['name'])}</span>
<span>Contact</span><span>{e(cust.get('contact', '—'))}</span>
<span>Postal code</span><span>{e(cust.get('postal_code', '—'))}</span>
<span>Received via</span><span>{e(CHANNEL_LABEL.get(cust['channel'], cust['channel']))}</span></div></div>
<div class="box"><b>Quote</b><div class="kv">
<span>Quote no.</span><span>{e(quote_id)}</span>
<span>Date</span><span>{e(date)}</span>
<span>Valid until</span><span>{e(expires)}</span>
<span>Job</span><span>{e(spec['job_type'])} · sizes from {e(str(spec.get('dimension_source', 'customer')).replace('_', ' '))}</span></div></div></div>
{('<p class="d">' + e(spec['notes']) + '</p>') if spec.get('notes') else ''}
<table><thead><tr><th>#</th><th>SKU</th><th>Description</th><th class="n">Qty</th><th class="n">Unit price</th><th class="n">Total</th></tr></thead>
<tbody>{rows}</tbody></table>
{flag}
<div class="sum"><div class="pay"><h2>Payment schedule</h2><div class="kv">
<span>Deposit on acceptance ({pay['deposit_percent']}%)</span><span>{cad(tot['deposit'])}</span>
<span>On delivery / install ({pay['progress_percent']}%)</span><span>{cad(tot['progress'])}</span>
<span>Holdback on completion ({pay['holdback_percent']}%)</span><span>{cad(tot['holdback'])}</span></div>
{('<h2>Notes</h2><ol>' + notes + '</ol>') if notes else ''}</div>
<div class="tot"><div><span>Subtotal</span><span>{cad(tot['subtotal'])}</span></div>
{tax_rows}
<div class="grand"><span>Total (CAD)</span><span>{cad(tot['total'])}</span></div></div></div>
<h2>Terms</h2><ol>{terms}</ol>
<div class="sign"><div>Accepted by (customer)</div><div>Date</div><div>For {e(company['name'])}</div></div>
<footer>Sample quote for a fictional company, produced by {e(company['agent_name'])} for a hackathon demo. Prices are illustrative estimates.</footer>
</div>"""
    if not standalone:
        return f"<style>{CSS}</style>{body}"
    return f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Quote {e(quote_id)} · {e(company['name'])} (sample)</title>
<style>@page{{size:letter;margin:.45in 0}}@media print{{.lq{{padding:.15in .6in}}.lq .sample{{top:0}}}}html,body{{margin:0;background:#fff}}{CSS}</style></head>
<body>{body}</body></html>"""


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("spec")
    ap.add_argument("--catalog", default=str(REF / "catalog.yaml"))
    ap.add_argument("--company", default=str(REF / "company.yaml"))
    ap.add_argument("--quote-id", default="Q-DRAFT")
    ap.add_argument("--date", default=dt.date.today().isoformat())
    ap.add_argument("--html")
    ap.add_argument("--fragment", help="also write an embeddable HTML fragment (style + body) here")
    ap.add_argument("--json")
    a = ap.parse_args(argv)

    catalog, spec, company = load(a.catalog), load(a.spec), load(a.company)
    lines, issues = price_spec(catalog, spec, company)
    blocked = any(i["severity"] == "block" for i in issues)
    held = any(i["severity"] == "owner_review" for i in issues)
    status = "blocked" if blocked else ("owner_review" if held else "ready")
    if "taxes" not in company and "tax" in catalog:  # company.yaml (Vancouver: GST + PST) wins over the catalog's
        company["taxes"] = [{"name": catalog["tax"]["name"], "rate": catalog["tax"]["percent"] / 100, "base": "all"}]
    tot = totals(lines, company)
    result = {"quote_id": a.quote_id, "date": a.date, "status": status, "issues": issues,
              "lines": lines, "totals": tot, "currency": catalog.get("currency", "CAD"),
              "prices_are": catalog.get("prices_are", "estimated")}
    out = json.dumps(result, indent=2)
    if a.json:
        Path(a.json).write_text(out + "\n")
    else:
        print(out)
    if not blocked and a.html:
        Path(a.html).write_text(render_html(spec, catalog, company, lines, issues, tot, a.quote_id, a.date))
    if not blocked and a.fragment:
        Path(a.fragment).write_text(render_html(spec, catalog, company, lines, issues, tot, a.quote_id, a.date, standalone=False))
    return 2 if blocked else (1 if held else 0)


if __name__ == "__main__":
    sys.exit(main())
