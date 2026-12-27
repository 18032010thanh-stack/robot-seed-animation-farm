set -eu
mkdir -p qa
TRACE=1 PIPE=1 ./film 16 $(python3 -c 'from segments import is3;print(*(i for i in range(7800) if not is3(i)))') >/dev/null 2>qa/check
awk -F, '/reach|excess/{print $1,int($2/325)+1,$3}' qa/check|sort|uniq -c
