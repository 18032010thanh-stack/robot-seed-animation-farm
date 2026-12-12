"""Compatibility entry point for the V4 source/package verifier."""
import argparse,json
from master import verify
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--public',action='store_true');p.add_argument('--numeric',action='store_true');a=p.parse_args()
print(json.dumps(verify(a.public,a.numeric),indent=2,ensure_ascii=False))
