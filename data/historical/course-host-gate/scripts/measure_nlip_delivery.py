# SPDX-License-Identifier: MIT
"""Run only the deterministic delivery performance matrix, never pilot/model code."""
import argparse,json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from memlife.nlip.delivery_performance import performance,performance_worker
p=argparse.ArgumentParser()
p.add_argument('command',choices=['run','worker'])
p.add_argument('--profile',type=int,choices=[256,4096])
p.add_argument('--arm',choices=['OFF','ON'])
p.add_argument('--replicate',type=int)
a=p.parse_args()
if a.command=='worker': result=performance_worker(a.profile,a.arm,a.replicate,json.load(sys.stdin))
else:
    folder,result=performance()
    result={'attempt_directory':str(folder.relative_to(Path(__file__).resolve().parents[1])),'summary':result}
print(json.dumps(result,allow_nan=False))
