#!/usr/bin/env python3
"""Generate reference documentation from machine-readable inventories.

Only files with generated names are written. Authored guides live alongside
them and are never overwritten. Run after scripts/build_inventory.py.
"""

from __future__ import annotations

import argparse
import json
import math
import re
import urllib.parse
from collections import defaultdict
from pathlib import Path
from typing import Any, Iterable

ROOT = Path(__file__).resolve().parent.parent
ENGINE_VERSION = "2026.11.11"
ENGINE_COMMIT = "bf703434be9d504d48ccbf3d2ca5ee8f37e37d00"
SOURCE_URL = f"https://github.com/beyond-all-reason/RecoilEngine/blob/{ENGINE_COMMIT}"

CONTEXT_LABELS = {
    "rules.synced": "LuaRules (synced)",
    "rules.unsynced": "LuaRules (unsynced)",
    "gaia.synced": "LuaGaia (synced)",
    "gaia.unsynced": "LuaGaia (unsynced)",
    "ui": "LuaUI",
    "menu": "LuaMenu",
    "intro": "LuaIntro",
}
CONTEXT_SHORT = {
    "rules.synced": "R:S",
    "rules.unsynced": "R:U",
    "gaia.synced": "G:S",
    "gaia.unsynced": "G:U",
    "ui": "UI",
    "menu": "Menu",
    "intro": "Intro",
}

HEADER = (
    "<!-- AUTO-GENERATED FILE. Do not edit manually: "
    "run `python3 scripts/generate_docs.py` after updating inventory/. -->\n\n"
)

# Verified source/runtime discrepancies where doc annotations differ from the
# actual C++ implementation in the pinned engine commit. Notes are rendered in
# the generated reference so readers do not rely on an inaccurate annotation.
SOURCE_ANOMALY_NOTES = {
    "gl.GetAtlasTexture": (
        "По исходникам `LuaOpenGL.cpp` функция возвращает **5** значений: `x1, x2, y1, y2, pageNum`; "
        "doc-аннотация перечисляет только четыре координаты."
    ),
    "Spring.UnitRendering.GetMaterial": (
        "В реализации `LuaObjectRendering.cpp` аргументы читаются как `(materialName, materialTable)`, "
        "а не `(objectID, lodLevel, materialName)` из doc-аннотации."
    ),
    "Spring.FeatureRendering.GetMaterial": (
        "В реализации `LuaObjectRendering.cpp` аргументы читаются как `(materialName, materialTable)`, "
        "а не `(objectID, lodLevel, materialName)` из doc-аннотации."
    ),
    "Spring.SetGroundDecalTexture": (
        "Doc-комментарий указывает `isMainTex` по умолчанию `true`, но в коде вызывается "
        "`luaL_optboolean(..., false)` — фактическое значение по умолчанию `false`."
    ),
    "Spring.GetUnitMoveTypeData": (
        "Doc-аннотация не описывает возвращаемое значение, но реализация `LuaSyncedRead.cpp` возвращает "
        "таблицу с параметрами движения юнита (`name`, `maxSpeed`, цель, waypoints и т. д.)."
    ),
    "Spring.SetSoundEffectParams": (
        "Doc-аннотация не содержит параметров, но реализация `LuaUnsyncedCtrl.cpp` принимает строку или "
        "таблицу параметров EFX и выдаёт `luaL_error` при неверном типе аргумента."
    ),
    "Spring.AddUnitImpulse": (
        "Doc-аннотация перечисляет необязательный `decayRate`, но реализация `LuaSyncedCtrl.cpp` "
        "в закреплённой версии читает только `unitID, x, y, z` и игнорирует пятый аргумент."
    ),
    "Spring.UnitScript.GetUnitCOBValue": (
        "Doc-аннотация указывает таблицу `UnitScriptTable`, но фактическая регистрация в `LuaUnitScript.cpp` "
        "попадает в таблицу `Spring` — используйте `Spring.GetUnitCOBValue`; `Spring.UnitScript.GetUnitCOBValue` "
        "в рантайме равен `nil` (подтверждено `reports/runtime/probe-lua-facts.log`)."
    ),
    "Spring.UnitScript.SetUnitCOBValue": (
        "Doc-аннотация указывает таблицу `UnitScriptTable`, но фактическая регистрация в `LuaUnitScript.cpp` "
        "попадает в таблицу `Spring` — используйте `Spring.SetUnitCOBValue`; `Spring.UnitScript.SetUnitCOBValue` "
        "в рантайме равен `nil` (подтверждено `reports/runtime/probe-lua-facts.log`)."
    ),
    "Spring.Log": (
        "Doc-аннотация считает уровень необязательным (`default = \"notice\"`), но реализация `LuaUtils.cpp` "
        "требует минимум три аргумента `(section, level, message...)`; передавайте уровень явно."
    ),
    "Spring.GetUnitVelocity": (
        "Doc-аннотация не описывает возвраты, но реализация `LuaSyncedRead.cpp` возвращает четыре значения: "
        "`vx, vy, vz, speed`."
    ),
    "Spring.SetUnitBuildSpeed": (
        "Doc-аннотация перечисляет параметры в порядке `captureSpeed`, `terraformSpeed`, но реализация "
        "`LuaSyncedCtrl.cpp` читает 5-й аргумент как `resurrectSpeed`, 6-й как `captureSpeed`, 7-й как `terraformSpeed`."
    ),
    "SyncedCallins:AllowCommand": (
        "Doc-аннотация перечисляет 9 аргументов, но в вызов `LuaHandleSynced.cpp` после `cmdTag` добавляются "
        "`playerID`, `fromSynced`, `fromLua` — всего 10 аргументов."
    ),
    "Callins:UnitCommand": (
        "Doc-аннотация перечисляет 7 аргументов, но в вызов `LuaHandle.cpp` после `cmdTag` добавляются "
        "`playerID`, `fromSynced`, `fromLua` — всего 10 аргументов."
    ),
    "Spring.UnitRendering.ClearDeferredMaterialUniform": (
        "В реализации `2026.11.11` этот метод вызывает очистку прохода `FWD`, а "
        "`ClearForwardMaterialUniform` — `DFR` (проходы перепутаны в исходнике)."
    ),
    "Spring.UnitRendering.ClearForwardMaterialUniform": (
        "В реализации `2026.11.11` этот метод вызывает очистку прохода `DFR`, а "
        "`ClearDeferredMaterialUniform` — `FWD` (проходы перепутаны в исходнике)."
    ),
    "Spring.FeatureRendering.ClearDeferredMaterialUniform": (
        "В реализации `2026.11.11` этот метод вызывает очистку прохода `FWD`, а "
        "`ClearForwardMaterialUniform` — `DFR` (проходы перепутаны в исходнике)."
    ),
    "Spring.FeatureRendering.ClearForwardMaterialUniform": (
        "В реализации `2026.11.11` этот метод вызывает очистку прохода `DFR`, а "
        "`ClearDeferredMaterialUniform` — `FWD` (проходы перепутаны в исходнике)."
    ),
    "RmlUi.Context:OpenDataModel": (
        "Sol2-биндинг `Context.cpp` принимает только `(name, model)`: третьего Lua-аргумента `widget` нет; "
        "таблица `widget` для inline-событий передаётся в `LoadDocument(path, widget)`. Возвращается таблица-прокси, "
        "а не userdata."
    ),
    "RmlUi.Context:LoadDocument": (
        "Кроме `document_path`, реализация принимает второй табличный аргумент `widget` и помещает его в окружение "
        "документа как `widget` (для inline-обработчиков `onclick=\"widget:Method()\"`)."
    ),
}

# Verified actual Lua signatures where the doc annotation is incomplete or
# misleading. The generated card keeps the documented anchor but shows the
# implementation-accurate signature and call template.
SIGNATURE_OVERRIDES = {
    "gl.GetAtlasTexture": "gl.GetAtlasTexture(texName: string, subAtlasTexName: string) -> number x1, number x2, number y1, number y2, number pageNum",
    "Spring.GetUnitVelocity": "Spring.GetUnitVelocity(unitID: UnitID) -> number vx, number vy, number vz, number speed",
    "Spring.SetUnitBuildSpeed": "Spring.SetUnitBuildSpeed(builderID: UnitID, buildSpeed: number, repairSpeed: number?, reclaimSpeed: number?, resurrectSpeed: number?, captureSpeed: number?, terraformSpeed: number?) -> nil",
    "Spring.UnitScript.GetUnitCOBValue": "Spring.GetUnitCOBValue(unitID: UnitID, val: integer, ...: number) -> integer value",
    "Spring.UnitScript.SetUnitCOBValue": "Spring.SetUnitCOBValue(unitID: UnitID, val: integer, param: integer|boolean) -> nil",
    "RmlUi.Context:OpenDataModel": "RmlUi.Context:OpenDataModel(name: string, model: table) -> table? dataModel",
    "RmlUi.Context:LoadDocument": "RmlUi.Context:LoadDocument(document_path: string, widget?: table) -> RmlUi.Document? document",
    "Spring.SetSoundEffectParams": "Spring.SetSoundEffectParams(params: string|table) -> nil",
}

EXAMPLE_OVERRIDES = {
    "RmlUi.Context:OpenDataModel": [
        "-- Шаблон вызова по фактической реализации: два Lua-аргумента (name, model).",
        "-- Таблица widget передаётся отдельно в LoadDocument(path, widget).",
        "local dataModel = object:OpenDataModel(name, model)",
    ],
    "RmlUi.Context:LoadDocument": [
        "-- Шаблон вызова по фактической реализации; widget необязателен.",
        "local document = object:LoadDocument(document_path, widget)",
    ],
    "Spring.UnitScript.GetUnitCOBValue": [
        "-- Фактическая точка входа в рантайме — Spring.GetUnitCOBValue (не Spring.UnitScript.*).",
        "local value = Spring.GetUnitCOBValue(unitID, val, arg1)",
    ],
    "Spring.UnitScript.SetUnitCOBValue": [
        "-- Фактическая точка входа в рантайме — Spring.SetUnitCOBValue (не Spring.UnitScript.*).",
        "Spring.SetUnitCOBValue(unitID, val, param)",
    ],
}

PARAM_OVERRIDES = {
    "RmlUi.Context:OpenDataModel": [
        {"name": "name", "type": "string", "description": "Имя data model в контексте."},
        {"name": "model", "type": "table", "description": "Базовая таблица модели; третий аргумент widget не принимается."},
    ],
    "RmlUi.Context:LoadDocument": [
        {"name": "document_path", "type": "string", "description": "Путь к RML-файлу в VFS."},
        {"name": "widget", "type": "table?", "optional": True, "description": "Необязательная таблица, доступная как widget в inline-обработчиках."},
    ],
    "Spring.GetUnitVelocity": [
        {"name": "unitID", "type": "UnitID", "description": ""},
    ],
    "Spring.SetSoundEffectParams": [
        {"name": "params", "type": "string|table", "description": "Имя EFX-пресета (строка) или таблица параметров; при неверном типе — ошибка Lua."},
    ],
    "Spring.SetUnitBuildSpeed": [
        {"name": "builderID", "type": "UnitID", "description": ""},
        {"name": "buildSpeed", "type": "number", "description": ""},
        {"name": "repairSpeed", "type": "number?", "optional": True, "description": ""},
        {"name": "reclaimSpeed", "type": "number?", "optional": True, "description": ""},
        {"name": "resurrectSpeed", "type": "number?", "optional": True, "description": "5-й аргумент."},
        {"name": "captureSpeed", "type": "number?", "optional": True, "description": "6-й аргумент."},
        {"name": "terraformSpeed", "type": "number?", "optional": True, "description": "7-й аргумент."},
    ],
}

RETURN_OVERRIDES = {
    "RmlUi.Context:OpenDataModel": [
        {"type": "table?", "name": "dataModel", "description": "Прокси-таблица SolLuaDataModel или nil при ошибке."},
    ],
    "RmlUi.Context:LoadDocument": [
        {"type": "RmlUi.Document?", "name": "document", "description": "Документ или nil, если файл не загрузился."},
    ],
    "Spring.GetUnitVelocity": [
        {"type": "number", "name": "vx", "description": ""},
        {"type": "number", "name": "vy", "description": ""},
        {"type": "number", "name": "vz", "description": ""},
        {"type": "number", "name": "speed", "description": ""},
    ],
}


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def write(rel: str, content: str) -> Path:
    path = ROOT / "docs" / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    if not content.endswith("\n"):
        content += "\n"
    path.write_text(content, encoding="utf-8")
    return path


