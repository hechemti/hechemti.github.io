#!/bin/sh
# page.html is the page itself (also what gets published as the Artifact).
# This wraps it into a complete index.html for the live site (GitHub Pages), with the
# link preview card (og.png) and tab icons in the <head> where link previews look for them.
# To redraw the card: open og-src/card.html in a browser, or re-render it to og.png at 1200x630.
cd "$(dirname "$0")" || exit 1
SITE="https://hechemti.github.io/"
TITLE="Vedant Hiremath"
DESC="creative director. films, reels and event content. idea, script, camera, edit."
{
  printf '<!doctype html>\n<html lang="en">\n<head>\n<meta charset="utf-8">\n'
  printf '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
  printf '<title>%s</title>\n' "$TITLE"
  printf '<meta name="description" content="%s">\n' "$DESC"
  printf '<meta name="claude:search" content="%s">\n' "A dark one-page portfolio for a creative director. A big name sits over a grid of dots that lights up under the cursor and ripples on click; then a list of services, a tilted wall of reel covers drifting in columns, each linking to its reel on Instagram, an about section, and a contact heading over a wall of shimmering holographic tiles that flip in a wave when clicked. Black and light blue, with a switch to a silver chrome look, set in Helvetica."
  printf '<meta name="theme-color" content="#090C0D">\n'
  printf '<link rel="canonical" href="%s">\n' "$SITE"
  printf '<link rel="icon" href="favicon.ico" sizes="any">\n'
  printf '<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">\n'
  printf '<link rel="apple-touch-icon" href="apple-touch-icon.png">\n'
  printf '<meta property="og:type" content="website">\n'
  printf '<meta property="og:site_name" content="%s">\n' "$TITLE"
  printf '<meta property="og:title" content="%s">\n' "$TITLE"
  printf '<meta property="og:description" content="%s">\n' "$DESC"
  printf '<meta property="og:url" content="%s">\n' "$SITE"
  printf '<meta property="og:image" content="%sog.png">\n' "$SITE"
  printf '<meta property="og:image:width" content="1200">\n<meta property="og:image:height" content="630">\n'
  printf '<meta property="og:image:alt" content="Vedant Hiremath, creative director, in white on black with a light-blue dot on the i">\n'
  printf '<meta name="twitter:card" content="summary_large_image">\n'
  printf '<meta name="twitter:title" content="%s">\n' "$TITLE"
  printf '<meta name="twitter:description" content="%s">\n' "$DESC"
  printf '<meta name="twitter:image" content="%sog.png">\n' "$SITE"
  printf '<style>:root{padding-top:env(safe-area-inset-top,0px);padding-bottom:env(safe-area-inset-bottom,0px)}body{margin:0}img{max-width:100%%}[hidden]{display:none!important}</style>\n'
  printf '</head>\n<body>\n'
  # page.html carries its own <title> and description for the Artifact; drop those two lines here so they aren't duplicated
  grep -v -e '^<title>' -e '^<meta name="description"' page.html
  printf '\n</body>\n</html>\n'
} > index.html
echo "Built index.html"
