cd /home/claude/sa-site; S=../sa
for i in 1 2 3; do git -C /home/claude/extra-wt fetch -q origin test-ex-$i 2>/dev/null && git -C /home/claude/extra-wt show FETCH_HEAD:new.csv.gz | gunzip > $S/ex_$i.csv; done
git -C /home/claude/probe-wt fetch -q origin test-khun 2>/dev/null && git -C /home/claude/probe-wt show FETCH_HEAD:new.csv.gz | gunzip > $S/d_khun.csv
git -C /home/claude/jarir-wt fetch -q origin test-st4 2>/dev/null && git -C /home/claude/jarir-wt show FETCH_HEAD:new.csv.gz | gunzip > $S/stock2.json
python3 conv_sa.py data/prices-2026-12-25.csv $(ls $S/ex_?.csv 2>/dev/null) $S/d4.csv $S/d5.csv $S/d6.csv $S/d8.csv $(ls $S/d_khun.csv 2>/dev/null) $S/d_zag.csv $S/d_lg.csv $S/d_sony.csv $S/d_sam.csv $S/d_apple.csv $S/d_bh.csv
rm -f data/ids.json.gz data/seen.json.gz site/history.json; COUNTRY=sa python3 match.py; python3 stat.py
