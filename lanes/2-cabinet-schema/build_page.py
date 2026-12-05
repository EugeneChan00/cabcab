#!/usr/bin/env python3
"""Build artifact/index.html from the YAML files and the validator, so the page never drifts.

Run:  uv run --with pyyaml --with jsonschema python build_page.py
"""
import glob
import json
import os

import validate as v

HERE = os.path.dirname(os.path.abspath(__file__))


def read(p):
    with open(os.path.join(HERE, p)) as f:
        return f.read()


def main():
    schema = v.load(os.path.join(HERE, "catalog.schema.yaml"))
    cat = v.load(os.path.join(HERE, "catalog.yaml"))
    d = schema["$defs"]
    qs = []
    for group, props in [("customer", d["spec"]["properties"]["customer"]["properties"]),
                         ("spec", d["spec"]["properties"]), ("item", d["spec_item"]["properties"]),
                         ("repair", d["repair_finding"]["properties"])]:
        for f, s in props.items():
            if s.get("x-ask"):
                qs.append({"field": f, "group": group, "stage": s.get("x-stage", "intake"),
                           "order": s.get("x-order", 9), "ask": s["x-ask"], "unknown": s.get("x-if-unknown", "")})
    examples = []
    for path in sorted(glob.glob(os.path.join(HERE, "examples", "*.yaml"))):
        spec = v.load(path)
        errs, reviews, notes, lines, tot = v.check_spec(spec, cat)
        examples.append({"file": os.path.relpath(path, HERE), "spec": spec, "errors": [e for _, e in errs],
                         "reviews": reviews, "notes": notes, "lines": lines, "totals": tot,
                         "head": [ln[2:] for ln in read(os.path.relpath(path, HERE)).splitlines() if ln.startswith("# ")]})
    invalid = []
    for path in sorted(glob.glob(os.path.join(HERE, "examples", "invalid", "*.yaml"))):
        txt = read(os.path.relpath(path, HERE))
        invalid.append({"file": os.path.relpath(path, HERE),
                        "expect": txt.split("expect_error:", 1)[1].splitlines()[0].strip(),
                        "why": txt.splitlines()[1][2:]})
    files = {"catalog.yaml": read("catalog.yaml"), "catalog.schema.yaml": read("catalog.schema.yaml")}
    for e in examples:
        files[e["file"]] = read(e["file"])
    data = {"catalog": cat, "questions": qs, "examples": examples, "invalid": invalid, "files": files,
            "validation": read("validation-output.txt")}
    blob = json.dumps(data).replace("</", "<\\/")
    html = read("page.template.html").replace("/*DATA*/null", blob)
    os.makedirs(os.path.join(HERE, "artifact"), exist_ok=True)
    with open(os.path.join(HERE, "artifact", "index.html"), "w") as f:
        f.write(html)
    print("wrote artifact/index.html", len(html), "bytes")


if __name__ == "__main__":
    main()
