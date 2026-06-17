import os,sys,subprocess
from pathlib import *
dir=Path.cwd
args = [sys.executable, os.path.join(dir,'SYS32','MAIN','main.py')]
subprocess.run(args)