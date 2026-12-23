import sys,stores,run
N=[s["name"] for s in stores.STORES if s.get("section") or s.get("tags")]
sys.argv=["run.py"]+N; run.main()
