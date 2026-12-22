#!/usr/bin/env bash
# Fetch official pages into the git-ignored raw folder. Run through bin/light.
# Usage: fetch.sh NAME URL [NAME URL ...]
set -u
D="$(cd "$(dirname "$0")/../../data/raw" && pwd)/cutoff-replication"; mkdir -p "$D"
while [ $# -ge 2 ]; do
  mkdir -p "$D/$1"; f="$D/$1/source.bin"
  curl -sSL -m 25 --max-filesize 60000000 -A "Mozilla/5.0 (X11; Linux x86_64)" -o "$f" "$2"
  case "$(file -b "$f")" in
    PDF*) pdftotext -layout "$f" "$D/$1/source.txt";;
    *) python3 -I - "$f" > "$D/$1/source.txt" <<'PY'
import sys,re,html
s=open(sys.argv[1],errors='replace').read()
s=re.sub(r'(?is)<(script|style).*?</\1>',' ',s)
s=re.sub(r'(?i)</(tr|p|div|li|h\d)>|<br[^>]*>','\n',s)
s=html.unescape(re.sub(r'<[^>]+>',' ',s))
print('\n'.join(x for x in (re.sub(r'\s+',' ',l).strip() for l in s.split('\n')) if x))
PY
  esac
  echo "$1 | $2 | $(date -u +%FT%TZ) | $(sha256sum "$f" | cut -c1-64)" | tee -a "$D/sources.txt"
  shift 2
done
