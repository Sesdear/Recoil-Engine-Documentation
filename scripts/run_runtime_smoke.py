#!/usr/bin/env python3
"""Headless runtime smoke test for an example/template project.

Uses the official Recoil Engine 2026.11.11 release binary + built-in blank map
generator (InitBlank=1) to start a local headless match with the given game
directory mounted as games/<archive-name>.sdd. This verifies that the game's
modinfo, LuaRules, LuaUI and Lua code load and run without errors.

Example:
    python3 scripts/run_runtime_smoke.py \
        --engine-dir /tmp/opencode/engine-bin \
        --project-dir examples/templates/minimal-game \
        --game-type "Minimal Recoil Game 0.1.0" \
        --markers "[minimal-game] synced gadget initialized" \
                  "[minimal-game] GameStart" \
                  "[minimal-game] LuaUI widget initialized" \
        --out-log reports/runtime/minimal-game-headless-infolog.txt

The script does NOT modify the engine directory: it copies the small runtime
data directories and the headless binary into a temporary directory.
"""

from __future__ import annotations

import argparse
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path


def find_free_udp_port() -> int:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.bind(("127.0.0.1", 0))
        return int(s.getsockname()[1])
    finally:
        s.close()

ROOT = Path(__file__).resolve().parent.parent


def make_start_script(
    game_type: str, map_name: str, port: int, map_x: int, map_y: int
) -> str:
    return f"""[GAME]
{{
  MapName={map_name};
  GameType={game_type};
  StartPosType=0;
  IsHost=1;
  HostPort={port};
  MyPlayerName=TestPlayer;
  RecordDemo=0;
  InitBlank=1;
  NumPlayers=1;
  NumTeams=1;
  NumAllyTeams=1;
  [MODOPTIONS]
  {{
    LuaGaia=0;
    LuaRules=1;
    MaxUnits=500;
    DisableMapDamage=0;
    GhostedBuildings=1;
    NoHelperAIs=0;
  }}
  [MAPOPTIONS]
  {{
    blank_map_x={map_x};
    blank_map_y={map_y};
    blank_map_height=50;
  }}
  [PLAYER0]
  {{
    Name=TestPlayer;
    Spectator=0;
    Team=0;
  }}
  [TEAM0]
  {{
    TeamLeader=0;
    AllyTeam=0;
    RgbColor=1 0 0;
    Side=Arm;
  }}
  [ALLYTEAM0]
  {{
    NumAllies=0;
    StartRectTop=0;
    StartRectLeft=0;
    StartRectBottom=1;
    StartRectRight=1;
  }}
}}
"""


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--engine-dir", type=Path, required=True, help="Extracted Recoil release directory containing spring-headless and base/")
    ap.add_argument("--project-dir", type=Path, required=True, help="Game/template directory (with modinfo.lua)")
    ap.add_argument("--game-type", required=True, help="Versioned game name, e.g. 'Minimal Recoil Game 0.1.0'")
    ap.add_argument("--archive-name", default="runtime-smoke-game", help="Archive name (games/<name>.sdd)")
    ap.add_argument("--timeout", type=float, default=22.0, help="Seconds to run before terminating the match")
    ap.add_argument("--port", type=int, default=0, help="UDP port (0 = pick a free port automatically)")
    ap.add_argument("--map-x", type=int, default=64)
    ap.add_argument("--map-y", type=int, default=64)
    ap.add_argument("--markers", nargs="*", default=[], help="Log substrings that must appear for success")
    ap.add_argument("--forbidden", nargs="*", default=[], help="Log substrings that cause failure if present")
    ap.add_argument("--out-log", type=Path, default=None, help="Copy infolog.txt to this path if run succeeds")
    ap.add_argument("--keep", action="store_true", help="Keep temporary runtime directory")
    args = ap.parse_args()

    engine_dir = args.engine_dir.resolve()
    project_dir = args.project_dir.resolve()
    spring = engine_dir / "spring-headless"
    if not spring.exists():
        print(f"error: {spring} not found", file=sys.stderr)
        return 2
    if not (project_dir / "modinfo.lua").exists():
        print(f"error: {project_dir}/modinfo.lua not found", file=sys.stderr)
        return 2

    tmp_parent = Path("/tmp/opencode")
    tmp_parent.mkdir(parents=True, exist_ok=True)
    tmp = Path(tempfile.mkdtemp(prefix="recoil-smoke-", dir=str(tmp_parent)))
    try:
        runtime = tmp / "engine"
        runtime.mkdir()
        # Copy headless binary and the small runtime data dirs; symlink bigger optional dirs not needed.
        shutil.copy2(spring, runtime / "spring-headless")
        for name in ["base", "fonts", "LuaUI", "AI", "examples"]:
            src = engine_dir / name
            if src.is_dir():
                shutil.copytree(src, runtime / name, symlinks=True)
        for name in ["luaui.lua", "ctrlpanel.txt", "cmdcolors.txt", "springsettings.cfg", "libunitsync.so"]:
            src = engine_dir / name
            if src.exists():
                shutil.copy2(src, runtime / name)
        # Ensure portable mode detection succeeds (requires libunitsync.so + springsettings.cfg + writable dir)
        (runtime / "springsettings.cfg").touch(exist_ok=True)
        (runtime / "games").mkdir()
        (runtime / "maps").mkdir()
        shutil.copytree(project_dir, runtime / "games" / f"{args.archive_name}.sdd", symlinks=True)
        start_script = tmp / "start.txt"
        port = args.port or find_free_udp_port()
        start_script.write_text(
            make_start_script(args.game_type, "BlankTest", port, args.map_x, args.map_y),
            encoding="utf-8",
        )
        wd = tmp / "write-dir"
        wd.mkdir()
        (tmp / "springsettings.cfg").touch(exist_ok=True)
        cmd = [
            str(runtime / "spring-headless"),
            "--write-dir", str(wd),
            "--config", str(tmp / "springsettings.cfg"),
            str(start_script),
        ]
        start = time.time()
        proc = subprocess.Popen(cmd, cwd=str(runtime), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)

        # Read stdout in a thread so we can stop early once all markers are observed.
        import threading
        collected: list[str] = []
        lock = threading.Lock()
        stop_event = threading.Event()

        def reader():
            assert proc.stdout is not None
            for line in proc.stdout:
                with lock:
                    collected.append(line)
                    joined = "".join(collected)
                    if args.markers and all(m in joined for m in args.markers):
                        stop_event.set()
                    if args.forbidden and any(m in joined for m in args.forbidden):
                        stop_event.set()

        th = threading.Thread(target=reader, daemon=True)
        th.start()
        timed_out = False
        deadline = start + args.timeout
        while proc.poll() is None:
            if stop_event.is_set():
                # Give the engine a moment to flush remaining lines, then terminate.
                time.sleep(0.3)
                break
            if time.time() >= deadline:
                timed_out = True
                break
            time.sleep(0.1)
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)
        th.join(timeout=2)
        elapsed = time.time() - start
        stdout = "".join(collected)
        infolog_path = wd / "infolog.txt"
        log = infolog_path.read_text(encoding="utf-8", errors="replace") if infolog_path.exists() else stdout
        # Save combined log to temp for debugging
        (tmp / "combined.log").write_text(stdout + "\n" + log, encoding="utf-8")
        missing = [m for m in args.markers if m not in log and m not in stdout]
        forbidden_found = [m for m in args.forbidden if m in log or m in stdout]
        early_stop = bool(args.markers) and not missing and not timed_out
        print(f"Runtime smoke: project={project_dir.name}, elapsed={elapsed:.1f}s, timed_out={timed_out}, early_stop={early_stop}, markers_ok={len(args.markers)-len(missing)}/{len(args.markers)}")
        if missing:
            print("Missing log markers:")
            for m in missing:
                print(f"  - {m}")
        if forbidden_found:
            print("Forbidden log markers found:")
            for m in forbidden_found:
                print(f"  - {m}")
        # Print relevant lines
        all_log = stdout + "\n" + log
        interesting = [ln for ln in all_log.splitlines() if any(k in ln for k in ("smoke", "[minimal-", "Error:", "ERROR", "LuaUI", "LuaRules", "GameStart", "Loaded SYNCED", "Loaded UNSYNCED"))]
        if missing or forbidden_found:
            print("--- last relevant lines ---")
            for ln in interesting[-50:]:
                print(ln)
        ok = not missing and not forbidden_found
        # A timeout or early termination after observing all markers is expected because
        # the match keeps running; other non-zero exit codes are failures.
        if not timed_out and not early_stop and proc.returncode not in (0,):
            print(f"Engine exited with code {proc.returncode}")
            ok = False
        if args.out_log:
            args.out_log.parent.mkdir(parents=True, exist_ok=True)
            # Save combined engine stdout + infolog (infolog flushing may lag on forced termination).
            combined_lines = [ln for ln in all_log.splitlines() if ln.strip()]
            args.out_log.write_text("\n".join(combined_lines) + "\n", encoding="utf-8")
            print(f"Saved combined runtime log to {args.out_log}")
        if ok:
            print("RUNTIME SMOKE OK")
        else:
            print("RUNTIME SMOKE FAILED")
            if args.keep:
                print(f"Temporary directory kept at {tmp}")
        return 0 if ok else 1
    finally:
        if not args.keep:
            shutil.rmtree(tmp, ignore_errors=True)
        else:
            # If kept, do not delete
            pass


if __name__ == "__main__":
    raise SystemExit(main())