def slugify(value: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return s or "x"


def fn_anchor(fn: dict[str, Any]) -> str:
    base = "fn-" + slugify(fn["name"])
    idx = fn.get("overload_index", 0)
    return base if idx == 0 else f"{base}-{idx + 1}"


def link_from(src_rel: str, dst_rel: str, anchor: str | None = None) -> str:
    """Relative Markdown link from one docs/ file to another docs/ file."""
    from_dir = Path(src_rel).parent
    rel = Path(dst_rel)
    # Normalize
    src_dir_parts = list(from_dir.parts)
    dst_parts = list(rel.parts)
    up = 0
    while src_dir_parts and dst_parts and src_dir_parts[0] == dst_parts[0]:
        src_dir_parts.pop(0)
        dst_parts.pop(0)
    rel_path = "/".join([".."] * len(src_dir_parts) + dst_parts)
    if anchor:
        rel_path += "#" + anchor
    return rel_path


def esc_cell(text: Any) -> str:
    if text is None:
        return ""
    s = str(text).replace("\r", "")
    s = s.replace("\\", "\\\\") if False else s
    s = s.replace("|", "\\|")
    s = s.replace("\n", "<br>")
    return s.strip()


def code(text: str) -> str:
    text = str(text)
    if "`" in text:
        return f"`` {text} ``"
    return f"`{text}`"


def code_cell(text: Any) -> str:
    """Code span safe inside a Markdown table cell."""
    return code(str(text)).replace("|", "\\|")


def fmt_contexts(contexts: list[str]) -> str:
    if not contexts:
        return "не определены"
    return ", ".join(CONTEXT_LABELS.get(c, c) for c in contexts)


def fmt_contexts_short(contexts: list[str]) -> str:
    if not contexts:
        return "—"
    return ", ".join(CONTEXT_SHORT.get(c, c) for c in contexts)


def split_chunks(items: list[Any], max_items: int) -> list[list[Any]]:
    if not items:
        return []
    pages = max(1, math.ceil(len(items) / max_items))
    size = math.ceil(len(items) / pages)
    return [items[i : i + size] for i in range(0, len(items), size)]


def range_label(fns: list[dict[str, Any]]) -> str:
    if not fns:
        return ""
    first = fns[0]["name"]
    last = fns[-1]["name"]
    # strip common namespace for compactness
    prefix = first.rsplit(".", 1)[0] if "." in first else ""
    if prefix and all(x["name"].startswith(prefix + ".") for x in fns):
        return f"{first[len(prefix) + 1:]} — {last[len(prefix) + 1:]}"
    if prefix and all(x["name"].startswith(prefix + ":") for x in fns):
        return f"{first[len(prefix) + 1:]} — {last[len(prefix) + 1:]}"
    return f"{first} — {last}"


# ---------------------------------------------------------------------------
# Function attribution / classification
# ---------------------------------------------------------------------------

CORE_MODULE_CATEGORY = {
    "LuaSyncedRead::PushEntries": "synced-read",
    "LuaPathFinder::PushEntries": "synced-read",
    "LuaMetalMap::PushReadEntries": "synced-read",
    "LuaSyncedCtrl::PushEntries": "synced-control",
    "LuaMetalMap::PushCtrlEntries": "synced-control",
    "LuaUnsyncedRead::PushEntries": "unsynced-read",
    "LuaUICommand::PushEntries": "unsynced-read",
    "LuaUnsyncedCtrl::PushEntries": "unsynced-control",
    "CLuaUI::LoadCFunctions": "unsynced-control",
}
CATEGORY_TITLES = {
    "synced-read": ("Synced Read API", "Функции чтения синхронизированного состояния (LuaRules/Gaia synced, а также доступные в других контекстах через общие модули)."),
    "synced-control": ("Synced Control API", "Функции изменения синхронизированного состояния симуляции."),
    "unsynced-read": ("Unsynced Read API", "Функции чтения несинхронизированного/клиентского состояния."),
    "unsynced-control": ("Unsynced Control API", "Функции управления клиентской частью: звук, ввод, UI, конфигурация."),
}

WRAPPER_HINTS = ("LoadUnsynced", "LoadSynced", "LoadLuaMenu", "menu_wrapper", "intro_wrapper")


def canonical_modules(fn: dict[str, Any]) -> list[str]:
    mods = [r.get("module", "") for r in fn.get("registrations", [])]
    core = [m for m in mods if m in CORE_MODULE_CATEGORY]
    return core or mods


def classify_function(fn: dict[str, Any]) -> tuple[str, str]:
    """Return (kind_of_page, group_key) for a callable/method.

    kind_of_page: category | namespace | callout
    group_key: category id or namespace slug
    """
    name = fn["name"]
    # Nested Spring namespaces documented as separate namespace pages
    for prefix, slug in [
        ("Spring.MoveCtrl.", "spring-movectrl"),
        ("Spring.UnitScript.", "spring-unitscript"),
        ("Spring.UnitRendering.", "spring-unitrendering"),
        ("Spring.FeatureRendering.", "spring-featurerendering"),
    ]:
        if name.startswith(prefix):
            return "namespace", slug

    if name.startswith("Spring."):
        mods = canonical_modules(fn)
        cats = [CORE_MODULE_CATEGORY[m] for m in mods if m in CORE_MODULE_CATEGORY]
        if cats:
            return "category", cats[0]
        # Fall back to source file based classification
        src = fn.get("source", {}).get("file", "")
        if "LuaSyncedRead" in src or "LuaPathFinder" in src or "LuaMetalMap" in src:
            return "category", "synced-read"
        if "LuaSyncedCtrl" in src or "LuaSyncedMoveCtrl" in src:
            return "category", "synced-control"
        if "LuaUnsyncedRead" in src:
            return "category", "unsynced-read"
        if "LuaUnsyncedCtrl" in src or "LuaUICommand" in src:
            return "category", "unsynced-control"
        return "namespace", "spring-other"

    if "." not in name and ":" not in name:
        return "callout", "globals"

    root = re.split(r"[.:]", name, maxsplit=1)[0]
    mapping = {
        "gl": "gl",
        "VFS": "vfs",
        "RmlUi": "rmlui",
        "Script": "script",
        "Encoding": "encoding",
        "math": "math",
        "table": "table",
        "debug": "debug",
        "tracy": "tracy",
        "LuaFont": "luafont",
        "VBO": "vbo",
        "VAO": "vao",
        "LOG": "log",
        "Game": "game-constants",
        "Engine": "engine-constants",
        "Platform": "platform-constants",
        "CMD": "cmd",
        "CMDTYPE": "cmdtype",
        "GL": "gl-constants",
    }
    return "namespace", mapping.get(root, "other-" + slugify(root))


# ---------------------------------------------------------------------------
# Rendering entries
# ---------------------------------------------------------------------------


def format_signature(fn: dict[str, Any]) -> str:
    parts = []
    for p in fn.get("params", []) or []:
        pname = p.get("name", "")
        ptype = p.get("type", "")
        if pname == "...":
            parts.append(f"...: {ptype}")
        else:
            opt = "?" if (p.get("optional") or p.get("default") is not None) and not ptype.endswith("?") else ""
            parts.append(f"{pname}{opt}: {ptype}")
    rets = []
    for r in fn.get("returns", []) or []:
        rtype = r.get("type", "any")
        rname = r.get("name", "")
        rets.append(f"{rtype} {rname}".strip() if rname else rtype)
    sig = f"{fn['name']}({', '.join(parts)})"
    sig += " -> " + (", ".join(rets) if rets else "nil")
    return sig


def _valid_ident(value: str, fallback: str) -> str:
    """Turn a documented parameter/return name into a safe Lua identifier placeholder."""
    name = re.sub(r"[^A-Za-z0-9_]", "_", str(value or "")).strip("_")
    if not name or name[0].isdigit() or name in {
        "and", "break", "do", "else", "elseif", "end", "false", "for", "function",
        "goto", "if", "in", "local", "nil", "not", "or", "repeat", "return", "then",
        "true", "until", "while",
    }:
        return fallback
    return name


def lua_call_example(fn: dict[str, Any]) -> list[str]:
    """Return a clearly-labelled syntax template generated only from the documented signature.

    The template intentionally does not claim runtime verification and never invents
    behaviour or default values: it only puts the documented parameter names into a
    syntactically valid call shape.
    """
    kind = fn.get("kind", "callable")
    params = PARAM_OVERRIDES.get(fn["name"], fn.get("params") or [])
    args: list[str] = []
    vararg_index = 1
    for p in params:
        pname = p.get("name", "")
        if pname == "...":
            # Avoid top-level `...`, which is not valid in every Lua 5.1 chunk context.
            args.append(f"arg{vararg_index}")
            vararg_index += 1
        else:
            args.append(_valid_ident(pname.rstrip("?"), f"arg{len(args) + 1}"))
    if kind == "callin":
        event = fn.get("event") or fn["name"].split(":")[-1]
        lines = [
            "-- Каркас обработчика события. В гаджете используйте `gadget`, в виджете — `widget`",
            f"function handler:{event}({', '.join(args)})",
            "    -- ...",
            "end",
        ]
        return lines

    returns = fn.get("returns") or []
    if len(returns) == 1 and str(returns[0].get("type", "")).strip() == "nil" and not returns[0].get("name"):
        returns = []
    target = fn["name"]
    call_args = ", ".join(args)
    if kind == "method":
        cls, _, method = target.partition(":")
        call = f"object:{method}({call_args})" if method else f"object:{target}({call_args})"
        comment_obj = f"-- object — экземпляр объекта {cls} (получите его в своём коде)."
    else:
        call = f"{target}({call_args})"
        comment_obj = ""
    lines = [
        "-- Шаблон вызова по документированной сигнатуре (не является runtime-тестом).",
        "-- Подставьте значения аргументов, полученные в вашей игре.",
    ]
    if comment_obj:
        lines.append(comment_obj)
    if returns:
        used: set[str] = set()
        names: list[str] = []
        for i, r in enumerate(returns, start=1):
            cand = _valid_ident(r.get("name", ""), f"result{i}")
            if cand in used or cand == "result" and len(returns) > 1:
                cand = f"result{i}"
            while cand in used:
                cand = f"{cand}_{i}"
            used.add(cand)
            names.append(cand)
        lines.append(f"local {', '.join(names)} = {call}")
    else:
        lines.append(call)
    return lines


def render_function_entry(fn: dict[str, Any], heading: str = "###") -> str:
    anchor = fn_anchor(fn)
    name = fn["name"]
    kind = fn.get("kind", "callable")
    out: list[str] = []
    out.append(f"{heading} {code(name)} {{#{anchor}}}")
    out.append("")
    kind_ru = {"callable": "call-out", "callin": "call-in", "method": "метод"}.get(kind, kind)
    badges = [kind_ru, fn.get("status", "VERIFIED_SOURCE")]
    if fn.get("deprecated"):
        badges.append("deprecated")
    if fn.get("undocumented"):
        badges.append("без doc-комментария")
    if fn.get("overload_index", 0) > 0:
        badges.append(f"перегрузка {fn['overload_index'] + 1}")
    out.append(" · ".join(f"**{b}**" for b in badges))
    out.append("")

    desc = (fn.get("description") or "").strip()
    if desc:
        out.append("**Назначение.**")
        out.append("")
        out.append(desc)
        out.append("")
    elif fn.get("undocumented"):
        out.append("**Назначение.**")
        out.append("")
        out.append("Doc-комментарий в исходном коде отсутствует; функция найдена при анализе регистрационных таблиц.")
        out.append("")
        out.append(
            "> **Doc-комментарий отсутствует в исходном коде.** Эта функция найдена при анализе "
            "регистрационных таблиц; сигнатура требует дополнительной проверки по C++ реализации. "
            "Технические подробности и ссылка на исходник — ниже."
        )
        out.append("")

    out.append("#### Сигнатура")
    out.append("")
    out.append("```lua")
    out.append(SIGNATURE_OVERRIDES.get(name, format_signature(fn)))
    out.append("```")
    out.append("")

    params = PARAM_OVERRIDES.get(name, fn.get("params") or [])
    out.append("#### Аргументы")
    out.append("")
    if params:
        out.append("| Параметр | Тип данных | Обязательный | По умолчанию | Назначение |")
        out.append("|---|---|:---:|---|---|")
        for p in params:
            pname = p.get("name", "")
            ptype = p.get("type", "")
            vararg = pname == "..."
            optional = bool(p.get("optional") or p.get("default") is not None or ptype.endswith("?") or vararg)
            default = p.get("default")
            if default is None:
                default_s = "—"
            else:
                default_s = code(default)
            out.append(
                f"| {code_cell(pname)} | {code_cell(ptype)} | {'нет' if optional else 'да'} | {default_s.replace('|', '\\|')} | {esc_cell(p.get('description',''))} |"
            )
        out.append("")
        out.append("*Обязательность и значения по умолчанию из doc-аннотаций и вызовов `luaL_opt*` в C++; «—» означает, что значение не задано явно в аннотации.*")
    else:
        out.append("Функция не принимает аргументов (кроме неявного `self` для методов).")
    out.append("")

    returns = RETURN_OVERRIDES.get(name, fn.get("returns") or [])
    if len(returns) == 1 and str(returns[0].get("type", "")).strip() == "nil" and not returns[0].get("name"):
        returns = []
    out.append("#### Возвращаемые значения")
    out.append("")
    if returns:
        out.append("| Тип | Имя | Описание |")
        out.append("|---|---|---|")
        for r in returns:
            out.append(f"| {code_cell(r.get('type','any'))} | {code_cell(r.get('name','')) if r.get('name') else '—'} | {esc_cell(r.get('description',''))} |")
    else:
        out.append("Не возвращает значений (`nil`).")
    out.append("")

    out.append("#### Контекст выполнения")
    out.append("")
    out.append(f"- **Доступно в контекстах:** {fmt_contexts(fn.get('contexts', []))}.")
    if fn.get("conditions"):
        out.append(f"- **Условия доступности:** {', '.join(code(c) for c in fn['conditions'])}.")
    out.append("- **Проверка контекста:** список контекстов выведен из фактических регистраций в C++; для LuaMenu/LuaIntro набор функций ограничен wrapper-таблицами.")
    out.append("")

    out.append("#### Ограничения и примечания")
    out.append("")
    notes: list[str] = []
    if name in SOURCE_ANOMALY_NOTES:
        notes.append(f"- **Расхождение с doc-аннотацией:** {SOURCE_ANOMALY_NOTES[name]}")
    if fn.get("deprecated"):
        reason = fn.get("deprecation_reason") or "помечено в doc-комментарии как deprecated"
        notes.append(f"- **Устарело:** {reason}")
    if fn.get("undocumented"):
        notes.append("- **Нет doc-комментария:** сигнатура и назначение требуют проверки по C++ реализации.")
    if fn.get("overload_index", 0) > 0:
        notes.append(f"- **Перегрузка {fn['overload_index'] + 1}:** проверяйте число и типы аргументов по сигнатуре выше.")
    if not notes:
        notes.append("- В doc-комментарии дополнительные ограничения не указаны.")
    out.extend(notes)
    out.append("")

    out.append("#### Практический пример")
    out.append("")
    out.append("```lua")
    out.extend(EXAMPLE_OVERRIDES.get(name) or lua_call_example(fn))
    out.append("```")
    out.append("")
    if kind == "callin":
        guide_links = []
        cls = str(fn.get("class", ""))
        if cls in ("Menu", "Intro", "UI"):
            guide_links.append("[LuaMenu](../../lua/luamenu.md)")
            guide_links.append("[LuaIntro](../../lua/luaintro.md)")
        elif cls == "SyncedCallins":
            guide_links.append("[Gadgets → жизненный цикл](../../gadgets/lifecycle.md)")
            guide_links.append("[Synced и unsynced](../../lua/synced-vs-unsynced.md)")
        elif cls == "UnsyncedCallins":
            guide_links.append("[Widgets → жизненный цикл](../../widgets/lifecycle.md)")
            guide_links.append("[Synced и unsynced](../../lua/synced-vs-unsynced.md)")
        else:
            guide_links.append("[Gadgets → жизненный цикл](../../gadgets/lifecycle.md)")
            guide_links.append("[Widgets → жизненный цикл](../../widgets/lifecycle.md)")
            guide_links.append("[События и call-in'ы](../../lua/contexts-overview.md)")
        out.append("См. практические руководства: " + ", ".join(guide_links) + ".")
        out.append("")
    out.append("*Шаблон выше сформирован из сигнатуры; он не запускался в движке и не задаёт конкретных игровых значений.*")
    out.append("")

    if fn.get("see"):
        out.append("#### Связанные функции")
        out.append("")
        out.append(", ".join(code(s) for s in fn["see"]))
        out.append("")

    # Registrations/source inside a closed collapsible.
    regs = fn.get("registrations") or []
    reg_lines = []
    seen = set()
    for r in regs[:6]:
        key = (r.get("module"), r.get("cpp_symbol"), r.get("file"), r.get("line"))
        if key in seen:
            continue
        seen.add(key)
        sym = r.get("cpp_symbol") or r.get("module") or ""
        file = r.get("file", "")
        line = r.get("line", 1)
        url = r.get("url") or (f"{SOURCE_URL}/{file}#L{line}" if file else "")
        if file and url:
            reg_lines.append(f"{code(sym)} — [{file}:{line}]({url})")
        else:
            reg_lines.append(code(sym))
    src = fn.get("source") or {}
    tech: list[str] = []
    if src.get("url"):
        tech.append(f"- **Источник:** [{src.get('file')}:{src.get('line')}]({src.get('url')})")
    if reg_lines:
        tech.append("- **Регистрация в C++:** " + "; ".join(reg_lines))
    tech.append(f"- **Совместимость:** {fn.get('compatibility', ENGINE_VERSION)}.")
    tech.append(f"- **Статус:** {fn.get('status', 'VERIFIED_SOURCE')}.")
    if fn.get("deprecated"):
        tech.append("- **Deprecated:** " + (fn.get("deprecation_reason") or "помечено в doc-комментарии как deprecated"))
    out.append("??? info \"Технические подробности и источники\"")
    for line in tech:
        out.append("    " + line)
    out.append("")
    return "\n".join(out)


def render_function_index_table(fns: list[dict[str, Any]], page_rel: str, rows_fns: list[tuple[dict[str, Any], str]] | None = None) -> str:
    lines = ["| Функция | Тип | Контексты | Кратко |", "|---|---|---|---|"]
    for fn in sorted(fns, key=lambda f: (f["name"].lower(), f.get("overload_index", 0))):
        page = page_rel(fn) if callable(page_rel) else page_rel
        anc = fn_anchor(fn)
        link = f"[{code(fn['name'])}]({link_from('lua-api/DUMMY', page, anc)})"
        # We'll fix links at caller level instead via placeholder
        first_line = (fn.get("description") or "").strip().split("\n", 1)[0]
        if len(first_line) > 120:
            first_line = first_line[:117] + "..."
        lines.append(
            f"| {code(fn['name'])} | {fn.get('kind','')} | {fmt_contexts_short(fn.get('contexts', []))} | {esc_cell(first_line)} |"
        )
    return "\n".join(lines)


# ---------------------------------------------------------------------------
# Call-ins
# ---------------------------------------------------------------------------


def render_callin_entry(fn: dict[str, Any], heading: str = "###") -> str:
    entry = dict(fn)
    entry.setdefault("status", "VERIFIED_SOURCE")
    return render_function_entry(entry, heading=heading)


# ---------------------------------------------------------------------------
# Main generation
# ---------------------------------------------------------------------------


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inventory", type=Path, default=ROOT / "inventory")
    args = ap.parse_args()
    inv = args.inventory

    # Remove stale generated pages from the previous run (never touches authored files).
    prev_manifest = inv / "generated-docs.json"
    if prev_manifest.exists():
        try:
            prev = read_json(prev_manifest)
            for item in prev.get("pages", []):
                p = ROOT / "docs" / item["path"]
                if p.exists() and p.is_file():
                    p.unlink()
        except Exception:
            pass

    lua_api = read_json(inv / "lua-api.json")
    callins = read_json(inv / "callins.json")
    constants = read_json(inv / "constants.json")
    unitdefs = read_json(inv / "unitdefs.json")
    weapondefs = read_json(inv / "weapondefs.json")
    featuredefs = read_json(inv / "featuredefs.json")
    movedefs = read_json(inv / "movedefs.json")
    engine_config = read_json(inv / "engine-config.json")
    commands = read_json(inv / "commands.json")
    subsystems = read_json(inv / "engine-subsystems.json")
    source_files = read_json(inv / "source-files.json")

    functions = lua_api["functions"]
    groups: dict[tuple[str, str], list[dict[str, Any]]] = defaultdict(list)
    for fn in functions:
        if fn.get("kind") == "callin":
            continue
        kind, key = classify_function(fn)
        groups[(kind, key)].append(fn)

    # Track written pages per group for indexes
    group_pages: dict[tuple[str, str], list[tuple[str, str, int]]] = defaultdict(list)
    anchor_to_page: dict[str, str] = {}
    fn_to_page: dict[str, str] = {}

    def page_rel_for_group(kind: str, key: str, chunk: list[dict[str, Any]], index: int, total: int) -> str:
        if kind == "category":
            return f"lua-api/{key}/spring-{index+1:02d}.md"
        if kind == "callout":
            return "lua-api/call-outs/globals.md"
        if key == "spring-movectrl":
            return "lua-api/namespaces/spring-movectrl.md"
        if key == "spring-unitscript":
            return "lua-api/namespaces/spring-unitscript.md"
        if key == "spring-unitrendering":
            return "lua-api/namespaces/spring-unitrendering.md"
        if key == "spring-featurerendering":
            return "lua-api/namespaces/spring-featurerendering.md"
        if key == "spring-other":
            return "lua-api/namespaces/spring-other.md"
        if key == "gl":
            return f"lua-api/namespaces/gl-{index+1:02d}.md" if total > 1 else "lua-api/namespaces/gl.md"
        if key == "vfs":
            return f"lua-api/namespaces/vfs-{index+1:02d}.md" if total > 1 else "lua-api/namespaces/vfs.md"
        if key == "rmlui":
            return "lua-api/namespaces/rmlui.md"
        return f"lua-api/namespaces/{key}.md"

    # Special sub-grouping inside RmlUi: split methods by class
    def split_group(kind: str, key: str, items: list[dict[str, Any]]) -> list[tuple[str, list[dict[str, Any]]]]:
        if kind == "category":
            max_n = 80
            chunks = split_chunks(sorted(items, key=lambda f: (f["name"].lower(), f.get("overload_index", 0))), max_n)
            return [(f"spring-{i+1:02d}.md", ch) for i, ch in enumerate(chunks)]
        if kind == "callout":
            return [("globals.md", sorted(items, key=lambda f: f["name"].lower()))]
        if key == "spring-movectrl":
            return [("spring-movectrl.md", sorted(items, key=lambda f: f["name"].lower()))]
        if key == "spring-unitscript":
            return [("spring-unitscript.md", sorted(items, key=lambda f: f["name"].lower()))]
        if key == "spring-unitrendering":
            return [("spring-unitrendering.md", sorted(items, key=lambda f: f["name"].lower()))]
        if key == "spring-featurerendering":
            return [("spring-featurerendering.md", sorted(items, key=lambda f: f["name"].lower()))]
        if key == "spring-other":
            return [("spring-other.md", sorted(items, key=lambda f: f["name"].lower()))]
        if key == "gl":
            chunks = split_chunks(sorted(items, key=lambda f: (f["name"].lower(), f.get("overload_index", 0))), 85)
            if len(chunks) == 1:
                return [("gl.md", chunks[0])]
            return [(f"gl-{i+1:02d}.md", ch) for i, ch in enumerate(chunks)]
        if key == "vfs":
            chunks = split_chunks(sorted(items, key=lambda f: (f["name"].lower(), f.get("overload_index", 0))), 30)
            if len(chunks) == 1:
                return [("vfs.md", chunks[0])]
            return [(f"vfs-{i+1:02d}.md", ch) for i, ch in enumerate(chunks)]
        if key == "rmlui":
            # Split RmlUi into global functions and class methods groups
            buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
            for fn in items:
                n = fn["name"]
                if ":" in n:
                    cls = n.split(":", 1)[0]
                    if cls == "RmlUi.Element":
                        b = "rmlui-element.md"
                    elif cls == "RmlUi.Context":
                        b = "rmlui-context.md"
                    elif cls == "RmlUi.Document":
                        b = "rmlui-document.md"
                    elif cls.startswith("RmlUi.ElementForm") or cls in ("RmlUi.ElementTabSet", "RmlUi.ElementText", "RmlUi.ElementProgress"):
                        b = "rmlui-forms.md"
                    else:
                        b = "rmlui-misc.md"
                elif n.startswith("RmlUi.EventListener."):
                    b = "rmlui-eventlistener.md"
                elif n.startswith("RmlUi.Vector"):
                    b = "rmlui-vectors.md"
                else:
                    b = "rmlui-global.md"
                buckets[b].append(fn)
            out = []
            for b in sorted(buckets):
                ch = sorted(buckets[b], key=lambda f: (f["name"].lower(), f.get("overload_index", 0)))
                # split large chunks
                for i, sub in enumerate(split_chunks(ch, 80)):
                    if len(buckets[b]) > 80:
                        fname = b[:-3] + f"-{i+1:02d}.md"
                    else:
                        fname = b
                    out.append((fname, sub))
            return out
        # Generic namespace file, split if huge
        slug = key
        chunks = split_chunks(sorted(items, key=lambda f: (f["name"].lower(), f.get("overload_index", 0))), 90)
        if len(chunks) == 1:
            return [(f"{slug}.md", chunks[0])]
        return [(f"{slug}-{i+1:02d}.md", ch) for i, ch in enumerate(chunks)]

    # Render namespace/category chunks
    generated_pages: list[tuple[str, str, str]] = []  # rel, title, section

    for (kind, key), items in sorted(groups.items()):
        chunks = split_group(kind, key, items)
        total = len(chunks)
        for idx, (fname, chunk) in enumerate(chunks):
            if kind == "category":
                rel = f"lua-api/{key}/{fname}"
                base_title = CATEGORY_TITLES[key][0]
                title = f"{base_title} — {range_label(chunk)}"
            elif kind == "callout":
                rel = f"lua-api/call-outs/{fname}"
                title = "Глобальные call-outs"
            else:
                rel = f"lua-api/namespaces/{fname}"
                title_map = {
                    "spring-movectrl": "Spring.MoveCtrl",
                    "spring-unitscript": "Spring.UnitScript",
                    "spring-unitrendering": "Spring.UnitRendering",
                    "spring-featurerendering": "Spring.FeatureRendering",
                    "spring-other": "Spring (прочие функции)",
                    "gl": "gl — OpenGL API",
                    "vfs": "VFS",
                    "rmlui-global": "RmlUi — глобальные функции",
                    "rmlui-element": "RmlUi.Element",
                    "rmlui-context": "RmlUi.Context",
                    "rmlui-document": "RmlUi.Document",
                    "rmlui-forms": "RmlUi — формы и элементы",
                    "rmlui-misc": "RmlUi — прочие классы",
                    "rmlui-eventlistener": "RmlUi.EventListener",
                    "rmlui-vectors": "RmlUi.Vector2f / Vector2i",
                    "script": "Script",
                    "encoding": "Encoding",
                    "math": "math (расширения)",
                    "table": "table (расширения)",
                    "debug": "debug (расширения)",
                    "tracy": "tracy",
                    "luafont": "LuaFont",
                    "vbo": "VBO",
                    "vao": "VAO",
                }
                base = fname[:-3] if fname.endswith(".md") else fname
                if base.startswith("gl-"):
                    base_title = "gl — OpenGL API"
                elif base.startswith("vfs-"):
                    base_title = "VFS"
                else:
                    base_title = title_map.get(base, base.replace("-", " ").title())
                if len(chunk) > 1 or base.startswith(("gl-", "vfs-")):
                    title = f"{base_title} — {range_label(chunk)}"
                else:
                    title = base_title
            # Page content
            page: list[str] = [HEADER, f"# {title}", ""]
            if idx == 0 or len(chunks) > 1:
                if kind == "category":
                    page.append(CATEGORY_TITLES[key][1])
                    page.append("")
                elif key == "spring-unitscript":
                    page.append("Таблица `Spring.UnitScript` доступна только в синхронизированных контекстах LuaRules/LuaGaia. Подробное руководство — в разделе [Анимации и Unit Scripts](../../animations/index.md).")
                    page.append("")
                elif key == "spring-movectrl":
                    page.append("Таблица `Spring.MoveCtrl` доступна в синхронизированных контекстах LuaRules/LuaGaia. См. [Передвижение](../../movement/index.md).")
                    page.append("")
                elif key == "spring-unitrendering" or key == "spring-featurerendering":
                    page.append("Таблица доступна только в unsynced-контексте LuaRules. См. [Рендеринг](../../rendering/index.md).")
                    page.append("")
                elif key == "gl":
                    page.append("Публичный Lua OpenGL API. Подробное руководство — [OpenGL API](../../rendering/opengl-api.md).")
                    page.append("")
                elif key == "rmlui":
                    page.append("Lua API RmlUi (Sol2 bindings), доступно только в `LuaUI`. См. [RmlUi](../../user-interface/rmlui.md).")
                    page.append("")
                elif key == "vfs":
                    page.append("Файловый API VFS. См. [VFS и файловые форматы](../../file-formats/vfs.md).")
                    page.append("")
            page.append(f"Страниц в группе: {len(chunks)}; функций на странице: {len(chunk)}.")
            page.append("")
            if len(chunks) > 1:
                others = []
                for j, (ofname, ochunk) in enumerate(chunks):
                    if j == idx:
                        continue
                    orel = rel.rsplit("/", 1)[0] + "/" + ofname if "/" in rel else ofname
                    others.append(f"[{range_label(ochunk)}]({link_from(rel, orel)})")
                page.append("Другие страницы группы: " + " · ".join(others))
                page.append("")
            page.append("---")
            page.append("")
            for fn in chunk:
                anchor_to_page[fn_anchor(fn)] = rel
                fn_to_page.setdefault(fn["name"], rel)
                page.append(render_function_entry(fn))
                page.append("---")
                page.append("")
            write(rel, "\n".join(page))
            generated_pages.append((rel, title, "lua-api"))
            group_pages[(kind, key)].append((rel, title, len(chunk)))

    # Category index pages
    for cat in ["synced-read", "synced-control", "unsynced-read", "unsynced-control"]:
        items = sorted(groups.get(("category", cat), []), key=lambda f: (f["name"].lower(), f.get("overload_index", 0)))
        rel = f"lua-api/{cat}/index.md"
        title, descr = CATEGORY_TITLES[cat]
        page = [HEADER, f"# {title}", "", descr, ""]
        page.append("Это справочная страница. Если вы только начинаете, сначала прочитайте [Lua и контексты выполнения](../../lua/index.md), затем откройте практические руководства по [Gadgets](../../gadgets/index.md) или [Widgets](../../widgets/index.md).")
        page.append("")
        page.append(f"**Найдено записей:** {len(items)} (уникальных имён: {len(set(f['name'] for f in items))}).")
        page.append("")
        page.append("Контексты в таблице сокращены: `R:S` — LuaRules synced, `R:U` — LuaRules unsynced, `G:S` — LuaGaia synced, `G:U` — LuaGaia unsynced, `UI` — LuaUI, `Menu` — LuaMenu, `Intro` — LuaIntro. Полные условия и регистрации указаны в карточках функций; технические ссылки на C++ спрятаны в закрытый блок «Технические подробности и источники».")
        page.append("")
        page.append("## Страницы")
        page.append("")
        page.append("| Страница | Диапазон | Функций |")
        page.append("|---|---|---:|")
        for prel, ptitle, cnt in group_pages.get(("category", cat), []):
            plink = link_from(rel, prel)
            page.append(f"| [{ptitle}]({plink}) | {ptitle.split('—')[-1].strip() if '—' in ptitle else ptitle} | {cnt} |")
        page.append("")
        page.append("## Алфавитный указатель")
        page.append("")
        page.append("| Функция | Контексты | Страница |")
        page.append("|---|---|---|")
        for fn in items:
            anc = fn_anchor(fn)
            prel = anchor_to_page.get(anc, rel)
            link = link_from(rel, prel, anc)
            suffix = f" (перегрузка {fn['overload_index']+1})" if fn.get("overload_index", 0) > 0 else ""
            page.append(f"| [{code(fn['name'])}]({link}){suffix} | {fmt_contexts_short(fn.get('contexts', []))} | [{prel.split('/')[-1]}]({link_from(rel, prel)}) |")
        page.append("")
        write(rel, "\n".join(page))
        generated_pages.append((rel, title, "lua-api"))

    # Call-outs index + globals
    callout_items = groups.get(("callout", "globals"), [])
    rel = "lua-api/call-outs/index.md"
    page = [HEADER, "# Call-outs (вызовы движка из Lua)", ""]
    page.append(
        "**Call-out** — функция движка, которую вызывает Lua-код (в противоположность **call-in**, который вызывает движок). "
        "В Recoil Engine большинство call-out'ов сгруппированы в таблицы `Spring`, `VFS`, `gl`, `RmlUi`, `Script`, `Encoding`, `math` и др. "
        "Ниже — навигация по категориям и отдельная страница для глобальных функций, не входящих в таблицы."
    )
    page.append("")
    page.append("| Раздел | Описание |")
    page.append("|---|---|")
    for cat in ["synced-read", "synced-control", "unsynced-read", "unsynced-control"]:
        t, d = CATEGORY_TITLES[cat]
        page.append(f"| [{t}]({link_from(rel, f'lua-api/{cat}/index.md')}) | {d} |")
    page.append(f"| [Пространства имён]({link_from(rel, 'lua-api/namespaces/index.md')}) | `Spring.MoveCtrl`, `Spring.UnitScript`, `Spring.UnitRendering`, `VFS`, `gl`, `RmlUi`, `Script`, `Encoding`, `math`, `debug`, ... |")
    page.append(f"| [Глобальные call-outs]({link_from(rel, 'lua-api/call-outs/globals.md')}) | `CallAsTeam`, `SendToUnsynced` и другие функции глобального пространства имён. |")
    page.append(f"| [Алфавитный указатель API]({link_from(rel, 'lua-api/api-index/index.md')}) | Все функции по алфавиту. |")
    page.append("")
    page.append("## Глобальные функции")
    page.append("")
    page.append(f"Список: [{len(callout_items)} глобальных функций]({link_from(rel, 'lua-api/call-outs/globals.md')}).")
    page.append("")
    if callout_items:
        page.append("| Функция | Контексты |")
        page.append("|---|---|")
        for fn in sorted(callout_items, key=lambda f: f["name"].lower()):
            prec = "lua-api/call-outs/globals.md"
            page.append(f"| [{code(fn['name'])}]({link_from(rel, prec, fn_anchor(fn))}) | {fmt_contexts(fn.get('contexts', []))} |")
        page.append("")
    page.append("Примечание: в исходных doc-комментариях `CallAsTeam` и `SendToUnsynced` подписаны как `Spring.CallAsTeam` / `SyncedCallins.SendToUnsynced`, однако фактическая регистрация в `CSyncedLuaHandle::Init` / `CUnsyncedLuaHandle::Init` добавляет их в глобальную таблицу (`_G`). См. [Lua API: контексты и расхождения](../../lua/sandboxing-security.md).")
    page.append("")
    page.append("## Связанные материалы")
    page.append("")
    page.append("- [Курс Lua и контексты выполнения](../../lua/index.md)")
    page.append("- [Synced и unsynced](../../lua/synced-vs-unsynced.md)")
    page.append("- [Gadgets](../../gadgets/index.md) · [Widgets](../../widgets/index.md)")
    page.append("")
    write(rel, "\n".join(page))
    generated_pages.append((rel, "Call-outs (вызовы движка из Lua)", "lua-api"))

    # Namespace index and spring overview
    rel = "lua-api/namespaces/index.md"
    page = [HEADER, "# Пространства имён и таблицы Lua API", ""]
    page.append("Ниже перечислены все таблицы, пространства имён, классы, псевдонимы и перечисления, обнаруженные в doc-комментариях и регистрационных таблицах движка.")
    page.append("")
    page.append("## Таблицы и пространства имён")
    page.append("")
    page.append("| Пространство имён | Функций | Констант/полей | Контексты |")
    page.append("|---|---:|---:|---|")
    ns_entries: dict[str, dict[str, Any]] = {}
    for (kind, key), pages_list in sorted(group_pages.items()):
        if kind != "namespace":
            continue
        count = sum(c for _, _, c in pages_list)
        ns_entries[key] = {"pages": pages_list, "count": count}
    constant_counts = {n["namespace"]: n["count"] for n in constants["namespaces"]}
    table_fields = {}
    for t in constants.get("tables", []):
        table_fields[t["name"]] = len(t.get("fields", []))
    for t in lua_api["tables"]:
        if t["name"] == "gl" or t["name"] == "VFS":
            continue

    def ns_link(key: str) -> str:
        pages_list = ns_entries.get(key, {}).get("pages", [])
        if not pages_list:
            return ""
        return link_from(rel, pages_list[0][0])

    # Spring overview row
    spring_root = sum(len(groups.get(("category", c), [])) for c in CATEGORY_TITLES)
    spring_root += sum(len(groups.get(("namespace", k), [])) for k in ["spring-movectrl", "spring-unitscript", "spring-unitrendering", "spring-featurerendering", "spring-other"])
    page.append(f"| [{code('Spring')}]({link_from(rel, 'lua-api/namespaces/spring.md')}) | {spring_root} | 0 | все контексты (см. категории) |")
    for key, info in sorted(ns_entries.items()):
        title = key
        if key == "spring-movectrl":
            title = "Spring.MoveCtrl"
        elif key == "spring-unitscript":
            title = "Spring.UnitScript"
        elif key == "spring-unitrendering":
            title = "Spring.UnitRendering"
        elif key == "spring-featurerendering":
            title = "Spring.FeatureRendering"
        elif key == "spring-other":
            title = "Spring (прочие)"
        elif key.startswith("rmlui"):
            title = "RmlUi" if key in ("rmlui", "rmlui-global") else "RmlUi / " + key.split("-", 1)[1]
        elif key.startswith("gl"):
            title = "gl (OpenGL)"
        elif key.startswith("vfs"):
            title = "VFS"
        elif key.startswith("other-"):
            title = key[6:]
        else:
            title = key
        first_rel = info["pages"][0][0]
        contexts = sorted({c for fn in groups.get(("namespace", key), []) for c in fn.get("contexts", [])})
        page.append(f"| [{code(title)}]({link_from(rel, first_rel)}) | {info['count']} | {constant_counts.get(title, 0)} | {fmt_contexts(contexts)} |")
    page.append("")
    page.append("## Константы и перечисления")
    page.append("")
    page.append(f"Полный справочник: [Константы Lua API](../constants/index.md). Машинно-читаемый индекс: `inventory/constants.json`.")
    page.append("")
    page.append("| Пространство имён | Констант | Контексты |")
    page.append("|---|---:|---|")
    for ns in constants["namespaces"]:
        ns_slug = slugify(ns["namespace"])
        if len(ns["constants"]) <= 120:
            target = f"lua-api/constants/{ns_slug}.md"
        else:
            target = f"lua-api/constants/{ns_slug}-01.md"
        page.append(f"| [{code(ns['namespace'])}]({link_from(rel, target)}) | {ns['count']} | {fmt_contexts(ns['contexts'])} |")
    page.append("")
    page.append("## Классы и типы")
    page.append("")
    page.append("| Класс | Базовые классы | Полей | Источник |")
    page.append("|---|---|---:|---|")
    for cls in lua_api["classes"]:
        src = cls.get("source", {})
        su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
        page.append(f"| {code(cls['name'])} | {', '.join(code(b) for b in cls.get('bases', [])) or '—'} | {len(cls.get('fields', []))} | {su} |")
    page.append("")
    if lua_api.get("aliases"):
        page.append("## Псевдонимы типов")
        page.append("")
        page.append("| Псевдоним | Описание | Источник |")
        page.append("|---|---|---|")
        for al in lua_api["aliases"]:
            src = al.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            desc = (al.get("description") or al.get("raw") or "").strip().replace("\n", " ")
            if len(desc) > 180:
                desc = desc[:177] + "..."
            page.append(f"| {code(al['name'])} | {esc_cell(desc)} | {su} |")
        page.append("")
    if lua_api.get("enums"):
        page.append("## Перечисления")
        page.append("")
        page.append("| Enum | Описание | Источник |")
        page.append("|---|---|---|")
        for en in lua_api["enums"]:
            src = en.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            desc = (en.get("description") or "").strip().replace("\n", " ")
            if len(desc) > 180:
                desc = desc[:177] + "..."
            page.append(f"| {code(en['name'])} | {esc_cell(desc)} | {su} |")
        page.append("")
    write(rel, "\n".join(page))
    generated_pages.append((rel, "Пространства имён и таблицы Lua API", "lua-api"))

    # Spring namespace overview
    rel = "lua-api/namespaces/spring.md"
    page = [HEADER, "# Таблица Spring", ""]
    page.append("Таблица `Spring` — основное пространство имён call-out'ов движка. Функции распределены по категориям в зависимости от модуля регистрации; вложенные таблицы вынесены на отдельные страницы.")
    page.append("")
    page.append("## Категории функций `Spring.*`")
    page.append("")
    page.append("| Категория | Описание | Функций |")
    page.append("|---|---|---:|")
    for cat in CATEGORY_TITLES:
        n = len(groups.get(("category", cat), []))
        t, d = CATEGORY_TITLES[cat]
        page.append(f"| [{t}]({link_from(rel, f'lua-api/{cat}/index.md')}) | {d} | {n} |")
    page.append("")
    page.append("## Вложенные таблицы")
    page.append("")
    page.append("| Таблица | Описание | Функций |")
    page.append("|---|---|---:|")
    nested = [
        ("spring-movectrl", "Spring.MoveCtrl", "Ручное управление движением юнита (`CScriptMoveType`), только synced."),
        ("spring-unitscript", "Spring.UnitScript", "API Lua Unit Scripts: анимация pieces, вызовы call-in'ов, только synced."),
        ("spring-unitrendering", "Spring.UnitRendering", "Управление LOD, материалами и кастомной отрисовкой юнитов, только LuaRules unsynced."),
        ("spring-featurerendering", "Spring.FeatureRendering", "Управление LOD, материалами и кастомной отрисовкой features, только LuaRules unsynced."),
        ("spring-other", "Spring (прочие функции)", "Функции, зарегистрированные вне основных модулей."),
    ]
    for key, title, descr in nested:
        pgs = ns_entries.get(key, {}).get("pages", [])
        if not pgs:
            continue
        count = ns_entries[key]["count"]
        page.append(f"| [{code(title)}]({link_from(rel, pgs[0][0])}) | {descr} | {count} |")
    page.append("")
    page.append("## Константы")
    page.append("")
    page.append("Константы `Spring.ALL_UNITS`, `Spring.MY_UNITS`, `Spring.ALLY_UNITS`, `Spring.ENEMY_UNITS` и указатели на вложенные таблицы (`Spring.MoveCtrl`, `Spring.UnitScript`, `Spring.UnitRendering`, `Spring.FeatureRendering`) описаны в [справочнике констант](../constants/spring.md).")
    page.append("")
    page.append(f"Все функции `Spring.*` в алфавитном порядке см. в [общем указателе API](../api-index/index.md).")
    page.append("")
    write(rel, "\n".join(page))
    generated_pages.append((rel, "Таблица Spring", "lua-api"))

    # Global callouts page
    globals_rel = "lua-api/call-outs/globals.md"
    if callout_items:
        # ensure page title/header overwritten with structured content (currently rendered raw chunks)
        page = [HEADER, "# Глобальные call-outs", ""]
        page.append("Функции, доступные в глобальном пространстве имён Lua (не внутри таблицы `Spring`).")
        page.append("")
        for fn in sorted(callout_items, key=lambda f: f["name"].lower()):
            page.append(render_function_entry(fn))
            page.append("---")
            page.append("")
        write(globals_rel, "\n".join(page))
        # callouts index links to this page; good
    else:
        write("lua-api/call-outs/globals.md", HEADER + "# Глобальные call-outs\n\nНет данных.\n")

    # API alphabetical index split by first letter
    api_index_dir = "lua-api/api-index"
    by_letter: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for fn in functions:
        if fn.get("kind") == "callin":
            # Call-ins have their own alphabetical index under call-ins/index.md.
            continue
        ch = fn["name"][0].upper()
        if not ch.isalpha() or not ch.isascii():
            ch = "OTHER"
        by_letter[ch].append(fn)
    # Remove previously generated letter pages (the directory is entirely generated).
    api_index_abs = ROOT / "docs" / api_index_dir
    if api_index_abs.exists():
        for old in api_index_abs.glob("*.md"):
            old.unlink()
    rel_index = f"{api_index_dir}/index.md"
    callable_total = sum(1 for f in functions if f.get("kind") != "callin")
    page = [HEADER, "# Алфавитный указатель Lua API", ""]
    page.append(f"Всего записей: **{callable_total}** (call-out'ы и методы, включая перегрузки; call-in'ы — см. [отдельный указатель](../call-ins/index.md)). Уникальных имён в справочнике: **{lua_api['stats']['unique_names']}**.")
    page.append("")
    page.append("Указатель разбит по первой букве имени. Для каждой функции указаны тип, контексты и ссылка на подробное описание.")
    page.append("")
    page.append("| Буква | Записей | Страница |")
    page.append("|---|---:|---|")
    for letter in sorted(by_letter):
        items = by_letter[letter]
        fname = f"{letter.lower()}.md"
        page.append(f"| {letter} | {len(items)} | [{fname}]({link_from(rel_index, f'{api_index_dir}/{fname}')}) |")
    page.append("")
    write(rel_index, "\n".join(page))
    generated_pages.append((rel_index, "Алфавитный указатель Lua API", "lua-api"))
    for letter, items in sorted(by_letter.items()):
        fname = f"{letter.lower()}.md"
        rel = f"{api_index_dir}/{fname}"
        page = [HEADER, f"# Указатель API: {letter}", "", f"[← Назад к указателю](index.md)", ""]
        page.append("| Функция | Тип | Контексты | Описание |")
        page.append("|---|---|---|---|")
        for fn in sorted(items, key=lambda f: (f["name"].lower(), f.get("overload_index", 0))):
            anc = fn_anchor(fn)
            target = anchor_to_page.get(anc, "")
            link = link_from(rel, target, anc) if target else code(fn["name"])
            if not target:
                continue
            label = code(fn["name"]) + (f" ({fn['overload_index']+1})" if fn.get("overload_index", 0) > 0 else "")
            first_line = (fn.get("description") or "").strip().split("\n", 1)[0]
            if len(first_line) > 100:
                first_line = first_line[:97] + "..."
            page.append(f"| [{label}]({link}) | {fn.get('kind','')} | {fmt_contexts_short(fn.get('contexts', []))} | {esc_cell(first_line)} |")
        page.append("")
        write(rel, "\n".join(page))
        generated_pages.append((rel, f"Указатель API: {letter}", "lua-api"))

    # Constants pages
    const_rel_index = "lua-api/constants/index.md"
    page = [HEADER, "# Константы и перечисления Lua API", ""]
    page.append(f"Всего задокументировано констант и полей таблиц: **{constants['stats']['constants_documented']}** в **{constants['stats']['namespaces']}** пространствах имён. Машинно-читаемый индекс: `inventory/constants.json`.")
    page.append("")
    page.append("| Пространство имён | Констант | Контексты | Страницы |")
    page.append("|---|---:|---|---|")
    for ns in constants["namespaces"]:
        slug = slugify(ns["namespace"])
        items = sorted(ns["constants"], key=lambda x: x["name"].lower())
        chunks = split_chunks(items, 120)
        if len(chunks) <= 1:
            prel = f"lua-api/constants/{slug}.md"
            links = f"[{ns['namespace']}]({link_from(const_rel_index, prel)})"
            pages_for_ns = [(prel, items)]
        else:
            pages_for_ns = []
            parts = []
            for i, ch in enumerate(chunks):
                prel = f"lua-api/constants/{slug}-{i+1:02d}.md"
                pages_for_ns.append((prel, ch))
                parts.append(f"[{i+1}]({link_from(const_rel_index, prel)})")
            links = f"{code(ns['namespace'])}: " + ", ".join(parts)
        page.append(f"| {code(ns['namespace'])} | {ns['count']} | {fmt_contexts(ns['contexts'])} | {links} |")
        for prel, ch in pages_for_ns:
            title = f"Константы {ns['namespace']}"
            if len(chunks) > 1:
                title += f" ({ch[0]['name']} — {ch[-1]['name']})"
            p = [HEADER, f"# {title}", ""]
            p.append(f"[← Все пространства имён](index.md) · Контексты: {fmt_contexts(ns['contexts'])}")
            p.append("")
            p.append("| Константа | Тип | Значение / выражение | Описание | Источник |")
            p.append("|---|---|---|---|---|")
            for c in ch:
                val = c.get("valueHint")
                val_s = code(val) if val else "—"
                src = c.get("source", {})
                su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
                p.append(f"| {code(c['name'])} | {code(c['type'])} | {val_s} | {esc_cell(c.get('description',''))} | {su} |")
            p.append("")
            p.append("*Значения приведены как выражения C++/литералы из doc-комментариев и регистрации; часть значений вычисляется во время выполнения (например, `Engine.version`, `Game.mapSizeX`).*")
            p.append("")
            write(prel, "\n".join(p))
            generated_pages.append((prel, title, "lua-api"))
    write(const_rel_index, "\n".join(page))
    generated_pages.append((const_rel_index, "Константы и перечисления Lua API", "lua-api"))

    # Call-ins pages
    callins_dir = "lua-api/call-ins"
    ci_items = callins["callins"]
    by_class: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for c in ci_items:
        by_class[c.get("class", "Callins")].append(c)
    ci_index_rel = f"{callins_dir}/index.md"
    ci_pages: list[tuple[str, str, int]] = []
    ci_anchor_to_page: dict[str, str] = {}

    def write_callin_chunk(rel: str, title: str, items: list[dict[str, Any]], intro: str = ""):
        p = [HEADER, f"# {title}", ""]
        if intro:
            p.append(intro)
            p.append("")
        p.append(f"Записей на странице: {len(items)}.")
        p.append("")
        p.append("---")
        p.append("")
        for c in sorted(items, key=lambda x: (x.get("event", x["name"]).lower(), x.get("overload_index", 0))):
            entry = dict(c)
            entry["kind"] = "callin"
            p.append(render_callin_entry(entry))
            p.append("---")
            p.append("")
        write(rel, "\n".join(p))
        generated_pages.append((rel, title, "lua-api"))

    # Callins class chunks
    base_callins = sorted(by_class.get("Callins", []), key=lambda c: (c["event"].lower(), c.get("overload_index", 0)))
    chunks = split_chunks(base_callins, 55)
    for i, ch in enumerate(chunks):
        rel = f"{callins_dir}/callins-{i+1:02d}.md"
        title = f"Callins (базовые события Lua handle) — {ch[0]['event']} … {ch[-1]['event']}"
        write_callin_chunk(rel, title, ch)
        ci_pages.append((rel, title, len(ch)))
        for c in ch:
            ci_anchor_to_page[fn_anchor(c)] = rel

    # Other classes
    for cls, fname, title in [
        ("SyncedCallins", "synced-callins.md", "SyncedCallins — синхронизированные call-in'ы"),
        ("UnsyncedCallins", "unsynced-callins.md", "UnsyncedCallins — несинхронизированные call-in'ы"),
        ("Menu", "menu-intro-ui.md", "Menu / Intro / UI call-in'ы"),
        ("Intro", None, None),
        ("UI", None, None),
    ]:
        if cls in ("Intro", "UI"):
            continue
        items = by_class.get(cls, [])
        if cls == "Menu":
            items = by_class.get("Menu", []) + by_class.get("Intro", []) + by_class.get("UI", [])
        if not items:
            continue
        rel = f"{callins_dir}/{fname}"
        write_callin_chunk(rel, title, items)
        ci_pages.append((rel, title, len(items)))
        for c in items:
            ci_anchor_to_page[fn_anchor(c)] = rel

    # unit script callins page
    uscs = callins.get("unit_script_callins", [])
    if uscs:
        rel = f"{callins_dir}/unit-script-callins.md"
        p = [HEADER, "# Unit Script call-in'ы", ""]
        p.append("Имена call-in'ов Lua Unit Scripts, извлечённые из `rts/Sim/Units/Scripts/LuaScriptNames.cpp` (таблица `scriptNames` / `CLuaUnitScriptNames`). Подробное описание аргументов, момента вызова и примеры см. в [Анимации и Unit Scripts → Call-in'ы](../../animations/events-callins.md).")
        p.append("")
        p.append("| Call-in | Enum | Контексты | Источник |")
        p.append("|---|---|---|---|")
        for u in uscs:
            src = u.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            p.append(f"| {code(u['name'])} | {code(u['enum'])} | {fmt_contexts(u.get('contexts', []))} | {su} |")
        p.append("")
        write(rel, "\n".join(p))
        generated_pages.append((rel, "Unit Script call-in'ы", "lua-api"))
        ci_pages.append((rel, "Unit Script call-in'ы", len(uscs)))

    # call-ins index
    p = [HEADER, "# Call-ins (события движка в Lua)", ""]
    p.append("**Call-in** — функция Lua, которую вызывает движок в ответ на событие (в отличие от **call-out** — функции движка, вызываемой из Lua). Call-in'ы определяются как глобальные функции в соответствующем Lua-контексте; если функция не определена, событие игнорируется.")
    p.append("")
    p.append("Классы из doc-комментариев:")
    p.append("")
    p.append("| Класс | Где реализован | Контексты |")
    p.append("|---|---|---|")
    p.append(f"| `Callins` | `CLuaHandle` (rts/Lua/LuaHandle.cpp) | {fmt_contexts(['rules.synced','rules.unsynced','gaia.synced','gaia.unsynced','ui','menu','intro'])} |")
    p.append(f"| `SyncedCallins` | `CSyncedLuaHandle` (rts/Lua/LuaHandleSynced.cpp) | {fmt_contexts(['rules.synced','gaia.synced'])} |")
    p.append(f"| `UnsyncedCallins` | `CUnsyncedLuaHandle` (rts/Lua/LuaHandleSynced.cpp) | {fmt_contexts(['rules.unsynced','gaia.unsynced'])} |")
    p.append(f"| `Menu` / `Intro` / `UI` | `CLuaMenu`, `CLuaIntro`, `CLuaUI` | menu / intro / ui |")
    p.append("")
    p.append("> Примечание: принадлежность к классу `Callins` означает, что событие объявлено в базовом `CLuaHandle`; для synced-контекстов фактически срабатывают только синхронизированные события (движок регистрирует клиентов событий с учётом synced/unsynced). Подробности жизненного цикла и частоты вызовов см. в разделах [Lua → контексты](../../lua/contexts-overview.md), [Widgets](../../widgets/lifecycle.md) и [Gadgets](../../gadgets/lifecycle.md).")
    p.append("")
    p.append("## Страницы справочника")
    p.append("")
    p.append("| Страница | Записей |")
    p.append("|---|---:|")
    for prel, ptitle, cnt in ci_pages:
        p.append(f"| [{ptitle}]({link_from(ci_index_rel, prel)}) | {cnt} |")
    p.append("")
    p.append("## Алфавитный указатель call-in'ов")
    p.append("")
    p.append("| Call-in | Класс | Контексты | Страница |")
    p.append("|---|---|---|---|")
    for c in sorted(ci_items, key=lambda x: (x["name"].lower(), x.get("overload_index", 0))):
        anc = fn_anchor(c)
        prel = ci_anchor_to_page.get(anc, "")
        link = link_from(ci_index_rel, prel, anc) if prel else code(c["name"])
        suffix = f" ({c['overload_index']+1})" if c.get("overload_index", 0) > 0 else ""
        p.append(f"| [{code(c['name'])}]({link}){suffix} | {c.get('class','')} | {fmt_contexts_short(c.get('contexts', []))} | [{prel.split('/')[-1]}]({link_from(ci_index_rel, prel)}) |")
    p.append("")
    p.append("## Unit Script call-in'ы")
    p.append("")
    p.append(f"Отдельный список из {len(uscs)} имён: [unit-script-callins.md](unit-script-callins.md).")
    p.append("")
    p.append("## Связанные материалы")
    p.append("")
    p.append("- [Курс Lua и контексты выполнения](../../lua/index.md)")
    p.append("- [Gadgets → жизненный цикл](../../gadgets/lifecycle.md)")
    p.append("- [Widgets → жизненный цикл](../../widgets/lifecycle.md)")
    p.append("- [Анимации: call-in'ы Unit Scripts](../../animations/events-callins.md)")
    p.append("")
    write(ci_index_rel, "\n".join(p))
    generated_pages.append((ci_index_rel, "Call-ins (события движка в Lua)", "lua-api"))

    # Lua API landing page
    rel = "lua-api/index.md"
    p = [HEADER, "# Справочник Lua API", ""]
    p.append(f"Справочник построен по исходникам Recoil Engine **{ENGINE_VERSION}** (commit `{ENGINE_COMMIT[:10]}`). Он отвечает на вопрос «какие функции доступны и как их вызывать», а практические уроки — на вопрос «как собрать из них игру».")
    p.append("")
    p.append("## Что такое Lua API")
    p.append("")
    p.append("**Lua API** — это набор функций и таблиц, которые движок предоставляет игре. Игровой код на Lua вызывает их, чтобы прочитать состояние мира или изменить его: создать юнита, выдать команду, получить ресурсы, нарисовать HUD или воспроизвести звук.")
    p.append("")
    p.append("Есть два встречных направления вызовов:")
    p.append("")
    p.append("- **Call-out** — функция движка, которую вызывает ваш Lua-код: `Spring.CreateUnit(...)`, `Spring.GetTeamResources(...)`, `gl.Text(...)`.")
    p.append("- **Call-in** — функция вашего Lua-кода, которую вызывает движок при событии: `GameFrame`, `UnitCreated`, `DrawScreen`.")
    p.append("")
    p.append("## Зачем это нужно")
    p.append("")
    p.append("Например, чтобы показать запас металла в HUD, виджет читает `Spring.GetTeamResources(teamID, \"metal\")`. Чтобы выдать игроку стартового юнита, synced-гаджет вызывает `Spring.CreateUnit(...)`. Точные имена, аргументы и контексты выполнения — в карточках этого справочника.")
    p.append("")
    p.append("## Как искать нужную функцию")
    p.append("")
    p.append("1. Если знаете имя — откройте [алфавитный указатель](api-index/index.md) или используйте поиск по сайту.")
    p.append("2. Если знаете задачу — начните с [synced/unsynced категорий](call-outs/index.md) или [пространств имён](namespaces/index.md).")
    p.append("3. Если нужна реакция на событие — смотрите [call-in'ы](call-ins/index.md).")
    p.append("4. Если нужны готовые рецепты — перейдите в [Cookbook](../cookbook/index.md) и [Руководства](../tutorials/index.md).")
    p.append("")
    p.append("## Как читать карточку функции")
    p.append("")
    p.append("Каждая карточка устроена одинаково:")
    p.append("")
    p.append("- **Назначение** — краткое объяснение из doc-комментария (или пометка об его отсутствии).")
    p.append("- **Сигнатура**, **Аргументы**, **Возвращаемые значения** — контракт вызова; типы и значения по умолчанию берутся из doc-аннотаций и `luaL_opt*`.")
    p.append("- **Контекст выполнения** — где функция реально зарегистрирована: LuaRules, LuaGaia, LuaUI, LuaMenu, LuaIntro, synced/unsynced.")
    p.append("- **Ограничения и примечания** — deprecated, перегрузки, отсутствие doc-комментария.")
    p.append("- **Практический пример** — шаблон вызова, сформированный из сигнатуры; он не является runtime-тестом и требует подстановки реальных значений.")
    p.append("- **Технические подробности и источники** — закрытый блок `??? info` со ссылками на C++ файлы и строки pinned commit.")
    p.append("")
    p.append("!!! tip \"Главное о контекстах\"")
    p.append("    Одна и та же функция может быть доступна в нескольких окружениях. В synced-коде нельзя вызывать UI-функции и наоборот. Перед использованием проверьте строку **Контекст выполнения** и при необходимости сверьтесь с [Synced и unsynced](../lua/synced-vs-unsynced.md).")
    p.append("")
    p.append("## Разделы")
    p.append("")
    p.append("| Раздел | Что внутри |")
    p.append("|---|---|")
    p.append(f"| [Synced Read](synced-read/index.md) | {len(groups.get(('category','synced-read'), []))} функций чтения синхронизированного состояния |")
    p.append(f"| [Synced Control](synced-control/index.md) | {len(groups.get(('category','synced-control'), []))} функций управления синхронизированным состоянием |")
    p.append(f"| [Unsynced Read](unsynced-read/index.md) | {len(groups.get(('category','unsynced-read'), []))} функций чтения клиентского состояния |")
    p.append(f"| [Unsynced Control](unsynced-control/index.md) | {len(groups.get(('category','unsynced-control'), []))} функций управления клиентом |")
    p.append(f"| [Call-outs](call-outs/index.md) | Навигация по call-out'ам и глобальным функциям |")
    p.append(f"| [Call-ins](call-ins/index.md) | {len(ci_items)} call-in'ов и {len(uscs)} call-in'ов Unit Scripts |")
    p.append(f"| [Пространства имён](namespaces/index.md) | `Spring.*` вложенные таблицы, `VFS`, `gl`, `RmlUi`, `Script`, `math`, `Encoding`, ... |")
    p.append(f"| [Константы](constants/index.md) | {constants['stats']['constants_documented']} констант и полей таблиц |")
    p.append(f"| [Алфавитный указатель](api-index/index.md) | Все функции по алфавиту |")
    p.append("")
    p.append("## Контексты выполнения")
    p.append("")
    p.append("| Контекст | Обозначение в таблицах | Где используется |")
    p.append("|---|---|---|")
    for key, label in CONTEXT_LABELS.items():
        short = CONTEXT_SHORT.get(key, key)
        purpose = {
            "rules.synced": "игровая логика, одинаково исполняемая у всех игроков",
            "rules.unsynced": "локальная часть LuaRules: ввод, эффекты, звук",
            "gaia.synced": "нейтральный Gaia-контроллер, synced",
            "gaia.unsynced": "локальная часть Gaia",
            "ui": "интерфейс игрока (LuaUI/widgets)",
            "menu": "главное меню (LuaMenu)",
            "intro": "загрузочный экран (LuaIntro)",
        }.get(key, "")
        p.append(f"| **{label}** | `{short}` | {purpose} |")
    p.append("")
    p.append("## Статистика инвентаризации")
    p.append("")
    p.append("| Показатель | Значение |")
    p.append("|---|---:|")
    st = lua_api["stats"]
    p.append(f"| Записей функций (с перегрузками) | {st['functions']} |")
    p.append(f"| Уникальных имён функций | {st['unique_names']} |")
    p.append(f"| Call-out'ов | {st['callables']} |")
    p.append(f"| Методов классов | {st['methods']} |")
    p.append(f"| Call-in'ов | {st['callins']} |")
    p.append(f"| Функций с перегрузками | {st['overloaded_names']} |")
    p.append(f"| Зарегистрированных функций без doc-комментария | {st.get('undocumented_registered_callables', 0)} |")
    p.append(f"| Классов / таблиц / псевдонимов / enum'ов | {st['classes']} / {st['tables']} / {st['aliases']} / {st['enums']} |")
    p.append("")
    p.append("## Связанные материалы")
    p.append("")
    p.append("- [Курс Lua и контексты выполнения](../lua/index.md) — как устроены окружения и как писать код.")
    p.append("- [Gadgets](../gadgets/index.md) и [Widgets](../widgets/index.md) — практические обработчики событий.")
    p.append("- [Cookbook](../cookbook/index.md) — типовые рецепты на Lua.")
    p.append("- [Ограничения и статусы достоверности](../introduction/capabilities-and-limitations.md).")
    p.append("")
    p.append("??? info \"Источники и проверка достоверности\"")
    p.append(f"    - Справочник сгенерирован из `inventory/lua-api.json`, `inventory/callins.json` и `inventory/constants.json` по исходникам Recoil Engine `{ENGINE_VERSION}` (commit `{ENGINE_COMMIT}`).")
    p.append("    - **Контексты** выведены из фактических регистраций в `PushEntries`/`Init` C++; `LuaMenu` и `LuaIntro` получают ограниченный набор функций через wrapper-функции.")
    p.append("    - **Статус `VERIFIED_SOURCE`** означает, что функция найдена в зарегистрированных C++ таблицах pinned commit. `VERIFIED_RUNTIME` выставляется только при наличии сохранённого runtime-лога (см. `reports/runtime/`).")
    p.append("    - **Значения по умолчанию** параметров извлечены из doc-аннотаций и вызовов `luaL_opt*` в C++; если указано «—», значение не задано явно в аннотации и требует чтения реализации.")
    p.append("    - **Doc-комментарии** взяты из исходников (`/*** ... */`) и могут быть неполными; для функций без комментариев сигнатура требует проверки по C++.")
    p.append("")
    p.append('<div class="lesson-nav" markdown>')
    p.append("")
    p.append("[← Lua и контексты выполнения](../lua/index.md){ .md-button }")
    p.append("")
    p.append("[Далее: юниты →](../units/index.md){ .md-button .md-button--primary .lesson-next }")
    p.append("")
    p.append("</div>")
    p.append("")
    write(rel, "\n".join(p))
    generated_pages.append((rel, "Справочник Lua API", "lua-api"))

    # ------------------------------------------------------------------
    # Definition references
    # ------------------------------------------------------------------

    def def_reference(rel_dir: str, name: str, fields: list[dict[str, Any]], render_row, chunk_size: int = 80, intro: str = ""):
        items = sorted(fields, key=lambda x: x["name"].lower())
        chunks = split_chunks(items, chunk_size)
        index_rel = f"{rel_dir}/reference.md"
        p = [HEADER, f"# {name}: справочник параметров", ""]
        if intro:
            p.append(intro)
            p.append("")
        p.append(f"Всего параметров: **{len(items)}**. Машинно-читаемый индекс: `inventory/{name.lower() if name.isascii() else 'defs'}.json`.")
        p.append("")
        p.append("Это справочная таблица для поиска конкретного поля. Если вы только начинаете и хотите понять, как описать объект и проверить его в игре, сначала прочитайте [руководство раздела](index.md) и [первые уроки](../../tutorials/index.md).")
        p.append("")
        p.append("## Как читать справочник")
        p.append("")
        p.append("- **Поле / Тег** — имя в конфигурации или Lua-прокси; **Тип** — ожидаемый тип значения.")
        p.append("- **Доступ / Изменяемо** — вычисляемый getter или обычное поле; разрешена ли запись при включённом `editDefs`.")
        p.append("- **По умолчанию / Fallback / Scale** — значения и преобразования, извлечённые из исходников и метаданных движка; «—» означает отсутствие подтверждённого значения.")
        p.append("- **Источник** — ссылка на C++ файл и строку закреплённого коммита `bf703434...`; это техническая подробность для проверки, а не обязательный параметр.")
        p.append("")
        p.append("## Страницы справочника")
        p.append("")
        p.append("| Страница | Параметры |")
        p.append("|---|---|")
        for i, ch in enumerate(chunks):
            prel = f"{rel_dir}/reference-{i+1:02d}.md"
            p.append(f"| [{ch[0]['name']} — {ch[-1]['name']}]({link_from(index_rel, prel)}) | {len(ch)} |")
        p.append("")
        p.append("## Связанные материалы")
        p.append("")
        p.append(f"- [Руководство раздела {name}](index.md)")
        p.append("- [Определения Recoil Engine](../index.md)")
        p.append("- [Справочник Lua API](../../lua-api/index.md)")
        p.append("- [Tutorials: пошаговые уроки](../../tutorials/index.md)")
        p.append("")
        p.append('??? info "Источники и проверка достоверности"')
        p.append(f"    - Таблица сгенерирована из `inventory/{name.lower()}.json` по исходникам Recoil Engine `{ENGINE_VERSION}` (commit `{ENGINE_COMMIT}`).")
        p.append("    - Ссылки в столбце «Источник» ведут на закреплённый коммит; статус записей — `VERIFIED_SOURCE`.")
        p.append("")
        write(index_rel, "\n".join(p))
        generated_pages.append((index_rel, f"{name}: справочник параметров", "definitions"))
        for i, ch in enumerate(chunks):
            prel = f"{rel_dir}/reference-{i+1:02d}.md"
            q = [HEADER, f"# {name}: {ch[0]['name']} — {ch[-1]['name']}", "", f"[← К справочнику](reference.md)", ""]
            q.append("Сгенерированная справочная таблица; практическое руководство — [к разделу](index.md).")
            q.append("")
            q.append(render_row(ch))
            q.append("")
            q.append("*Для строк с доступом `getter` тип `function` в таблице означает регистрацию через C++ функцию: при обращении к полю в Lua возвращается значение (boolean, string, number или таблица), а не функция.*")
            q.append("")
            write(prel, "\n".join(q))
            generated_pages.append((prel, f"{name}: {ch[0]['name']} — {ch[-1]['name']}", "definitions"))

    def unitdef_table(ch: list[dict[str, Any]]) -> str:
        lines = ["| Поле | Тип | Доступ | Изменяемо (editDefs) | Устарело | C++ доступ | Источник |", "|---|---|---|---|---|---|---|"]
        for f in ch:
            src = f.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            access = f.get("access", "")
            if access == "getter":
                access_s = "getter" + (f" ({code(f['cpp_getter'])})" if f.get("cpp_getter") else "")
            elif access == "deprecated":
                access_s = "deprecated getter"
            else:
                access_s = "поле"
            lines.append(
                f"| {code(f['name'])} | {code(f['type'])} | {access_s} | {'да' if f.get('editable') and not f.get('deprecated') else 'нет'} | {'да' if f.get('deprecated') else 'нет'} | {code(f.get('cpp_access',''))} | {su} |"
            )
        return "\n".join(lines)

    def_feature_table = unitdef_table

    def weapon_tags_table(ch: list[dict[str, Any]]) -> str:
        lines = ["| Тег |internalName| Тип | По умолчанию | Fallback | Мин / Макс / Scale | Описание | Источник |", "|---|---|---|---|---|---|---|---|"]
        for t in ch:
            src = t.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            rng = []
            if t.get("minimumValue") is not None:
                rng.append(f"min {t['minimumValue']}")
            if t.get("maximumValue") is not None:
                rng.append(f"max {t['maximumValue']}")
            if t.get("scaleValue") is not None:
                rng.append(f"scale {t['scaleValue']}")
            if t.get("scaleValueString"):
                rng.append(f"scaleStr {t['scaleValueString']}")
            lines.append(
                f"| {code(t['name'])} | {code(t.get('internalName',''))} | {code(t.get('type',''))} | {code(t.get('defaultValue','—')) if t.get('defaultValue') is not None else '—'} | {code(t.get('fallbackName','')) if t.get('fallbackName') else '—'} | {esc_cell('; '.join(rng)) or '—'} | {esc_cell(t.get('description',''))} | {su} |"
            )
        return "\n".join(lines)

    def weapon_proxy_table(ch: list[dict[str, Any]]) -> str:
        lines = ["| Поле Lua `WeaponDefs[id]` | Тип | Доступ | Устарело | C++ доступ / getter | Источник |", "|---|---|---|---|---|---|"]
        for f in ch:
            src = f.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            acc = f.get("access", "")
            acc_s = (
                f"getter ({code(f['cpp_getter'])})" if f.get("cpp_getter") else ("deprecated" if f.get("deprecated") else "поле")
            )
            cpp = f.get("cpp_getter") or f.get("cpp_access", "")
            lines.append(
                f"| {code(f['name'])} | {code(f.get('type',''))} | {acc_s} | {'да' if f.get('deprecated') else 'нет'} | {code(cpp) if cpp else '—'} | {su} |"
            )
        return "\n".join(lines)

    def_reference("definitions/unitdefs", "UnitDefs", unitdefs["fields"], unitdef_table, 70,
                  intro="Поля прокси-таблицы `UnitDefs[id]`, извлечённые из `LuaUnitDefs::InitParamMap()` (rts/Lua/LuaUnitDefs.cpp). Часть полей — вычисляемые getter'ы (`ADD_FUNCTION`), остальные читаются напрямую из C++ структуры `UnitDef`; при `editDefs` поля (кроме getter'ов) можно изменять из Lua. Значения по умолчанию и парсинг тегов см. в `rts/Sim/Units/UnitDef.cpp` и `UnitDefHandler.cpp`. Руководство: [UnitDefs](index.md).")
    # Fix inventory link name for unitdefs
    # (written inline above; adjust line in file)
    pth = ROOT / "docs/definitions/unitdefs/reference.md"
    if pth.exists():
        pth.write_text(pth.read_text(encoding="utf-8").replace("inventory/unitdefs.json", "inventory/unitdefs.json"), encoding="utf-8")

    def_reference("definitions/weapondefs", "WeaponDefs", list(weapondefs["tags"].values()), weapon_tags_table, 45,
                  intro="Теги `WeaponDefs` из `WEAPONTAG`/`WEAPONDUMMYTAG` (rts/Sim/Weapons/WeaponDef.cpp) и метаданных, подтверждённых `spring --list-def-tags` официального бинарника 2026.11.11. `internalName` — имя C++ поля/тега; внешнее имя в Lua/конфиге указано в первом столбце. `scaleValue`/`scaleValueString` показывают преобразование значения при загрузке. Отдельная таблица ниже — поля Lua-прокси `WeaponDefs[id]`.")
    # Append Lua proxy reference as extra page
    wp_proxy_items = weapondefs["lua_proxy_fields"]
    wp_chunks = split_chunks(sorted(wp_proxy_items, key=lambda x: x["name"].lower()), 70)
    wp_index_rel = "definitions/weapondefs/reference.md"
    wp_idx_path = ROOT / "docs" / wp_index_rel
    extra = ["", "## Lua-прокси поля `WeaponDefs[id]`", ""]
    for i, ch in enumerate(wp_chunks):
        prel = f"definitions/weapondefs/reference-lua-{i+1:02d}.md"
        extra.append(f"- [{ch[0]['name']} — {ch[-1]['name']}]({link_from(wp_index_rel, prel)}) ({len(ch)} полей)")
        q = [HEADER, f"# WeaponDefs (Lua-прокси): {ch[0]['name']} — {ch[-1]['name']}", "", "[← К справочнику](reference.md)", "", weapon_proxy_table(ch), ""]
        write(prel, "\n".join(q))
        generated_pages.append((prel, f"WeaponDefs (Lua-прокси): {ch[0]['name']} — {ch[-1]['name']}", "definitions"))
    wp_idx_path.write_text(wp_idx_path.read_text(encoding="utf-8").rstrip() + "\n" + "\n".join(extra) + "\n", encoding="utf-8")

    def_reference("definitions/featuredefs", "FeatureDefs", featuredefs["fields"], def_feature_table, 70,
                  intro="Поля прокси-таблицы `FeatureDefs[id]`, извлечённые из `LuaFeatureDefs::InitParamMap()` (rts/Lua/LuaFeatureDefs.cpp). Руководство: [FeatureDefs](index.md).")
    # movedefs: combine config keys & lua fields
    def move_table(ch: list[dict[str, Any]]) -> str:
        lines = ["| Ключ | Тип | По умолчанию | Источник |", "|---|---|---|---|"]
        for f in ch:
            src = f.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            lines.append(f"| {code(f['name'])} | {code(f.get('type',''))} | {code(f.get('defaultValue','—')) if f.get('defaultValue') not in (None, '') else '—'} | {su} |")
        return "\n".join(lines)

    def move_lua_table(ch: list[dict[str, Any]]) -> str:
        lines = ["| Поле Lua (`UnitDefs[id].moveDef`) | Тип | C++ выражение | Источник |", "|---|---|---|---|"]
        for f in ch:
            src = f.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            lines.append(f"| {code(f['name'])} | {code(f.get('type',''))} | {code(f.get('cpp_expression',''))} | {su} |")
        return "\n".join(lines)

    md_index_rel = "definitions/movedefs/reference.md"
    md_items = movedefs["config_keys"]
    md_chunks = split_chunks(sorted(md_items, key=lambda x: x["name"].lower()), 40)
    p = [HEADER, "# MoveDefs: справочник параметров", ""]
    p.append("Ключи `MoveDefs` из `MoveDefHandler.cpp` (rts/Sim/MoveTypes/MoveDefHandler.cpp) и поля Lua-таблицы `UnitDefs[id].moveDef` из `MoveDefTable()` (rts/Lua/LuaUnitDefs.cpp). Машинно-читаемый индекс: `inventory/movedefs.json`. Руководство: [MoveDefs](index.md).")
    p.append("")
    p.append("| Страница | Ключи |")
    p.append("|---|---|")
    for i, ch in enumerate(md_chunks):
        prel = f"definitions/movedefs/reference-{i+1:02d}.md"
        p.append(f"| [{ch[0]['name']} — {ch[-1]['name']}]({link_from(md_index_rel, prel)}) | {len(ch)} |")
        q = [HEADER, f"# MoveDefs: {ch[0]['name']} — {ch[-1]['name']}", "", "[← К справочнику](reference.md)", "", move_table(ch), ""]
        write(prel, "\n".join(q))
        generated_pages.append((prel, f"MoveDefs: {ch[0]['name']} — {ch[-1]['name']}", "definitions"))
    p.append("")
    p.append("## Lua-поля `UnitDefs[id].moveDef`")
    p.append("")
    p.append(move_lua_table(movedefs["lua_fields"]))
    p.append("")
    write(md_index_rel, "\n".join(p))
    generated_pages.append((md_index_rel, "MoveDefs: справочник параметров", "definitions"))

    # ------------------------------------------------------------------
    # Engine configuration reference
    # ------------------------------------------------------------------
    vars_dict = engine_config["variables"]
    vars_items = sorted(vars_dict.items(), key=lambda kv: kv[0].lower())
    chunks = split_chunks(vars_items, 60)
    idx_rel = "configuration/engine-config.md"
    p = [HEADER, "# Параметры конфигурации движка", ""]
    st = engine_config["stats"]
    p.append(f"Всего переменных: **{st['merged_variables']}** (подтверждено runtime `spring --list-config-vars`: **{st['runtime_variables']}**; объявлений `CONFIG(...)` в исходниках: **{st['source_declared_variables']}**).")
    p.append("")
    if st.get("source_only"):
        p.append(f"Только в исходниках (например, отладочные/условные): {', '.join(code(x) for x in st['source_only'])}.")
        p.append("")
    p.append("Машинно-читаемый индекс: `inventory/engine-config.json`. Руководство: [Конфигурация](index.md), [springsettings.cfg](springsettings.md).")
    p.append("")
    p.append("Это справочник переменных: чтобы понять, где находится файл настроек и как его менять, начните с [руководства по конфигурации](index.md). Столбец «Источник» — техническая ссылка на C++ объявление переменной в закреплённом коммите.")
    p.append("")
    p.append("| Страница | Параметры |")
    p.append("|---|---|")
    for i, ch in enumerate(chunks):
        prel = f"configuration/engine-config-{i+1:02d}.md"
        p.append(f"| [{ch[0][0]} — {ch[-1][0]}]({link_from(idx_rel, prel)}) | {len(ch)} |")
    p.append("")
    write(idx_rel, "\n".join(p))
    generated_pages.append((idx_rel, "Параметры конфигурации движка", "configuration"))
    for i, ch in enumerate(chunks):
        prel = f"configuration/engine-config-{i+1:02d}.md"
        q = [HEADER, f"# Параметры конфигурации: {ch[0][0]} — {ch[-1][0]}", "", "[← К списку](engine-config.md)", ""]
        q.append("| Переменная | Тип | По умолчанию | Мин / Макс | Safe / Headless / Dedicated | Флаги | Описание | Источник |")
        q.append("|---|---|---|---|---|---|---|---|")
        for name, info in ch:
            defaults = info.get("defaultValue")
            def_s = code(defaults) if defaults not in (None, "") else "—"
            minmax = []
            if info.get("minimumValue") is not None:
                minmax.append(f"min {info['minimumValue']}")
            if info.get("maximumValue") is not None:
                minmax.append(f"max {info['maximumValue']}")
            shd = []
            if info.get("safemodeValue") is not None:
                shd.append(f"safe {info['safemodeValue']}")
            if info.get("headlessValue") is not None:
                shd.append(f"headless {info['headlessValue']}")
            if info.get("dedicatedValue") is not None:
                shd.append(f"dedicated {info['dedicatedValue']}")
            flags = []
            if info.get("readOnly"):
                flags.append("readOnly")
            if info.get("deprecated"):
                flags.append("deprecated")
            src = info.get("source", {})
            su = f"[{src.get('file')}:{src.get('line')}]({src.get('url')})" if src.get("url") else ""
            status = info.get("status", "")
            q.append(
                f"| {code(name)} | {code(info.get('type',''))} | {def_s} | {esc_cell('; '.join(minmax)) or '—'} | {esc_cell('; '.join(shd)) or '—'} | {', '.join(flags) or '—'} | {esc_cell(info.get('description',''))} | {su} {('('+status+')') if status=='VERIFIED_SOURCE' else ''} |"
            )
        q.append("")
        write(prel, "\n".join(q))
        generated_pages.append((prel, f"Параметры конфигурации: {ch[0][0]} — {ch[-1][0]}", "configuration"))

    # Commands reference
    idx_rel = "configuration/commands.md"
    p = [HEADER, "# Команды движка (synced и unsynced)", ""]
    p.append(f"Данные получены запуском официального бинарника {ENGINE_VERSION}: `spring --list-synced-commands` и `spring --list-unsynced-commands`. Synced-команд: **{len(commands['synced'])}**, unsynced-команд: **{len(commands['unsynced'])}**.")
    p.append("")
    p.append("| Набор | Описание | Страница |")
    p.append("|---|---|---|")
    p.append(f"| Synced commands | Выполняются в симуляции (требуют синхронизации/соответствующих прав) | [commands-synced.md](commands-synced.md) |")
    p.append(f"| Unsynced commands | Клиентские/чатовые команды UI и управления | [commands-unsynced.md](commands-unsynced.md) |")
    p.append("")
    p.append("В исходниках команды регистрируются через `SyncedActionExecutor`/`UnsyncedActionExecutor` (`rts/Game/SyncedGameCommands.cpp`, `UnsyncedGameCommands.cpp`). См. [Разработка движка → добавление команд](../engine-development/adding-game-command.md).")
    p.append("")
    p.append("## Связанные материалы")
    p.append("")
    p.append("- [Конфигурация: общая модель](index.md)")
    p.append("- [Synced и unsynced](../lua/synced-vs-unsynced.md)")
    p.append("- [Отладка и логирование](../debugging/index.md)")
    p.append("")
    write(idx_rel, "\n".join(p))
    generated_pages.append((idx_rel, "Команды движка (synced и unsynced)", "configuration"))

    for key, fname, title in [("synced", "commands-synced.md", "Synced-команды"), ("unsynced", "commands-unsynced.md", "Unsynced-команды")]:
        items = sorted(commands[key].items(), key=lambda kv: kv[0].lower())
        rel = f"configuration/{fname}"
        q = [HEADER, f"# {title}", "", "[← К списку команд](commands.md)", ""]
        q.append("| Команда | Описание | Cheat required | Аргументы |")
        q.append("|---|---|:---:|---|")
        for cmd, info in items:
            args = info.get("arguments", {}) or {}
            args_s = "; ".join(f"{code(k or '(без аргументов)')} — {esc_cell(v)}" for k, v in args.items()) if args else "—"
            q.append(
                f"| {code(info.get('command', cmd))} (`/{cmd}`) | {esc_cell(info.get('description',''))} | {'да' if info.get('cheatRequired') else 'нет'} | {args_s} |"
            )
        q.append("")
        write(rel, "\n".join(q))
        generated_pages.append((rel, title, "configuration"))

    # Source map / source files pages
    rel = "engine-internals/source-map.md"
    p = [HEADER, "# Карта подсистем движка", ""]
    p.append("Карта подсистем Recoil Engine, сформированная по `inventory/engine-subsystems.json` и `inventory/source-files.json`. Количество файлов и строк отражает только `rts/**` без вендоренных библиотек (`rts/lib/` исключены из статистики подсистем).")
    p.append("")
    p.append("| Подсистема | Каталоги | Файлов | Строк | Ключевые классы | Документация |")
    p.append("|---|---|---:|---:|---|---|")
    for s in subsystems["subsystems"]:
        st = s.get("stats", {})
        dirs = "<br>".join(code(d) for d in s.get("dirs", []))
        classes = ", ".join(code(c) for c in s.get("key_classes", []))
        docs_links = s.get("docs", "")
        p.append(f"| **{s['title']}** | {dirs} | {st.get('files',0)} | {st.get('lines',0)} | {classes} | {docs_links} |")
    p.append("")
    p.append("## Крупнейшие каталоги исходников")
    p.append("")
    p.append("| Каталог | Файлов | Строк | Doc-блоков |")
    p.append("|---|---:|---:|---:|")
    subs = sorted(source_files["subsystems"], key=lambda s: s["lines"], reverse=True)
    for s in subs[:40]:
        p.append(f"| {code(s['name'])} | {s['files']} | {s['lines']} | {s['doc_blocks']} |")
    p.append("")
    p.append("Полный список файлов и машинно-читаемые данные — в `inventory/source-files.json` и `inventory/engine-subsystems.json`.")
    p.append("")
    p.append("## Связанные материалы")
    p.append("")
    p.append("- [Внутренняя архитектура C++](index.md)")
    p.append("- [Индекс исходных файлов](source-files.md)")
    p.append("- [Разработка движка](../engine-development/index.md)")
    p.append("")
    write(rel, "\n".join(p))
    generated_pages.append((rel, "Карта подсистем движка", "engine-internals"))

    rel = "engine-internals/source-files.md"
    p = [HEADER, "# Индекс исходных файлов", ""]
    sf = source_files["stats"]
    p.append("Сводка по C/C++ файлам `rts/**` pinned commit.")
    p.append("")
    p.append("| Показатель | Значение |")
    p.append("|---|---:|")
    p.append(f"| Всего C/C++ файлов | {sf['total_cpp_files']} |")
    p.append(f"| Вендоренных (`rts/lib/`) | {sf['vendored_files']} |")
    p.append(f"| Файлов проекта | {sf['project_files']} |")
    p.append(f"| Всего строк | {sf['total_lines']} |")
    p.append(f"| Строк проекта | {sf['project_lines']} |")
    p.append(f"| Каталогов/подсистем в `rts/` | {sf['subsystems_rts']} |")
    p.append("")
    p.append("| Подсистема (каталог) | Файлов | C++ | Заголовков | Строк | Doc-блоков |")
    p.append("|---|---:|---:|---:|---:|---:|")
    for s in sorted(source_files["subsystems"], key=lambda s: s["lines"], reverse=True):
        p.append(f"| {code(s['name'])} | {s['files']} | {s['cpp']} | {s['headers']} | {s['lines']} | {s['doc_blocks']} |")
    p.append("")
    p.append("Полный машинно-читаемый список всех файлов (`files[]`) доступен в `inventory/source-files.json`.")
    p.append("")
    write(rel, "\n".join(p))
    generated_pages.append((rel, "Индекс исходных файлов", "engine-internals"))

    # Write generated manifest for coverage / link checks
    manifest = {
        "generated_at": ENGINE_VERSION,
        "pages": [{"path": p, "title": t, "section": s} for p, t, s in sorted(set(generated_pages))],
    }
    (ROOT / "inventory" / "generated-docs.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generated {len(manifest['pages'])} reference pages.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
