#!/usr/bin/env bash
# Упаковка RTS Starter в .sdz (ZIP) или .sd7 (7z/LZMA, non-solid).
# Использование: ./pack.sh [sdz|sd7]
set -euo pipefail

format="${1:-sdz}"
root="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
name="$(basename "$root")"
dist="$root/dist"
mkdir -p "$dist"

# Сгенерировать учебные модели/текстуры, если их ещё нет.
if [[ ! -f "$root/objects3d/starter_tank.s3o" || ! -f "$root/unittextures/starter_unit.tga" ]]; then
	python3 "$root/tools/generate_assets.py"
fi

case "$format" in
	sdz)
		out="$dist/$name.sdz"
		rm -f "$out"
		command -v zip >/dev/null || { echo "zip not found" >&2; exit 1; }
		(
			cd "$root"
			zip -q -r -9 "$out" . \
				-x "dist/*" "pack.sh" "tools/*" "*.sdz" "*.sd7" "*/.git/*"
		)
		;;
	sd7)
		out="$dist/$name.sd7"
		rm -f "$out"
		command -v 7z >/dev/null || { echo "7z not found" >&2; exit 1; }
		(
			cd "$root"
			7z a -t7z -m0=lzma -mx=9 -mfb=64 -md=32m -ms=off "$out" . \
				-xr!dist -xr!pack.sh -xr!tools -xr!*.sdz -xr!*.sd7 -xr!.git >/dev/null
		)
		;;
	*)
		echo "Usage: $0 [sdz|sd7]" >&2
		exit 1
		;;
esac

echo "Created $out"
