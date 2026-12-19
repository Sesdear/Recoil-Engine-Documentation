#!/usr/bin/env bash
# Упаковка проекта в .sdz (ZIP) или .sd7 (7z/LZMA, non-solid).
# Использование: ./pack.sh [sdz|sd7]
set -euo pipefail

format="${1:-sdz}"
root="$(cd "$(dirname "$(readlink -f "$0")")" && pwd)"
name="$(basename "$root")"
dist="$root/dist"
mkdir -p "$dist"

# Если проект содержит процедурный генератор ассетов, запускаем его при
# отсутствии моделей/текстур.
if [[ -f "$root/tools/generate_assets.py" ]]; then
	if [[ ! -d "$root/objects3d" ]] || [[ -z "$(ls -A "$root/objects3d" 2>/dev/null)" ]]; then
		python3 "$root/tools/generate_assets.py"
	fi
fi

case "$format" in
	sdz)
		out="$dist/$name.sdz"
		rm -f "$out"
		command -v zip >/dev/null || { echo "zip not found" >&2; exit 1; }
		(
			cd "$root"
			zip -q -r -9 "$out" . \
				-x "dist/*" "pack.sh" "tools/*" "*.sdz" "*.sd7" "*/.git/*" "*/__pycache__/*" "__pycache__/*"
		)
		;;
	sd7)
		out="$dist/$name.sd7"
		rm -f "$out"
		command -v 7z >/dev/null || { echo "7z not found" >&2; exit 1; }
		(
			cd "$root"
			7z a -t7z -m0=lzma -mx=9 -mfb=64 -md=32m -ms=off "$out" . \
				-xr!dist -xr!pack.sh -xr!tools -xr!*.sdz -xr!*.sd7 -xr!.git -xr!__pycache__ >/dev/null
		)
		;;
	*)
		echo "Usage: $0 [sdz|sd7]" >&2
		exit 1
		;;
esac

echo "Created $out"
