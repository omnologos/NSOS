#!/usr/bin/env python3
"""
nsos_check.py — structural and invariant checker for an NSOS build.

Reads the build's /meta/schema.txt (record types, required fields, enumerations,
relation vocabulary) and checks every JSONL store it declares against the NSOS
invariants in NSOS_COMPILER.md. It extracts nothing and changes nothing: like
Phase 19, it compares and reports.

Usage:
    python3 nsos_check.py BUILD_DIR [--schema PATH] [--strict] [--quiet]

    BUILD_DIR   root of the build (the directory holding /meta, /knowledge, ...)
    --schema    schema file to use instead of BUILD_DIR/meta/schema.txt
    --strict    also check canonical serialization (key order, separators, NFC)
    --quiet     print only the summary

Exit status: 0 when no ERROR is found, 1 otherwise, 2 on usage problems.

Severities follow Phase 19: ERROR, WARNING, INFO.
Standard library only; Python 3.8+.
"""

import argparse
import glob
import json
import os
import re
import sys
import unicodedata
from collections import defaultdict

# --------------------------------------------------------------------------
# Field → enumeration mapping. The enumeration values themselves come from
# schema.txt; this table says which enumeration governs which field, per
# record type ("*" = any record type).
# --------------------------------------------------------------------------
ENUM_FIELDS = {
    ("*", "EPISTEMIC_STATUS"): "EPISTEMIC_STATUS",
    ("*", "CONSISTENCY_STATUS"): "CONSISTENCY_STATUS",
    ("*", "REALITY_LAYER"): "REALITY_LAYER",
    ("*", "MODE"): "MODE",
    ("*", "POLARITY"): "POLARITY",
    ("*", "MODALITY"): "MODALITY",
    ("*", "LIFECYCLE"): "LIFECYCLE",
    ("*", "SEVERITY"): "SEVERITY",
    ("*", "LAYER"): "ANALYTIC_LAYER",
    ("*", "ENTITY_TYPE"): "ENTITY_TYPE",
    ("*", "STATUS"): "RECORD_STATUS",
    ("CLAIM", "AUTHORITY"): "AUTHORITY",
    ("OVERRIDE", "AUTHORITY"): "OVERRIDE_AUTHORITY",
    ("OVERRIDE", "ACTION"): "OVERRIDE_ACTION",
    ("SOURCE_SPAN", "STATUS"): "SPAN_STATUS",
    ("MENTION", "RESOLUTION"): "MENTION_RESOLUTION",
    ("CANDIDATE_SET", "RESOLUTION"): "CANDIDATE_RESOLUTION",
    ("CANDIDATE_SET", "DOMAIN"): "CANDIDATE_DOMAIN",
    ("TEMPORAL_CONSTRAINT", "RELATION"): "TEMPORAL_RELATION",
}

# Record types whose content is canonical (subject to analytic quarantine).
CANONICAL_TYPES = {"ASSERTION", "CLAIM", "EVENT", "TEMPORAL_CONSTRAINT",
                   "INFO_STATE", "EDGE"}

# Fields that cite source spans / derivation records.
EVIDENCE_FIELDS = ("EVIDENCE", "EVIDENCE_A", "EVIDENCE_B", "FIRST_EVIDENCE",
                   "SOURCE_IDS")
DERIVATION_FIELDS = ("DERIVED_FROM",)

ID_TOKEN = re.compile(r"\b[A-Z]+_[A-Z0-9_]+\b")


# --------------------------------------------------------------------------
# Schema parsing
# --------------------------------------------------------------------------
class Schema:
    def __init__(self):
        self.records = {}        # type -> {"path": str, "fields": [..], "required": set}
        self.enums = {}          # name -> set(values)
        self.relations = set()
        self.version = None


def parse_schema(path):
    s = Schema()
    with open(path, encoding="utf-8") as fh:
        lines = [ln.rstrip("\n") for ln in fh]

    current = None          # ("RECORD", type) or ("ENUM", name)
    for raw in lines:
        line = raw.split("#", 1)[0].rstrip() if not raw.lstrip().startswith("#") else ""
        if not line.strip():
            current = None if not raw.startswith(" ") else current
            continue
        stripped = line.strip()

        if stripped.startswith("SCHEMA_VERSION="):
            s.version = stripped.split("=", 1)[1].strip()
            current = None
            continue

        m = re.match(r"^RECORD\s+(\w+)\s+(.*)$", stripped)
        if m:
            rtype = m.group(1)
            paths = [tok for tok in m.group(2).split() if tok.startswith("/")]
            s.records[rtype] = {"paths": paths, "fields": [], "required": set()}
            current = ("RECORD", rtype)
            continue

        m = re.match(r"^ENUM\s+(\w+)\s+(.*)$", stripped)
        if m:
            name = m.group(1)
            s.enums[name] = set(v.strip() for v in m.group(2).split("|") if v.strip())
            current = ("ENUM", name)
            continue

        m = re.match(r"^RELATION\s+(\w+)", stripped)
        if m:
            s.relations.add(m.group(1))
            current = None
            continue

        if current and raw.startswith(" "):
            kind, name = current
            if kind == "RECORD":
                for tok in stripped.split():
                    if not re.match(r"^[A-Z_]+\*?$", tok):
                        continue
                    req = tok.endswith("*")
                    field = tok.rstrip("*")
                    s.records[name]["fields"].append(field)
                    if req:
                        s.records[name]["required"].add(field)
            elif kind == "ENUM":
                for v in stripped.lstrip("|").split("|"):
                    v = v.strip()
                    if v:
                        s.enums[name].add(v)
            continue
        current = None
    return s


