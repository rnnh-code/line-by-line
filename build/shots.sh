#!/bin/zsh
# Saves desktop and phone screenshots of the local site into shots/. Needs the preview server on port 4173.
cd "$(dirname "$0")/.." || exit 1
setopt null_glob
C="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
B="http://localhost:4173"
mkdir -p shots; rm -f shots/*.png shots/_phone.html shots/_long.html
# Chrome will not lay out narrower than 500px, so phone pages are shown inside a 390px frame.
cat > shots/_phone.html <<'H'
<!doctype html><meta charset="utf-8"><style>html,body{margin:0;background:#fff}iframe{border:0;width:390px;height:2600px;display:block}</style>
<iframe id="f"></iframe><script>document.getElementById('f').src=decodeURIComponent(location.hash.slice(1))</script>
H
sed 's/height:2600px/height:5200px/' shots/_phone.html > shots/_long.html
shot() { # name scheme(1 light,0 dark) width height url
  local try
  for try in 1 2 3; do
    "$C" --headless=new --disable-gpu --hide-scrollbars --virtual-time-budget=5000 --blink-settings=preferredColorScheme=$2 --window-size=$3,$4 --screenshot="$PWD/shots/$1.png" "$5" >/dev/null 2>&1
    # a blank capture is a few kilobytes; a real page is far larger
    [ "$(stat -f%z "shots/$1.png" 2>/dev/null || echo 0)" -gt 30000 ] && return 0
  done
  echo "BLANK CAPTURE: $1" >&2; return 1
}
# the picture shown when someone shares the link (kept in build/assets so every build carries it)
"$C" --headless=new --disable-gpu --hide-scrollbars --blink-settings=preferredColorScheme=1 --window-size=1200,630 --screenshot="$PWD/build/assets/share.png" "file://$PWD/site/assets/share-card.html" >/dev/null 2>&1
cp build/assets/share.png site/assets/share.png
shot desktop-index-light 1 1280 2200 "$B/index.html"
shot desktop-index-dark 0 1280 1400 "$B/index.html"
shot desktop-index-biggest-first 1 1280 1600 "$B/index.html#sort=worth"
shot desktop-index-parent-homeowner 1 1280 1800 "$B/index.html#who=parent,homeowner"
shot desktop-entry-fhsa 1 1280 2600 "$B/breaks/fhsa.html"
shot desktop-entry-proposed 1 1280 2200 "$B/breaks/canada-growth-incentive.html"
shot desktop-deadlines 1 1280 1800 "$B/deadlines.html"
shot desktop-how 1 1280 2400 "$B/how.html"
shot desktop-for-ai 1 1280 1600 "$B/agents.html"
shot phone-index 1 390 2600 "file://$PWD/shots/_phone.html#$B/index.html"
shot phone-entry-fhsa 1 390 2600 "file://$PWD/shots/_phone.html#$B/breaks/fhsa.html"
shot phone-entry-proposed 1 390 2600 "file://$PWD/shots/_phone.html#$B/breaks/canada-growth-incentive.html"
shot phone-index-parent 1 390 2600 "file://$PWD/shots/_phone.html#$B/index.html%23who=parent"
shot phone-deadlines 1 390 2600 "file://$PWD/shots/_phone.html#$B/deadlines.html"
shot phone-index-long 1 390 5200 "file://$PWD/shots/_long.html#$B/index.html"
shot desktop-index-moves 1 1280 1800 "$B/index.html#kind=moves&sort=worth"
rm -f shots/_phone.html shots/_long.html shots/test-*.png
ls shots
