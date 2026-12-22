"""Run every demo in order:  python3 algorithm/run_all.py"""
import glob
import os
import subprocess
import sys

here = os.path.dirname(os.path.abspath(__file__))
for f in sorted(glob.glob(os.path.join(here, "0*.py"))):
    print(f"\n\n##### {os.path.basename(f)} " + "#" * 50)
    subprocess.run([sys.executable, f], check=True)
