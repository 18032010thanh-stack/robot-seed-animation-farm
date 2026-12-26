import sys
exec('spans='+open('motion.py').read().split('\nspans=')[1].split('args=sys')[0])
def runs():
 start=0
 for f in range(1,7801):
  if f==7800 or is3(f)!=is3(start) or f%325==0:
   yield int(is3(start)),start,f
   start=f
if __name__=='__main__':
 for x,a,b in runs():
  if (sys.argv[1]=="5" and x==0 and 1+a//325 in [8,11,21,22]) or (sys.argv[1]=="4" and x==0 and 1+a//325 in [6,7,8,10,12,14,15,17,18,19,20,21,24]) or (sys.argv[1]=="3" and ((x==1 and 1+a//325==4) or (x==0 and 1+a//325 in [8,9,10,11,16,19,21,22,24]))) or x==int(sys.argv[1]) or (sys.argv[1]=="2" and x==1 and 1+a//325 in [1,2,5,21,22,24]): print(a,b)
