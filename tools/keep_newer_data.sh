#!/usr/bin/env bash
# Takes the satellite data from another branch if it is newer and works with the code here. usage: keep_newer_data.sh <branch>
set -euo pipefail
cd "$(dirname "$0")/.."
files=(data/objects.csv tests/sgp4_reference.json)
day() { sed -n '1s/.*epoch=\([0-9-]*\).*/\1/p'; }
here=$(day < data/objects.csv)
there=$(git show "$1:data/objects.csv" 2>/dev/null | day || true)
echo "here: ${here:-none}, $1: ${there:-none}"
[[ -n $there && $there > $here ]] || exit 0
git checkout "$1" -- "${files[@]}"
if node tests/check.mjs; then echo "Using the data from $there"
else echo "That data does not work with this code, so keeping $here"; git checkout HEAD -- "${files[@]}"; fi
