import sys
spans={1:[(0,4),(8,13)],2:[(0,9)],4:[(0,10)],5:[(0,8)],9:[(3,10)],11:[(0,6)],12:[(4,13)],17:[(0,8)],18:[(2,11)],21:[(4,13)],22:[(0,8)],23:[(3,10)],24:[(0,6)]}
def is3(f):return any(a*25<=f%325<b*25 for a,b in spans.get(1+f//325,[]))
def runs():
 start=0
 for f in range(1,7801):
  if f==7800 or is3(f)!=is3(start) or f%325==0:
   yield int(is3(start)),start,f
   start=f
if __name__=='__main__':
 for x,a,b in runs():
  group=int(sys.argv[1])
  n=a//325+1
  if not x and (int(a>=2600)+int(a>=4550)==group or group==3 and n<=5 or group==4 and n in [14,16,18] or group==5 and n in [6,7,16,18]): print(a,b)