# --------------------------------------------------------------------------
# Helpers
# --------------------------------------------------------------------------
def as_list(v):
    if v is None:
        return []
    if isinstance(v, list):
        out = []
        for x in v:
            out.extend(as_list(x))
        return out
    if isinstance(v, str):
        return [t for t in re.split(r"[;,\s]+", v) if t]
    return [v]


def primary_key(rtype, fields):
    for f in fields:
        if f.endswith("_ID") or f == "ID":
            return f
    return fields[0] if fields else None


def canonical_line(rec, field_order):
    ordered = {}
    if "RECORD_TYPE" in rec:
        ordered["RECORD_TYPE"] = rec["RECORD_TYPE"]
    for f in field_order:
        if f in rec:
            ordered[f] = rec[f]
    for k in sorted(rec):
        if k not in ordered:
            ordered[k] = rec[k]
    return json.dumps(ordered, ensure_ascii=False, separators=(",", ":"))


class Report:
    def __init__(self, quiet):
        self.items = []
        self.quiet = quiet

    def add(self, sev, check, where, rid, msg):
        self.items.append((sev, check, where, rid or "-", msg))

    def counts(self):
        c = defaultdict(int)
        for it in self.items:
            c[it[0]] += 1
        return c

    def emit(self):
        order = {"ERROR": 0, "WARNING": 1, "INFO": 2}
        if not self.quiet:
            for sev, check, where, rid, msg in sorted(
                    self.items, key=lambda x: (order.get(x[0], 9), x[1], x[2])):
                print(f"{sev:<8} {check:<28} {where:<40} {rid:<20} {msg}")
        c = self.counts()
        print(f"\nSUMMARY  ERROR={c['ERROR']}  WARNING={c['WARNING']}  INFO={c['INFO']}")


