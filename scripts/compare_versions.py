#!/usr/bin/env python3
"""Compare two documentation inventories (Lua API, callins, config, constants).

Examples:
    python3 scripts/compare_versions.py --old old-inventory-dir --new inventory
    python3 scripts/compare_versions.py --old old/lua-api.json --new inventory/lua-api.json
    python3 scripts/compare_versions.py --old old --new inventory --json diff.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent


def resolve_inv(arg: str) -> Path:
    p = Path(arg)
    if p.is_dir() and (p / "lua-api.json").exists():
        return p
    if p.name == "lua-api.json":
        return p.parent
    raise SystemExit(f"error: cannot find inventory directory from {arg}")


def load(inv: Path, name: str, default=None):
    p = inv / name
    if not p.exists():
        return default
    return json.loads(p.read_text(encoding="utf-8"))


def sig_of(fn: dict[str, Any]) -> str:
    params = []
    for p in fn.get("params", []):
        params.append(f"{p.get('name')}:{p.get('type')}" + (f"={p.get('default')}" if p.get("default") is not None else ""))
    rets = [r.get("type", "") for r in fn.get("returns", [])]
    return f"({', '.join(params)}) -> {', '.join(rets)}"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--old", required=True)
    ap.add_argument("--new", required=True)
    ap.add_argument("--json", type=Path, default=None, help="Write machine-readable diff")
    args = ap.parse_args()

    old_inv = resolve_inv(args.old)
    new_inv = resolve_inv(args.new)

    def api_map(inv: Path):
        la = load(inv, "lua-api.json", {})
        out = {}
        for f in la.get("functions", []):
            key = (f["name"], f.get("overload_index", 0))
            out[key] = f
        return la, out

    old_la, old_api = api_map(old_inv)
    new_la, new_api = api_map(new_inv)
    added = sorted(set(new_api) - set(old_api))
    removed = sorted(set(old_api) - set(new_api))
    changed_sig = []
    changed_ctx = []
    for key in sorted(set(old_api) & set(new_api)):
        if sig_of(old_api[key]) != sig_of(new_api[key]):
            changed_sig.append({"name": key[0], "overload": key[1], "old": sig_of(old_api[key]), "new": sig_of(new_api[key])})
        if sorted(old_api[key].get("contexts", [])) != sorted(new_api[key].get("contexts", [])):
            changed_ctx.append({"name": key[0], "overload": key[1], "old": old_api[key].get("contexts", []), "new": new_api[key].get("contexts", [])})

    def simple_map(inv: Path, name: str, key_field: str, list_field: str):
        d = load(inv, name, {}) or {}
        return {x[key_field]: x for x in d.get(list_field, [])}

    old_ci = simple_map(old_inv, "callins.json", "name", "callins")
    new_ci = simple_map(new_inv, "callins.json", "name", "callins")
    old_cfg = (load(old_inv, "engine-config.json", {}) or {}).get("variables", {})
    new_cfg = (load(new_inv, "engine-config.json", {}) or {}).get("variables", {})
    cfg_added = sorted(set(new_cfg) - set(old_cfg))
    cfg_removed = sorted(set(old_cfg) - set(new_cfg))
    cfg_changed = []
    for k in sorted(set(old_cfg) & set(new_cfg)):
        fields = ["defaultValue", "type", "minimumValue", "maximumValue", "description"]
        diff = {f: [old_cfg[k].get(f), new_cfg[k].get(f)] for f in fields if old_cfg[k].get(f) != new_cfg[k].get(f)}
        if diff:
            cfg_changed.append({"name": k, "changes": diff})

    old_w = (load(old_inv, "weapondefs.json", {}) or {}).get("tags", {})
    new_w = (load(new_inv, "weapondefs.json", {}) or {}).get("tags", {})
    w_added = sorted(set(new_w) - set(old_w))
    w_removed = sorted(set(old_w) - set(new_w))

    def list_names(inv: Path, name: str, field: str):
        d = load(inv, name, {}) or {}
        return {x["name"] for x in d.get(field, []) if isinstance(x, dict) and "name" in x}

    old_const = {f"{ns['namespace']}.{c['member']}" for ns in (load(old_inv, "constants.json", {}) or {}).get("namespaces", []) for c in ns.get("constants", [])}
    new_const = {f"{ns['namespace']}.{c['member']}" for ns in (load(new_inv, "constants.json", {}) or {}).get("namespaces", []) for c in ns.get("constants", [])}
    old_ud = list_names(old_inv, "unitdefs.json", "fields")
    new_ud = list_names(new_inv, "unitdefs.json", "fields")
    old_fd = list_names(old_inv, "featuredefs.json", "fields")
    new_fd = list_names(new_inv, "featuredefs.json", "fields")
    old_md = list_names(old_inv, "movedefs.json", "config_keys")
    new_md = list_names(new_inv, "movedefs.json", "config_keys")
    old_ff = {f["id"]: f for f in (load(old_inv, "file-formats.json", {}) or {}).get("formats", [])}
    new_ff = {f["id"]: f for f in (load(new_inv, "file-formats.json", {}) or {}).get("formats", [])}
    ff_changed = []
    for k in sorted(set(old_ff) & set(new_ff)):
        if old_ff[k].get("extensions") != new_ff[k].get("extensions") or old_ff[k].get("loader") != new_ff[k].get("loader"):
            ff_changed.append({"id": k, "old": {x: old_ff[k].get(x) for x in ("extensions", "loader")}, "new": {x: new_ff[k].get(x) for x in ("extensions", "loader")}})

    result = {
        "old": str(old_inv),
        "new": str(new_inv),
        "old_commit": old_la.get("metadata", {}).get("engine_commit"),
        "new_commit": new_la.get("metadata", {}).get("engine_commit"),
        "lua_api": {
            "added": [{"name": n, "overload": o, "signature": sig_of(new_api[(n, o)])} for n, o in added],
            "removed": [{"name": n, "overload": o, "signature": sig_of(old_api[(n, o)])} for n, o in removed],
            "changed_signature": changed_sig,
            "changed_contexts": changed_ctx,
        },
        "callins": {
            "added": sorted(set(new_ci) - set(old_ci)),
            "removed": sorted(set(old_ci) - set(new_ci)),
        },
        "engine_config": {
            "added": [{"name": n, "default": new_cfg[n].get("defaultValue"), "description": new_cfg[n].get("description", "")} for n in cfg_added],
            "removed": cfg_removed,
            "changed": cfg_changed,
        },
        "weapondefs": {"added": w_added, "removed": w_removed},
        "constants": {
            "added": sorted(new_const - old_const),
            "removed": sorted(old_const - new_const),
        },
        "definitions": {
            "unitdefs_added": sorted(new_ud - old_ud),
            "unitdefs_removed": sorted(old_ud - new_ud),
            "featuredefs_added": sorted(new_fd - old_fd),
            "featuredefs_removed": sorted(old_fd - new_fd),
            "movedefs_added": sorted(new_md - old_md),
            "movedefs_removed": sorted(old_md - new_md),
        },
        "file_formats": {
            "added": sorted(set(new_ff) - set(old_ff)),
            "removed": sorted(set(old_ff) - set(new_ff)),
            "changed": ff_changed,
        },
        "summary": {
            "lua_added": len(added),
            "lua_removed": len(removed),
            "lua_changed_signature": len(changed_sig),
            "lua_changed_contexts": len(changed_ctx),
            "callins_added": len(set(new_ci) - set(old_ci)),
            "callins_removed": len(set(old_ci) - set(new_ci)),
            "config_added": len(cfg_added),
            "config_removed": len(cfg_removed),
            "config_changed": len(cfg_changed),
            "weapondefs_added": len(w_added),
            "weapondefs_removed": len(w_removed),
            "constants_added": len(new_const - old_const),
            "constants_removed": len(old_const - new_const),
            "unitdefs_added": len(new_ud - old_ud),
            "unitdefs_removed": len(old_ud - new_ud),
            "featuredefs_added": len(new_fd - old_fd),
            "featuredefs_removed": len(old_fd - new_fd),
            "movedefs_added": len(new_md - old_md),
            "movedefs_removed": len(old_md - new_md),
            "file_formats_added": len(set(new_ff) - set(old_ff)),
            "file_formats_removed": len(set(old_ff) - set(new_ff)),
            "file_formats_changed": len(ff_changed),
        },
    }

    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    s = result["summary"]
    print(f"Comparing {old_inv} -> {new_inv}")
    print(f"  commits: {result['old_commit']} -> {result['new_commit']}")
    print(f"  Lua API: +{s['lua_added']} -{s['lua_removed']} sig~{s['lua_changed_signature']} ctx~{s['lua_changed_contexts']}")
    print(f"  Call-ins: +{s['callins_added']} -{s['callins_removed']}")
    print(f"  Config: +{s['config_added']} -{s['config_removed']} changed~{s['config_changed']}")
    print(f"  WeaponDefs tags: +{s['weapondefs_added']} -{s['weapondefs_removed']}")
    print(f"  Constants: +{s['constants_added']} -{s['constants_removed']}")
    print(f"  UnitDefs: +{s['unitdefs_added']} -{s['unitdefs_removed']}; FeatureDefs: +{s['featuredefs_added']} -{s['featuredefs_removed']}; MoveDefs: +{s['movedefs_added']} -{s['movedefs_removed']}")
    print(f"  File formats: +{s['file_formats_added']} -{s['file_formats_removed']} changed~{s['file_formats_changed']}")
    for label, arr in [("API added", result["lua_api"]["added"]), ("API removed", result["lua_api"]["removed"]),
                       ("API signature changed", changed_sig), ("API contexts changed", changed_ctx),
                       ("Callins added", result["callins"]["added"]), ("Callins removed", result["callins"]["removed"]),
                       ("Config added", result["engine_config"]["added"]), ("Config removed", result["engine_config"]["removed"]),
                       ("Config changed", cfg_changed),
                       ("Constants added", result["constants"]["added"]),
                       ("Constants removed", result["constants"]["removed"]),
                       ("File formats added", result["file_formats"]["added"]),
                       ("File formats removed", result["file_formats"]["removed"]),
                       ("File formats changed", ff_changed)]:
        if arr:
            print(f"\n{label}:")
            for x in arr[:80]:
                print(" ", x if not isinstance(x, dict) else {k: x[k] for k in list(x)[:4]})
            if len(arr) > 80:
                print(f"  ... and {len(arr)-80} more")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
