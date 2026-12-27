#!/bin/bash
# builds the public Saudi site from the latest Saudi price branches; the result goes to the branch site-sa (see saudi-site.yml)
set -euo pipefail
show(){ git show "$1:$2"; }
git fetch -q --depth 1 origin data-sa && D=$(git rev-parse FETCH_HEAD)
git fetch -q --depth 1 origin data-sa-more && M=$(git rev-parse FETCH_HEAD)
git fetch -q --depth 1 origin site-sa && O=$(git rev-parse FETCH_HEAD)
git fetch -q --depth 1 origin main && git checkout -q FETCH_HEAD -- site/index.html site/habib.js site/logo.svg site/logo.png site/app-180.png sug.py
export DAY=$(TZ=Asia/Riyadh date +%F)
mkdir -p ../sa/more data site
F=$(git ls-tree --name-only $D | grep '^prices-sa-' | sort | tail -1); show $D $F | gunzip > ../sa/night.csv
for f in $(git ls-tree --name-only $M | grep '^more-'); do show $M $f | gunzip > ../sa/more/${f%.gz}; done
show $O static/stock2.json > ../sa/stock2.json
# one fuller read of the big baby shop, made 26 Dec: used for 3 days only, so no old price stays on the site
EXTRA=""; if [[ "$DAY" < "2026-12-30" ]]; then show $O static/mumz_full.csv.gz | gunzip > ../sa/mumz_full.csv; EXTRA=../sa/mumz_full.csv; fi
for f in ids.json.gz seen.json.gz; do show $O state/$f > data/$f; done
show $O state/history.json.gz | gunzip > site/history.json
python3 conv_sa.py data/prices-$DAY.csv ../sa/night.csv $(ls ../sa/more/*.csv) $EXTRA
COUNTRY=sa python3 match.py
python3 sug.py site
python3 build_sa.py /tmp/sa live
python3 sug.py /tmp/sa
# never replace a good site with a broken or half-empty one
N=$(python3 -c "import json;print(len(json.load(open('data/list.json'))['items']))")
OLD=$(show $O state/count)
echo "products $N, last time $OLD"
[ "$N" -ge $((OLD*85/100)) ] || { echo "too few products, keeping the old site"; exit 1; }
test -s /tmp/sa/index.html && test -s /tmp/sa/d/top.json
mkdir -p /tmp/pub/state /tmp/pub/static
tar -czf /tmp/pub/sa.tar.gz -C /tmp/sa .
cp data/ids.json.gz data/seen.json.gz /tmp/pub/state/; gzip -9c site/history.json > /tmp/pub/state/history.json.gz; echo $N > /tmp/pub/state/count
show $O static/stock2.json > /tmp/pub/static/stock2.json; show $O static/mumz_full.csv.gz > /tmp/pub/static/mumz_full.csv.gz
