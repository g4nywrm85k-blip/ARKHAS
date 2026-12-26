import subprocess,os,shutil,glob
subprocess.run('python -u sa/more.py mumz 0',shell=True,env={**os.environ,'PARTS':'1','MINUTES':'62'})
os.makedirs('data',exist_ok=True)
for f in glob.glob('out/mumz-0.csv'): shutil.copy(f,'data/prices-mumz.csv')
