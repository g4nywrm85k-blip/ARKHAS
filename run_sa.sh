# last night's Saudi file -> matched draft data
cd /home/claude/sa-site; S=../sa; export DAY=${DAY:-$(date +%F)}
git -C ../saudi-wt fetch -q origin data-sa; F=$(git -C ../saudi-wt ls-tree --name-only FETCH_HEAD | grep '^prices-sa-' | sort | tail -1); git -C ../saudi-wt show FETCH_HEAD:$F | gunzip > $S/night.csv; echo "$F"; git -C ../saudi-wt show FETCH_HEAD:health-${F:10:10}.txt | tail -3
EX=""; if ! grep -q '^extra,' $S/night.csv; then for i in 1 2 3; do git -C ../extra-wt fetch -q origin test-ex-$i 2>/dev/null && git -C ../extra-wt show FETCH_HEAD:new.csv.gz | gunzip > $S/ex_$i.csv && EX="$EX $S/ex_$i.csv"; done; fi
rm -f data/prices-*.csv; HN=""; grep -q "^hnak," $S/night.csv || HN="$S/hnak.csv"; MORE=""; mkdir -p $S/more; if git -C ../saudi-wt fetch -q origin data-sa-more 2>/dev/null; then rm -f $S/more/*; for f in $(git -C ../saudi-wt ls-tree --name-only FETCH_HEAD | grep '^more-'); do git -C ../saudi-wt show FETCH_HEAD:$f | gunzip > $S/more/${f%.gz}; done; MORE=$(ls $S/more/*.csv 2>/dev/null); fi
python3 conv_sa.py data/prices-$DAY.csv $EX $HN $S/night.csv $MORE $([ -f $S/mumz_full.csv ] && echo $S/mumz_full.csv)
rm -f data/ids.json.gz.bak data/seen.json.gz site/history.json; COUNTRY=sa python3 match.py; python3 stat.py
