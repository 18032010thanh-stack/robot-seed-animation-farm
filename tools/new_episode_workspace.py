"""Compatibility entry point. The V4 master.py is authoritative."""
from pathlib import Path
import argparse,json
from master import prepare,LOCK
p=argparse.ArgumentParser(description=__doc__);p.add_argument('destination',type=Path);p.add_argument('--episode',choices=LOCK,default='EP03_R07');p.add_argument('--candidate',action='store_true');p.add_argument('--exact',action='store_true');a=p.parse_args()
print(json.dumps(prepare(a.episode,a.destination,a.candidate,a.exact),indent=2,ensure_ascii=False))
