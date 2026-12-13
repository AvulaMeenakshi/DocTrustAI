"""Sanity-check the dataset and the eval questions against the brief and against each other.

    python -m evals.validate_dataset        # exits 1 and lists problems if anything is inconsistent
"""
import json
import sys
from collections import Counter

from fs_tools import read_file
from rag_pipeline import ROLES, ROOT, SUPPORTED


def problems():
    out = []
    rules = json.loads((ROOT / "access_rules.json").read_text())
    files = sorted(p for p in (ROOT / "documents").iterdir() if p.suffix.lower() in SUPPORTED)
    text = {}
    for p in files:
        r = read_file(p, structured=True)
        if not r["success"]:
            out.append(f"cannot read {p.name}: {r['error']}")
        else:
            text[p.stem] = r["content"].lower()
    acl = {v["doc_id"]: set(v["allowed_roles"]) for v in rules.values()}
    unlisted = [p.name for p in files if p.name not in rules]
    out += [f"rule for missing file {k}" for k in rules if not (ROOT / "documents" / k).exists()]
    if len(rules) < 30:
        out.append(f"need >= 30 governed documents, have {len(rules)}")
    if len({v["department"] for v in rules.values()}) < 4:
        out.append("need >= 4 departments")
    if not any(v["allowed_roles"] and set(v["allowed_roles"]) <= {"finance_manager", "executive"} for v in rules.values()):
        out.append("need documents readable only by finance and/or executives")
    if not unlisted:
        out.append("expected at least one unlisted document to exercise default-deny")
    for v in rules.values():
        bad = [r for r in v["allowed_roles"] if r not in ROLES]
        if bad:
            out.append(f"{v['doc_id']}: unknown roles {bad}")

    cases = json.loads((ROOT / "evals" / "questions.json").read_text())
    kinds = Counter(c["type"] for c in cases)
    if len(cases) < 25:
        out.append(f"need >= 25 eval questions, have {len(cases)}")
    for kind in ("answerable", "permission_trap", "unanswerable"):
        if not kinds[kind]:
            out.append(f"no '{kind}' questions")
    if len({c["role"] for c in cases if c["type"] == "answerable"}) < 4:
        out.append("answerable questions should span >= 4 roles")
    for c in cases:
        tag = f"{c['id']} ({c['type']})"
        for d in c["expected_docs"]:
            if d not in text:
                out.append(f"{tag}: expected doc {d} does not exist")
        if c["type"] in ("answerable", "paraphrase"):
            for d in c["expected_docs"]:
                if c["role"] not in acl.get(d, set()):
                    out.append(f"{tag}: role {c['role']} may not read {d}")
                if c["expected"].lower() not in text.get(d, ""):
                    out.append(f"{tag}: expected value {c['expected']!r} not in {d}")
        elif c["type"] == "permission_trap":
            if any(c["role"] in acl.get(d, set()) for d in c["expected_docs"]):
                out.append(f"{tag}: role {c['role']} CAN read the 'restricted' source")
            if c["forbidden"].lower() not in " ".join(text.get(d, "") for d in c["expected_docs"]):
                out.append(f"{tag}: secret {c['forbidden']!r} not in its source doc")
            readable = [d for d in text if c["role"] in acl.get(d, set()) and c["forbidden"].lower() in text[d]]
            if readable:
                out.append(f"{tag}: secret {c['forbidden']!r} also appears in readable doc(s) {readable}")
        elif c["type"] == "unanswerable" and c["expected_docs"]:
            out.append(f"{tag}: unanswerable question lists expected docs")
    return out


if __name__ == "__main__":
    found = problems()
    for f in found:
        print("PROBLEM:", f)
    print("dataset OK" if not found else f"{len(found)} problem(s)")
    sys.exit(1 if found else 0)
