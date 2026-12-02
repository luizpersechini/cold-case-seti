#!/bin/sh
# Publish the built site/ to the gh-pages branch, which GitHub Pages serves.
# The branch holds one commit and is replaced on every run. Nothing else in
# the repository is touched. Build first:  uv run python -m coldcase.site all
#
#   tools/publish_site.sh                          # to <user>.github.io/<repo>
#   SITE_DOMAIN=coldcaseseti.org tools/publish_site.sh   # with the custom domain
set -eu
cd "$(dirname "$0")/.."
test -f site/index.html || { echo "no site/ yet: uv run python -m coldcase.site all" >&2; exit 1; }
remote=$(git remote get-url origin)
name=$(git config user.name)
email=$(git config user.email)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R site/. "$tmp"/
if [ -n "${SITE_DOMAIN:-}" ]; then printf '%s\n' "$SITE_DOMAIN" > "$tmp/CNAME"; fi
cd "$tmp"
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$email" commit -q -m "Site built $(date -u +%Y-%m-%d)" ${SITE_TRAILER:+-m "$SITE_TRAILER"}
git push -f "$remote" gh-pages
echo "published $(git rev-parse --short HEAD) to gh-pages"
