set -euo pipefail
cd "$(dirname "$0")"
edges=(0 250 515 875 1100 1290 1492 1700)
for i in {0..6};do
 A=${edges[i]} B=${edges[i+1]} bash film.sh
done
bash finish.sh