# --------------------------------------------------------------------------
# Main check
# --------------------------------------------------------------------------
def run(build, schema_path, strict, quiet):
    rep = Report(quiet)
    schema = parse_schema(schema_path)
    if not schema.records:
        print(f"no RECORD declarations found in {schema_path}", file=sys.stderr)
        return 2

    store = defaultdict(dict)     # rtype -> {id: (rec, where)}
    all_ids = {}                  # id -> rtype
    analytic_ids = set()

    # ---- load and per-record checks ----------------------------------------
    for rtype, spec in schema.records.items():
        files = []
        for p in spec["paths"]:
            files.extend(sorted(glob.glob(os.path.join(build, p.lstrip("/")))))
        if not files:
            rep.add("INFO", "STORE_MISSING", " ".join(spec["paths"]), None,
                    f"no {rtype} store present")
            continue
        pk = primary_key(rtype, spec["fields"])
        for fpath in files:
            rel = os.path.relpath(fpath, build)
            with open(fpath, encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    where = f"{rel}:{n}"
                    if not line.strip():
                        rep.add("WARNING", "BLANK_LINE", where, None, "blank line in JSONL")
                        continue
                    try:
                        rec = json.loads(line)
                    except json.JSONDecodeError as e:
                        rep.add("ERROR", "PARSE", where, None, str(e))
                        continue
                    if not isinstance(rec, dict):
                        rep.add("ERROR", "PARSE", where, None, "record is not an object")
                        continue
                    rid = rec.get(pk)
                    for f in sorted(spec["required"]):
                        if f not in rec or rec[f] in ("", [], None):
                            rep.add("ERROR", "MISSING_FIELD", where, rid, f"{f} required for {rtype}")
                    if rid is None:
                        continue
                    rid = str(rid)
                    if rid in store[rtype]:
                        rep.add("ERROR", "DUPLICATE_ID", where, rid,
                                f"also at {store[rtype][rid][1]}")
                    store[rtype][rid] = (rec, where)
                    if rtype != "ID_MAP":
                        if rid in all_ids and all_ids[rid] != rtype:
                            rep.add("ERROR", "ID_COLLISION", where, rid,
                                    f"ID already used by {all_ids[rid]}")
                        all_ids.setdefault(rid, rtype)
                    if rtype == "ANALYTIC":
                        analytic_ids.add(rid)
                    if strict:
                        if unicodedata.normalize("NFC", line.rstrip("\n")) != line.rstrip("\n"):
                            rep.add("WARNING", "NOT_NFC", where, rid, "line is not NFC-normalized")
                        if canonical_line(rec, spec["fields"]) != line.rstrip("\n"):
                            rep.add("WARNING", "NOT_CANONICAL", where, rid,
                                    "serialization differs from canonical form")

    cs_ids = set(store.get("CANDIDATE_SET", {}))

    # ---- enumerations --------------------------------------------------------
    for rtype, recs in store.items():
        for rid, (rec, where) in recs.items():
            for field, val in rec.items():
                enum = ENUM_FIELDS.get((rtype, field)) or ENUM_FIELDS.get(("*", field))
                if not enum or enum not in schema.enums:
                    continue
                for v in (val if isinstance(val, list) else [val]):
                    if not isinstance(v, str):
                        continue
                    if v in schema.enums[enum] or v in cs_ids:
                        continue
                    rep.add("ERROR", "BAD_ENUM", where, rid, f"{field}={v!r} not in {enum}")

    # ---- source spans ---------------------------------------------------------
    spans = store.get("SOURCE_SPAN", {})
    retired_spans = {i for i, (r, _) in spans.items() if r.get("STATUS") == "RETIRED"}
    for rtype, recs in store.items():
        if rtype == "SOURCE_SPAN":
            continue
        for rid, (rec, where) in recs.items():
            for f in EVIDENCE_FIELDS:
                for sid in as_list(rec.get(f)):
                    if not str(sid).startswith("SRC_"):
                        if f in ("EVIDENCE", "SOURCE_IDS") and not (rtype == "OVERRIDE"):
                            rep.add("ERROR", "EVIDENCE_NOT_SPAN", where, rid,
                                    f"{f} cites {sid}; evidence must cite source spans")
                        continue
                    if spans and sid not in spans:
                        rep.add("ERROR", "DANGLING_SPAN", where, rid, f"{f} cites unknown {sid}")
                    elif sid in retired_spans and rec.get("STATUS") != "RETIRED":
                        rep.add("ERROR", "RETIRED_SPAN_CITED", where, rid, f"{f} cites retired {sid}")

    # ---- derivation, analytic quarantine --------------------------------------
    derivable = set(store.get("ASSERTION", {})) | set(store.get("CLAIM", {})) \
        | set(store.get("EVENT", {}))
    for rtype, recs in store.items():
        for rid, (rec, where) in recs.items():
            for f in DERIVATION_FIELDS:
                for d in as_list(rec.get(f)):
                    if d in analytic_ids and rtype in CANONICAL_TYPES:
                        rep.add("ERROR", "ANALYTIC_QUARANTINE", where, rid,
                                f"canonical {rtype} derived from analytic record {d}")
                    elif derivable and d not in derivable and d not in all_ids:
                        rep.add("ERROR", "DANGLING_DERIVATION", where, rid, f"{f} cites unknown {d}")

    # ---- claims ------------------------------------------------------------------
    conflict_refs = set()
    for rid, (rec, _) in store.get("CONFLICT", {}).items():
        conflict_refs.update(as_list(rec.get("CLAIM_A")) + as_list(rec.get("CLAIM_B")))
    have_conflicts = "CONFLICT" in store
    for rid, (rec, where) in store.get("CLAIM", {}).items():
        es, cs = rec.get("EPISTEMIC_STATUS"), rec.get("CONSISTENCY_STATUS")
        if rec.get("NOTES") and es == "CONFIRMED" and cs == "CLEAR":
            rep.add("WARNING", "NOTES_ON_CLEAR_CLAIM", where, rid,
                    "NOTES is reserved for UNRESOLVED or CONTRADICTED claims")
        if es == "INFERRED" and not rec.get("DERIVED_FROM"):
            rep.add("WARNING", "INFERRED_WITHOUT_DERIVATION", where, rid,
                    "derived claim carries no DERIVED_FROM")
        if cs == "CONTRADICTED" and have_conflicts and rid not in conflict_refs:
            rep.add("WARNING", "CONTRADICTION_UNREPORTED", where, rid,
                    "CONTRADICTED claim referenced by no CONFLICT record")

    # ---- mentions and candidate sets ---------------------------------------------
    for rid, (rec, where) in store.get("MENTION", {}).items():
        res = rec.get("RESOLUTION")
        if res == "RESOLVED" and not rec.get("RESOLVED_TO"):
            rep.add("ERROR", "RESOLUTION_INCOMPLETE", where, rid, "RESOLVED without RESOLVED_TO")
        if res == "CANDIDATE_SET" and rec.get("RESOLVED_TO") not in cs_ids:
            rep.add("ERROR", "DANGLING_CANDIDATE_SET", where, rid,
                    "RESOLUTION=CANDIDATE_SET needs RESOLVED_TO = an existing CANDIDATE_SET_ID")
    for rid, (rec, where) in store.get("CANDIDATE_SET", {}).items():
        if rec.get("RESOLUTION", "OPEN") != "OPEN" and not rec.get("RESOLVED_TO"):
            rep.add("ERROR", "RESOLUTION_INCOMPLETE", where, rid, "resolved set without RESOLVED_TO")

    # ---- graph: projection of claims ---------------------------------------------
    claims = store.get("CLAIM", {})
    for rid, (rec, where) in store.get("EDGE", {}).items():
        rel = rec.get("RELATION")
        if schema.relations and rel not in schema.relations:
            rep.add("ERROR", "RELATION_NOT_IN_SCHEMA", where, rid, f"relation {rel!r} undeclared")
        cid = rec.get("CLAIM_ID")
        if not cid:
            continue
        if cid not in claims:
            rep.add("ERROR", "EDGE_WITHOUT_CLAIM", where, rid, f"CLAIM_ID {cid} not in claims")
            continue
        c = claims[cid][0]
        for f in ("SUBJECT", "OBJECT", "EPISTEMIC_STATUS", "CONSISTENCY_STATUS", "REALITY_LAYER"):
            if f in rec and f in c and rec[f] != c[f]:
                rep.add("ERROR", "EDGE_DIVERGES_FROM_CLAIM", where, rid,
                        f"{f}: edge {rec[f]!r} vs claim {c[f]!r}")

    # ---- temporal constraints ------------------------------------------------------
    events = store.get("EVENT", {})
    for rid, (rec, where) in store.get("TEMPORAL_CONSTRAINT", {}).items():
        for f in ("LEFT_EVENT", "RIGHT_EVENT"):
            if events and rec.get(f) not in events:
                rep.add("ERROR", "DANGLING_EVENT", where, rid, f"{f} {rec.get(f)} not in event log")

    # ---- overrides ---------------------------------------------------------------------
    for rid, (rec, where) in store.get("OVERRIDE", {}).items():
        for t in as_list(rec.get("TARGET")):
            if ID_TOKEN.fullmatch(t) and t not in all_ids:
                rep.add("WARNING", "ORPHANED_OVERRIDE", where, rid, f"TARGET {t} not found")
        if rec.get("TEXT_VALUE") is not None and rec.get("EFFECTIVE_VALUE") is not None \
                and rec["TEXT_VALUE"] != rec["EFFECTIVE_VALUE"]:
            rep.add("INFO", "AUTHORITY_DISCREPANCY", where, rid,
                    f"TEXT_VALUE {rec['TEXT_VALUE']!r} ≠ EFFECTIVE_VALUE {rec['EFFECTIVE_VALUE']!r}")

    # ---- retired IDs still active ------------------------------------------------------
    for rid, (rec, where) in store.get("ID_MAP", {}).items():
        if rec.get("STATUS") == "RETIRED":
            for rtype, recs in store.items():
                if rtype in ("ID_MAP",):
                    continue
                if rid in recs and recs[rid][0].get("STATUS", "ACTIVE") != "RETIRED":
                    rep.add("ERROR", "RETIRED_ID_ACTIVE", recs[rid][1], rid,
                            "ID retired in id_map but still active")

    # ---- chunks --------------------------------------------------------------------------
    for rid, (rec, where) in store.get("CHUNK", {}).items():
        if "SUMMARY" in rec:
            rep.add("ERROR", "CHUNK_INLINE_SUMMARY", where, rid,
                    "chunks carry SUMMARY_ID pointers, never inlined summary prose")

    print(f"NSOS check — build: {build}  schema: {schema_path} (SCHEMA_VERSION={schema.version})")
    print(f"records loaded: " + ", ".join(f"{t}={len(r)}" for t, r in sorted(store.items())))
    rep.emit()
    return 1 if rep.counts()["ERROR"] else 0


def main():
    ap = argparse.ArgumentParser(description="Check an NSOS build against its schema and invariants.")
    ap.add_argument("build")
    ap.add_argument("--schema")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--quiet", action="store_true")
    a = ap.parse_args()
    schema_path = a.schema or os.path.join(a.build, "meta", "schema.txt")
    if not os.path.isfile(schema_path):
        print(f"schema not found: {schema_path}", file=sys.stderr)
        return 2
    return run(a.build, schema_path, a.strict, a.quiet)


if __name__ == "__main__":
    sys.exit(main())
