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
  if x==int(sys.argv[1]): print(a,b)
