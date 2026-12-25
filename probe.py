import subprocess,os
os.environ['LIMIT']=''; os.environ['MINUTES']='64'
subprocess.run(['python','-u','sa/read.py','hnak'])
os.makedirs('data',exist_ok=True); os.rename('out/hnak.csv','data/prices-hnak.csv')
