#!/usr/bin/env python3
"""Validate machine-readable inventories and generated docs consistency."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
INV = ROOT / "inventory"
DOCS = ROOT / "docs"
ENGINE_VERSION = "2026.11.11"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"
VALID_CONTEXTS = {
    "rules.synced", "rules.unsynced", "gaia.synced", "gaia.unsynced",
    "ui", "menu", "intro",
}
VALID_STATUSES = {
    "VERIFIED_RUNTIME", "VERIFIED_SOURCE", "VERIFIED_TEST", "DOCUMENTED",
    "PARTIAL", "UNVERIFIED", "EXPERIMENTAL", "DEPRECATED", "REMOVED",
    "UNSUPPORTED",
}
REQUIRED = [
    "lua-api.json", "callins.json", "constants.json", "unitdefs.json",
    "weapondefs.json", "featuredefs.json", "movedefs.json",
    "engine-config.json", "file-formats.json", "engine-subsystems.json",
    "source-files.json", "examples.json",
]


def load(name: str, errors: list[str]):
    p = INV / name
    if not p.exists():
        errors.append(f"missing inventory/{name}")
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"inventory/{name}: invalid JSON: {exc}")
        return None


def check_metadata(name: str, data: dict, errors: list[str]) -> None:
    md = data.get("metadata", {})
    if md.get("engine_version") and md["engine_version"] != ENGINE_VERSION:
        errors.append(f"{name}: engine_version {md['engine_version']} != {ENGINE_VERSION}")
    if md.get("engine_commit") and md["engine_commit"] != ENGINE_COMMIT:
        errors.append(f"{name}: engine_commit {md['engine_commit']} != {ENGINE_COMMIT}")


def check_url(value: str, where: str, errors: list[str], required: bool = False) -> None:
    if not value:
        if required:
            errors.append(f"{where}: missing source url")
        return
    if value.startswith(("http://", "https://")):
        if "github.com/beyond-all-reason/RecoilEngine" in value and ENGINE_COMMIT not in value:
            errors.append(f"{where}: source URL is not pinned to {ENGINE_COMMIT[:10]}: {value}")
        return
    errors.append(f"{where}: invalid URL {value!r}")


def main() -> int:
    errors: list[str] = []
    warnings: list[str] = []
    data: dict[str, object] = {}
    for name in REQUIRED:
        data[name] = load(name, errors)
    coverage = load("coverage.json", errors) if (INV / "coverage.json").exists() else None
    if coverage is None:
        warnings.append("inventory/coverage.json not generated yet")

    # --- Lua API ---
    la = data.get("lua-api.json")
    if isinstance(la, dict):
        check_metadata("lua-api.json", la, errors)
        funcs = la.get("functions", [])
        if not funcs:
            errors.append("lua-api.json: no functions")
        names = set()
        kinds = {"callable", "callin", "method"}
        for i, fn in enumerate(funcs):
            where = f"lua-api.functions[{i}]"
            name = fn.get("name", "")
            if not name:
                errors.append(f"{where}: empty name")
                continue
            if fn.get("kind") not in kinds:
                errors.append(f"{where} ({name}): bad kind {fn.get('kind')}")
            if fn.get("name") not in names:
                names.add(fn["name"])
            ctxs = fn.get("contexts", [])
            if not isinstance(ctxs, list) or any(c not in VALID_CONTEXTS for c in ctxs):
                errors.append(f"{where} ({name}): invalid contexts {ctxs}")
            if fn.get("status") not in VALID_STATUSES:
                errors.append(f"{where} ({name}): invalid status {fn.get('status')}")
            src = fn.get("source") or {}
            if not src.get("file") or not src.get("line"):
                errors.append(f"{where} ({name}): missing source file/line")
            check_url(src.get("url", ""), where + " source", errors, required=bool(src))
            for j, reg in enumerate(fn.get("registrations", [])):
                if reg.get("url"):
                    check_url(reg["url"], f"{where} reg[{j}]", errors)
            for p in fn.get("params", []):
                if p.get("type") is None or p.get("name") is None:
                    errors.append(f"{where} ({name}): malformed param {p}")
            if fn.get("kind") == "callable" and not ctxs and not fn.get("undocumented"):
                warnings.append(f"{where} ({name}): callable has no contexts")
        st = la.get("stats", {})
        if st.get("functions") != len(funcs):
            errors.append(f"lua-api.json: stats.functions {st.get('functions')} != {len(funcs)}")
        if st.get("callins") != sum(1 for f in funcs if f.get("kind") == "callin"):
            errors.append("lua-api.json: stats.callins mismatch")
        if st.get("callables") != sum(1 for f in funcs if f.get("kind") == "callable"):
            errors.append("lua-api.json: stats.callables mismatch")
        if st.get("methods") != sum(1 for f in funcs if f.get("kind") == "method"):
            errors.append("lua-api.json: stats.methods mismatch")
        # every anchor unique within its generated page is checked by check_docs
        if st.get("undocumented_registered_callables") != len(la.get("undocumented_registered", [])):
            errors.append("lua-api.json: undocumented_registered stats mismatch")
        for anc in la.get("doc_anomalies", []):
            if not anc.get("source"):
                warnings.append(f"doc anomaly without source: {anc.get('name')}")

    # --- callins ---
    ci = data.get("callins.json")
    if isinstance(ci, dict):
        check_metadata("callins.json", ci, errors)
        callins = ci.get("callins", [])
        if not callins:
            errors.append("callins.json: empty")
        for i, c in enumerate(callins):
            if c.get("kind") != "callin":
                errors.append(f"callins[{i}] {c.get('name')}: kind != callin")
            if c.get("status") not in VALID_STATUSES:
                errors.append(f"callins[{i}] {c.get('name')}: bad status")
            for ctx in c.get("contexts", []):
                if ctx not in VALID_CONTEXTS:
                    errors.append(f"callins[{i}] {c.get('name')}: bad context {ctx}")
        if ci.get("stats", {}).get("callins") != len(callins):
            errors.append("callins.json: stats.callins mismatch")
        usc = ci.get("unit_script_callins", [])
        if len(usc) < 30:
            errors.append(f"callins.json: too few unit script callins ({len(usc)})")
        if ci.get("stats", {}).get("unit_script_callins") != len(usc):
            errors.append("callins.json: stats.unit_script_callins mismatch")

    # --- constants ---
    co = data.get("constants.json")
    if isinstance(co, dict):
        check_metadata("constants.json", co, errors)
        total = 0
        seen = set()
        for ns in co.get("namespaces", []):
            names = [c.get("name", "") for c in ns.get("constants", [])]
            if len(names) != ns.get("count"):
                errors.append(f"constants.json: namespace {ns.get('namespace')} count mismatch")
            if len(set(names)) != len(names):
                errors.append(f"constants.json: duplicate names in namespace {ns.get('namespace')}")
            for n in names:
                if n in seen:
                    errors.append(f"constants.json: duplicate constant name across namespaces {n}")
                seen.add(n)
            total += len(names)
            for c in ns.get("constants", []):
                check_url(c.get("source", {}).get("url", ""), f"constant {c.get('name')}", errors)
        if co.get("stats", {}).get("constants_documented") != total:
            errors.append(f"constants.json: stats.constants_documented {co.get('stats', {}).get('constants_documented')} != {total}")

    # --- definitions ---
    ud = data.get("unitdefs.json")
    if isinstance(ud, dict):
        fields = ud.get("fields", [])
        if ud.get("stats", {}).get("fields") != len(fields):
            errors.append("unitdefs.json: stats.fields mismatch")
        if len(fields) < 200:
            errors.append(f"unitdefs.json: suspiciously few fields ({len(fields)})")
        if len({f["name"] for f in fields}) != len(fields):
            errors.append("unitdefs.json: duplicate field names")
    wd = data.get("weapondefs.json")
    if isinstance(wd, dict):
        tags = wd.get("tags", {})
        if wd.get("stats", {}).get("weapondef_tags") != len(tags):
            errors.append("weapondefs.json: stats.weapondef_tags mismatch")
        if len(tags) < 150:
            errors.append(f"weapondefs.json: suspiciously few tags ({len(tags)})")
        for name, t in tags.items():
            if t.get("status") not in VALID_STATUSES:
                errors.append(f"weapondefs.json: tag {name} bad status")
            check_url(t.get("source", {}).get("url", ""), f"weapondef {name}", errors, required=True)
    fd = data.get("featuredefs.json")
    if isinstance(fd, dict) and fd.get("stats", {}).get("fields") != len(fd.get("fields", [])):
        errors.append("featuredefs.json: stats.fields mismatch")
    md = data.get("movedefs.json")
    if isinstance(md, dict):
        if md.get("stats", {}).get("config_keys") != len(md.get("config_keys", [])):
            errors.append("movedefs.json: stats.config_keys mismatch")
        if md.get("stats", {}).get("lua_fields") != len(md.get("lua_fields", [])):
            errors.append("movedefs.json: stats.lua_fields mismatch")

    # --- config ---
    ec = data.get("engine-config.json")
    if isinstance(ec, dict):
        check_metadata("engine-config.json", ec, errors)
        variables = ec.get("variables", {})
        if ec.get("stats", {}).get("merged_variables") != len(variables):
            errors.append("engine-config.json: merged_variables mismatch")
        if len(variables) < 300:
            errors.append(f"engine-config.json: suspiciously few variables ({len(variables)})")
        for name, v in variables.items():
            if v.get("status") not in VALID_STATUSES:
                errors.append(f"engine-config.json: {name} bad status")
            if v.get("status") == "VERIFIED_RUNTIME" and v.get("sourceStatus") != "VERIFIED_RUNTIME":
                warnings.append(f"engine-config.json: {name} runtime status mismatch")
            check_url(v.get("source", {}).get("url", ""), f"config {name}", errors)
        if ec.get("stats", {}).get("runtime_variables") != 347:
            warnings.append(f"engine-config.json: runtime_variables={ec.get('stats', {}).get('runtime_variables')} (expected 347 for 2026.11.11)")

    # --- file formats ---
    ff = data.get("file-formats.json")
    if isinstance(ff, dict):
        formats = ff.get("formats", [])
        if ff.get("stats", {}).get("formats") != len(formats):
            errors.append("file-formats.json: stats.formats mismatch")
        for f in formats:
            if not f.get("evidence") or not f.get("docs") or f.get("status") not in VALID_STATUSES:
                errors.append(f"file-formats.json: malformed format {f.get('id')}")

    # --- source files / subsystems ---
    sf = data.get("source-files.json")
    if isinstance(sf, dict):
        files = sf.get("files", [])
        if sf.get("stats", {}).get("total_cpp_files") != len(files):
            errors.append("source-files.json: stats.total_cpp_files mismatch")
        if len(files) < 1000:
            errors.append(f"source-files.json: suspiciously few files ({len(files)})")
        if sf.get("stats", {}).get("project_files") != sum(1 for f in files if not f.get("vendored")):
            errors.append("source-files.json: project_files mismatch")
    es = data.get("engine-subsystems.json")
    if isinstance(es, dict):
        subs = es.get("subsystems", [])
        if es.get("stats", {}).get("subsystems") != len(subs):
            errors.append("engine-subsystems.json: stats.subsystems mismatch")
        for s in subs:
            if not s.get("dirs") or not s.get("key_classes"):
                errors.append(f"engine-subsystems.json: incomplete subsystem {s.get('id')}")

    # --- examples ---
    ex = data.get("examples.json")
    if isinstance(ex, dict):
        if "projects" not in ex or not isinstance(ex["projects"], list):
            errors.append("examples.json: missing projects list")
        else:
            st = ex.get("stats", {})
            actual_projects = sum(1 for p in ex["projects"] if p.get("kind") == "project")
            if st.get("projects") != actual_projects:
                errors.append(f"examples.json: stats.projects {st.get('projects')} != {actual_projects}")
            if "total_entries" in st and st.get("total_entries") != len(ex["projects"]):
                errors.append("examples.json: stats.total_entries mismatch")

    # --- generated docs manifest ---
    gm_path = INV / "generated-docs.json"
    if gm_path.exists():
        try:
            gm = json.loads(gm_path.read_text(encoding="utf-8"))
            for item in gm.get("pages", []):
                p = DOCS / item["path"]
                if not p.exists():
                    errors.append(f"generated page missing: docs/{item['path']}")
                elif not p.read_text(encoding="utf-8", errors="replace").startswith("<!-- AUTO-GENERATED FILE"):
                    errors.append(f"generated page missing AUTO-GENERATED header: docs/{item['path']}")
        except Exception as exc:
            errors.append(f"generated-docs.json invalid: {exc}")
    else:
        warnings.append("inventory/generated-docs.json not found (run scripts/generate_docs.py)")

    # --- runtime snapshots consistency ---
    rt = INV / "runtime"
    for f in ("configs.json", "weapondef-tags.json", "synced-commands.json", "unsynced-commands.json"):
        p = rt / f
        if not p.exists():
            errors.append(f"missing runtime snapshot inventory/runtime/{f}")
        else:
            try:
                json.loads(p.read_text(encoding="utf-8"))
            except Exception as exc:
                errors.append(f"runtime/{f}: invalid JSON: {exc}")

    for w in warnings[:30]:
        print("WARN:", w)
    if len(warnings) > 30:
        print(f"WARN: ... and {len(warnings)-30} more warnings")
    if errors:
        print(f"INVENTORY VALIDATION FAILED: {len(errors)} error(s)")
        for e in errors[:80]:
            print("ERROR:", e)
        return 1
    print(f"Inventory validation OK: {len(REQUIRED)} files checked, {len(warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
