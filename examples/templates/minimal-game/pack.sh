#!/usr/bin/env bash
# Упаковка шаблона в архив игры Recoil.
# Использование: ./pack.sh [sdz|sd7]
#   sdz (по умолчанию) — ZIP-архив .sdz
#   sd7                — 7z/LZMA архив .sd7, не-solid (чтобы modinfo.lua
#                        читался без распаковки всего архива)
set -euo pipefail

format="${1:-sdz}"
root="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
name="$(basename "$root")"
dist="$root/dist"
mkdir -p "$dist"

case "$format" in
	sdz)
		out="$dist/$name.sdz"
		rm -f "$out"
		command -v zip >/dev/null || { echo "zip not found" >&2; exit 1; }
		(
			cd "$root"
			zip -q -r -9 "$out" . \
				-x "dist/*" "pack.sh" "*.sdz" "*.sd7" "*/.git/*"
		)
		;;
	sd7)
		out="$dist/$name.sd7"
		rm -f "$out"
		command -v 7z >/dev/null || { echo "7z not found" >&2; exit 1; }
		(
			cd "$root"
			7z a -t7z -m0=lzma -mx=9 -mfb=64 -md=32m -ms=off "$out" . \
				-xr!dist -xr!pack.sh -xr!*.sdz -xr!*.sd7 -xr!.git >/dev/null
		)
		;;
	*)
		echo "Usage: $0 [sdz|sd7]" >&2
		exit 1
		;;
esac

echo "Created $out"
