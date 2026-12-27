"""Scheduled entry point. Keep the report and all errors out of notifications."""
from pathlib import Path
import os
import subprocess
import sys

ROOT=Path(__file__).resolve().parent

def daily():
    try:
        result=subprocess.run([sys.executable,'-EsB','publish.py','--daily'],
                              cwd=ROOT,capture_output=True,timeout=900)
        if result.returncode==0:
            return 0
    except (OSError,subprocess.TimeoutExpired):
        pass
    message='Activity card refresh failed. Check the local installation.'
    print(message,file=sys.stderr)
    if sys.platform=='darwin':
        command=['osascript','-e',f'display notification "{message}" with title "T3 Token Activity Card"']
    elif os.name=='nt':
        command=['msg',os.environ.get('USERNAME',''),message]
    else:
        command=['notify-send','T3 Token Activity Card',message]
    try:
        subprocess.run(command,timeout=10,capture_output=True)
    except (OSError,subprocess.TimeoutExpired):
        pass
    return 1

if __name__=='__main__':
    sys.exit(daily())
