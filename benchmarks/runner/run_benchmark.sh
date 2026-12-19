#!/usr/bin/env bash
# Шаблон запуска бенчмарка Recoil Engine 2026.11.11.
# Статус: проверен статически (bash -n, --dry-run); сквозной запуск с реальной
# игрой/картой НЕ выполнялся. Не изменяет игровые архивы и исходники движка.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE="${SCRIPT_DIR}/start_script_template.txt"

ENGINE="${ENGINE:-spring-headless}"
DATA_DIR="${DATA_DIR:-}"
GAME="${GAME:-}"
MAP="${MAP:-}"
UNIT="${UNIT:-}"
COUNT="${COUNT:-50}"
WARMUP="${WARMUP:-90}"
FRAMES="${FRAMES:-300}"
ORDER="${ORDER:-none}"
SPACING="${SPACING:-64}"
RETARGET="${RETARGET:-150}"
SIDE="${SIDE:-Arm}"
LUA_GAIA="${LUA_GAIA:-1}"
QUIT="${QUIT:-1}"
OUT_DIR="${OUT_DIR:-}"
TIMEOUT_SECS="${TIMEOUT_SECS:-0}"
DRY_RUN=0

usage() {
    cat <<'EOF'
Usage: run_benchmark.sh --engine <bin> --data-dir <dir> --game <name> --map <name> \
       --unit <UnitDefName> --out-dir <dir> [options]

Required:
  --engine <path>       spring, spring-headless или --background-window-сборка
  --data-dir <dir>      каталог данных с games/, maps/ (и base/ для --isolation-dir)
  --game <name>         GameType из [GAME] (имя/версия/архив/rapid tag)
  --map <name>          MapName из [GAME]
  --unit <UnitDefName>  имя UnitDef для Spring.CreateUnit
  --out-dir <dir>       каталог для startscript/логов/CSV (становится --write-dir)

Options:
  --count <n>           bench_count (default 50)
  --warmup <n>          bench_warmup кадров (default 90)
  --frames <n>          bench_frames кадров (default 300)
  --order <none|move>   bench_order (default none)
  --spacing <elmos>     bench_spacing (default 64)
  --retarget <frames>   bench_retarget (default 150)
  --side <side>         Side в [TEAM0] (default Arm)
  --lua-gaia <0|1>      LuaGaia modoption (default 1)
  --quit <0|1>          bench_quit: /quitforce после записи (default 1)
  --timeout <sec>       timeout(1) вокруг запуска; 0 = без таймаута (default 0)
  --dry-run             только сгенерировать startscript и показать команду
  -h, --help            эта справка

Перед запуском положите benchmarks/runner/gadgets/benchmark_gadget.lua в КОПИЮ
игры как LuaRules/Gadgets/benchmark_gadget.lua (см. runner/README.md).
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --engine) ENGINE="$2"; shift 2 ;;
        --data-dir) DATA_DIR="$2"; shift 2 ;;
        --game) GAME="$2"; shift 2 ;;
        --map) MAP="$2"; shift 2 ;;
        --unit) UNIT="$2"; shift 2 ;;
        --count) COUNT="$2"; shift 2 ;;
        --warmup) WARMUP="$2"; shift 2 ;;
        --frames) FRAMES="$2"; shift 2 ;;
        --order) ORDER="$2"; shift 2 ;;
        --spacing) SPACING="$2"; shift 2 ;;
        --retarget) RETARGET="$2"; shift 2 ;;
        --side) SIDE="$2"; shift 2 ;;
        --lua-gaia) LUA_GAIA="$2"; shift 2 ;;
        --quit) QUIT="$2"; shift 2 ;;
        --out-dir) OUT_DIR="$2"; shift 2 ;;
        --timeout) TIMEOUT_SECS="$2"; shift 2 ;;
        --dry-run) DRY_RUN=1; shift ;;
        -h|--help) usage; exit 0 ;;
        *) echo "Unknown argument: $1" >&2; usage >&2; exit 2 ;;
    esac
done

if [[ -z "$DATA_DIR" || -z "$GAME" || -z "$MAP" || -z "$UNIT" || -z "$OUT_DIR" ]]; then
    echo "Missing required argument." >&2
    usage >&2
    exit 2
fi

if [[ ! -x "$ENGINE" ]]; then
    echo "Engine binary is not executable: $ENGINE" >&2
    exit 2
fi
if [[ ! -f "$TEMPLATE" ]]; then
    echo "Template not found: $TEMPLATE" >&2
    exit 2
fi
if [[ ! -d "$DATA_DIR" ]]; then
    echo "Data directory not found: $DATA_DIR" >&2
    exit 2
fi
if [[ "$DRY_RUN" -eq 0 ]]; then
    for d in games maps; do
        if [[ ! -d "$DATA_DIR/$d" ]]; then
            echo "WARNING: $DATA_DIR/$d does not exist; изоляция может не найти контент." >&2
        fi
    done
fi

mkdir -p "$OUT_DIR"
START_SCRIPT="$OUT_DIR/startscript.txt"

escape_sed() {
    printf '%s' "$1" | sed -e 's/[\\&|]/\\&/g'
}

sed \
    -e "s|@GAME@|$(escape_sed "$GAME")|g" \
    -e "s|@MAP@|$(escape_sed "$MAP")|g" \
    -e "s|@UNIT@|$(escape_sed "$UNIT")|g" \
    -e "s|@COUNT@|$(escape_sed "$COUNT")|g" \
    -e "s|@WARMUP@|$(escape_sed "$WARMUP")|g" \
    -e "s|@FRAMES@|$(escape_sed "$FRAMES")|g" \
    -e "s|@ORDER@|$(escape_sed "$ORDER")|g" \
    -e "s|@SPACING@|$(escape_sed "$SPACING")|g" \
    -e "s|@RETARGET@|$(escape_sed "$RETARGET")|g" \
    -e "s|@SIDE@|$(escape_sed "$SIDE")|g" \
    -e "s|@LUA_GAIA@|$(escape_sed "$LUA_GAIA")|g" \
    -e "s|@QUIT@|$(escape_sed "$QUIT")|g" \
    "$TEMPLATE" > "$START_SCRIPT"

CMD=("$ENGINE" --isolation --isolation-dir "$DATA_DIR" --write-dir "$OUT_DIR" --nocolor "$START_SCRIPT")

echo "Start script: $START_SCRIPT"
echo "Command: ${CMD[*]}"
echo "Ensure the test game contains LuaRules/Gadgets/benchmark_gadget.lua (on a copy!)."

if [[ "$DRY_RUN" -eq 1 ]]; then
    echo "Dry run only; not starting engine."
    exit 0
fi

set +e
if [[ "$TIMEOUT_SECS" != "0" ]]; then
    timeout "$TIMEOUT_SECS" "${CMD[@]}" > "$OUT_DIR/stdout.log" 2>&1
    RC=$?
else
    "${CMD[@]}" > "$OUT_DIR/stdout.log" 2>&1
    RC=$?
fi
set -e

echo "Engine exit code: $RC"
echo "Output files in $OUT_DIR:"
ls -la "$OUT_DIR" || true

if [[ "$RC" -ne 0 ]]; then
    echo "Benchmark process returned non-zero ($RC). Check $OUT_DIR/stdout.log and $OUT_DIR/infolog.txt." >&2
fi
exit "$RC"
