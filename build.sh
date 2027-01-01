#!/bin/sh
# Gathers what the website needs in dist/ and leaves the workshop behind. Cloudflare runs this on every push.
# SITE_URL: the address it will live at, if not the one below. TURNSTILE_KEY: another public key for the robot check.
set -e
cd "$(dirname "$0")"
rm -rf dist
mkdir -p dist/live
cp -R index.html inbox.html 404.html site.js inbox.js data.js site.webmanifest robots.txt sitemap.xml _headers _routes.json assets posters social teasers dist/
cp -R live/kit.js live/live.js live/lichen*.png live/posters live/fonts dist/live/
if [ -n "$SITE_URL" ]; then
  sed -i "s|https://omidi-posters.pages.dev|${SITE_URL%/}|g" dist/index.html dist/404.html dist/robots.txt dist/sitemap.xml
fi
if [ -n "$TURNSTILE_KEY" ]; then sed -i "s|data-key=\"[^\"]*\"|data-key=\"$TURNSTILE_KEY\"|" dist/index.html; fi
echo "dist: $(find dist -type f | wc -l) files, $(du -sh dist | cut -f1)"
