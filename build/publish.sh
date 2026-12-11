#!/bin/zsh
# Rebuilds the site and publishes site/ to the gh-pages branch, which GitHub Pages serves at tax.rainazar.com.
cd "$(dirname "$0")/.." || exit 1
set -o pipefail
python3 build/build.py | tail -1 || { echo "build failed: nothing published"; exit 1; }
python3 build/test_engine.py | tail -1 || { echo "tax tests failed: nothing published"; exit 1; }
git add -A && git commit -q -m "Rebuild the site" || true
git push -q origin main
git push -q origin "$(git subtree split --prefix site main)":refs/heads/gh-pages --force
echo "published"
