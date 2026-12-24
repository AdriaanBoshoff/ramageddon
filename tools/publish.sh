#!/usr/bin/env bash
# Puts the built game on GitHub Pages: npm run publish-game
# The contents of dist/ go to the gh-pages branch of this repository. That branch holds just the newest build,
# so it is replaced each time. The main branch is not touched.
set -euo pipefail
cd "$(dirname "$0")/.."
url=$(git remote get-url origin)
name=$(git config user.name); email=$(git log -1 --format=%ae)
npm test
npm run build
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r dist/. "$tmp"; touch "$tmp/.nojekyll"
git -C "$tmp" init -q -b gh-pages
git -C "$tmp" -c core.autocrlf=false add -A
git -C "$tmp" -c user.name="$name" -c user.email="$email" commit -q -m "RAMageddon $(date +%F)"
git -C "$tmp" push -q --force "$url" gh-pages:gh-pages
echo "Pushed. https://adriaanboshoff.github.io/ramageddon/ updates within a few minutes."
