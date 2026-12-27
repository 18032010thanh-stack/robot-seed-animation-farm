set -e
mkdir -p test qa
g++ -std=gnu++17 -O2 stage.cpp -o film -l:libcairo.so.2
./film 512 "$@"
montage $(printf 'test/%03d.png ' "$@") -tile 3x -geometry '348x196+1+1' qa/proof.jpg
