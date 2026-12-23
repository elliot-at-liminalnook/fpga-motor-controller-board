#!/bin/bash
# Compares every built file with the copy on a server: bash tools/compare-live.sh https://getairunning.com
B=$1; P=$(cd "$(dirname "$0")/../public" && pwd); bad=0
while read -r f; do u=${f#$P}; u=${u%/index.html}; u=${u%index.html}; case $u in /_redirects) continue;; *.html) u=${u%.html};; esac; [ "$u" = /404 ] && continue
 a=$(curl -s --retry 3 "$B${u:-/}" | sha256sum | cut -c1-64); b=$(sha256sum "$f" | cut -c1-64); [ "$a" = "$b" ] || { echo "DIFFERENT ${u:-/}"; bad=1; }; done < <(find $P -type f)
[ $bad = 0 ] && echo "every file matches"
for u in /teams /results.html /nope /twilio/wrong/voice; do echo "$u $(curl -s -o /dev/null -w '%{http_code} %{redirect_url}' -X $([ $u = /twilio/wrong/voice ] && echo POST || echo GET) $B$u)"; done
