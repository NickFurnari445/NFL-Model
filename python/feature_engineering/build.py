"""Run all feature stages in isolated processes and stop on the first failed check."""
from pathlib import Path
import subprocess,sys,os
stages=['base','teams','ratings','schemes','players','registry','export','tests']
archive=str(Path(__file__).resolve().parents[1]/"vintage.py")
for stage in stages:
    env={**os.environ,'OPENBLAS_NUM_THREADS':'1','FIELDIQ_STAGE':'build'}
    subprocess.run([sys.executable,'-u',str(Path(__file__).with_name(stage+'.py'))],check=True,env=env)
subprocess.run([sys.executable,archive,'features'],check=True)
