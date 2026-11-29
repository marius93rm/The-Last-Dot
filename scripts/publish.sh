#!/usr/bin/env bash
# Run from the extracted project with an authenticated GitHub CLI.
set -euo pipefail
cd "$(dirname "$0")/.."
if [[ "${1:-}" != '--public' && "${1:-}" != '--private' ]]; then
  echo 'Usage: bash scripts/publish.sh --public | --private' >&2
  exit 2
fi
visibility="$1"
command -v gh >/dev/null || { echo 'Install GitHub CLI first: brew install gh'; exit 1; }
gh auth status
owner=$(gh api user --jq .login)
repo="$owner/the-last-dot"
if gh repo view "$repo" >/dev/null 2>&1; then
  echo "Repository $repo already exists. Nothing overwritten." >&2
  exit 1
fi
if [[ -e .git ]]; then
  echo 'Local Git metadata already exists; inspect it before publishing.' >&2
  exit 1
fi
git init -b main
git add .
git commit -m 'feat: introduce The Last Dot'
git tag -a v1.0.0 -m 'Initial release'
gh repo create "$repo" "$visibility" --source=. --remote=origin --push --description 'A lifetime on one screen. Explore an imagined 90 years and one day, from years down to individual days.'
gh repo edit "$repo" --add-topic 'threejs,javascript,data-visualization,memento-mori,life-calendar,time,webgl,canvas,vanilla-javascript,creative-coding' --enable-issues --enable-wiki=false
git push origin v1.0.0
gh release create v1.0.0 --repo "$repo" --verify-tag --title 'The Last Dot · 1.0.0' --notes-file CHANGELOG.md
printf '\nRepository: https://github.com/%s\n' "$repo"
printf 'Optional: enable Pages from Settings → Pages → Build and deployment → Source → GitHub Actions.\n'
