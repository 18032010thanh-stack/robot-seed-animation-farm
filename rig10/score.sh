set -euo pipefail
ffmpeg -nostdin -loglevel error -y -i part0.m4a -i patch.m4a -i part1.m4a -i part2.m4a -i part3.m4a -i part4.m4a -i part5.m4a -filter_complex "
[0:a]atrim=end=82,asetpts=PTS-STARTPTS,dynaudnorm=f=350:g=19:m=10:p=.78:r=.078:b=1[intro];
[1:a]atrim=end=61,asetpts=PTS-STARTPTS,atempo=.838,apad,atrim=duration=72,volume=-3dB[breakfast];
[intro][breakfast]acrossfade=d=3:c1=qsin:c2=qsin[a];
[2:a]dynaudnorm=f=400:g=15:m=10:p=.77:r=.078:b=1[a1];
[3:a]dynaudnorm=f=400:g=15:m=10:p=.77:r=.078:b=1[a2];
[4:a]dynaudnorm=f=400:g=15:m=10:p=.77:r=.078:b=1[a3];
[5:a]dynaudnorm=f=400:g=15:m=13:p=.77:r=.078:b=1[a4];
[6:a]dynaudnorm=f=400:g=15:m=10:p=.77:r=.078:b=1[a5];
[a][a1]acrossfade=d=1:c1=qsin:c2=qsin[x];[x][a2][a3][a4][a5]concat=n=5:v=0:a=1,alimiter=limit=.83:level=0:latency=1,apad,atrim=duration=900,afade=t=in:d=0.2,afade=t=out:st=897.5:d=2.5[score]" -map '[score]' -ar 48000 -c:a aac -b:a 144k music.m4a
