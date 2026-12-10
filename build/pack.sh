#!/bin/zsh
# Rebuilds the site, runs every check, takes screenshots and packs a folder for reviewers.
# Usage: build/pack.sh <output folder> [--refresh]
cd "$(dirname "$0")/.." || exit 1
OUT="$1"; [ -z "$OUT" ] && { echo "need an output folder"; exit 1; }
rm -rf "$OUT"; mkdir -p "$OUT/checks"
python3 build/build.py | tail -1
python3 build/test_engine.py > "$OUT/checks/tax-maths-tests.txt" 2>&1; echo "engine tests exit $?"
python3 build/check_entries.py --all ${2:+--refresh} --quiet > "$OUT/checks/quote-check.txt" 2>&1; echo "quote check exit $?"
build/shots.sh > /dev/null
cp -R site "$OUT/site"; cp -R shots "$OUT/shots"
du -sh "$OUT" | cut -f1; tail -2 "$OUT/checks/quote-check.txt"; tail -1 "$OUT/checks/tax-maths-tests.txt"
