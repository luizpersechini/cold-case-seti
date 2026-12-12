#!/bin/sh
# Publish the built site/ to the gh-pages branch, which GitHub Pages serves.
# The branch holds one commit and is replaced on every run. Nothing else in
# the repository is touched. Build first:  uv run python -m coldcase.site all
#
#   SITE_DOMAIN= tools/publish_site.sh             # to <user>.github.io/<repo>, no domain
#   tools/publish_site.sh                          # with the custom domain coldcaseseti.org
#   SITE_DIR=site_mirror SITE_REMOTE=https://github.com/<user>/<repo>.git tools/publish_site.sh
#                                                  # a copy under a path, in another repository
set -eu
cd "$(dirname "$0")/.."
dir=${SITE_DIR:-site}
# without a CNAME file GitHub drops the custom domain and the whole site 404s
if [ "$dir" = site ] && [ -z "${SITE_REMOTE:-}" ]; then SITE_DOMAIN=${SITE_DOMAIN-coldcaseseti.org}; fi
test -f "$dir/index.html" || { echo "no $dir/ yet: uv run python -m coldcase.site all" >&2; exit 1; }
remote=${SITE_REMOTE:-$(git remote get-url origin)}
name=$(git config user.name)
email=$(git config user.email)
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
cp -R "$dir"/. "$tmp"/
if [ -n "${SITE_DOMAIN:-}" ]; then printf '%s\n' "$SITE_DOMAIN" > "$tmp/CNAME"; fi
cd "$tmp"
git init -q -b gh-pages
git add -A
git -c user.name="$name" -c user.email="$email" commit -q -m "Site built $(date -u +%Y-%m-%d)" ${SITE_TRAILER:+-m "$SITE_TRAILER"}
git push -f "$remote" gh-pages
# a push can report "Everything up-to-date" without sending anything: check
# that the remote branch is now this commit
there=$(git ls-remote "$remote" refs/heads/gh-pages | cut -f1)
[ "$there" = "$(git rev-parse HEAD)" ] || { echo "push did not land: remote gh-pages is $there" >&2; exit 1; }
echo "published $(git rev-parse --short HEAD) to gh-pages"
