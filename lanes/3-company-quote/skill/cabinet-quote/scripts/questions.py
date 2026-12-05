#!/usr/bin/env python3
"""Write references/questions.md from lane 2's schema (x-ask, x-stage, x-order, x-if-unknown).

Usage: python3 questions.py [SCHEMA.yaml] > ../references/questions.md
"""
import sys
from pathlib import Path
import yaml

STAGES = ["intake", "gate", "product", "options", "delivery"]
default = Path(__file__).resolve().parents[4] / "2-cabinet-schema" / "catalog.schema.yaml"
schema = yaml.safe_load(open(sys.argv[1] if len(sys.argv) > 1 else default))
d = schema["$defs"]
rows = []

def walk(props, prefix):
    for name, p in props.items():
        if isinstance(p, dict) and "x-ask" in p:
            rows.append((p.get("x-stage", "intake" if prefix.startswith("repairs") else "?"), p.get("x-order", 99), prefix + name, p["x-ask"], p.get("x-if-unknown", "")))
        if isinstance(p, dict) and "properties" in p:
            walk(p["properties"], prefix + name + ".")

walk(d["spec"]["properties"], "")
walk(d["spec_item"]["properties"], "items[].")
walk(d["repair_finding"]["properties"], "repairs[].")
rows.sort(key=lambda r: (STAGES.index(r[0]) if r[0] in STAGES else 9, r[2].startswith("repairs"), r[1]))
print("# Questions the agent asks, in order\n")
print("Generated from lane 2's `catalog.schema.yaml` by `scripts/questions.py`. Do not edit by hand.\n")
print("Stages run in this order: intake, **gate (dimensions: can this be done?)**, product, options, delivery.")
print("Ask only the options the chosen product allows (`allowed` in catalog.yaml).\n")
stage = None
for st, _, field, ask, unk in rows:
    if st != stage:
        stage = st
        print(f"\n## {st}\n\n| Field | Ask | If the customer does not know |\n| --- | --- | --- |")
    print(f"| `{field}` | {ask} | {unk} |")
