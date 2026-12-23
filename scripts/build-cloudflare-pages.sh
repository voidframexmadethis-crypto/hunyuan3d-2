#!/usr/bin/env sh
set -eu
# Publish only the browser studio entry page; keep research/model assets out of Pages.
mkdir -p public
cp index.html public/index.html
printf 'Cloudflare Pages output prepared: public/index.html\n'
