#!/usr/bin/env bash
# Puts the built game on GitHub Pages: npm run publish-game
# Only the contents of dist/ go to a separate PUBLIC repository. The source code stays in this private one.
# The site branch holds just the newest build, so it is replaced each time. The repository must exist already.
set -euo pipefail
cd "$(dirname "$0")/.."
login=$(gh api user --jq .login)
repo="$login/${1:-ramageddon-play}"
[ "$(gh repo view "$repo" --json visibility --jq .visibility)" = PUBLIC ] || { echo "$repo must exist and be public"; exit 1; }
[ "$repo" != "$(gh repo view --json nameWithOwner --jq .nameWithOwner)" ] || { echo "refusing to overwrite the source repository"; exit 1; }
npm test
npm run build
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp -r dist/. "$tmp"; touch "$tmp/.nojekyll"
git -C "$tmp" init -q -b gh-pages
# GitHub's no-reply address, so no private email ends up in a public commit.
git -C "$tmp" -c core.autocrlf=false add -A
git -C "$tmp" -c user.name="$login" -c user.email="$login@users.noreply.github.com" commit -q -m "RAMageddon $(date +%F)"
git -C "$tmp" push -q --force "https://github.com/$repo.git" gh-pages
echo "Pushed. https://${login,,}.github.io/${repo#*/}/ updates within a few minutes."
