from wings import *
import unittest

class Flight(unittest.TestCase):
 def test_tower(self):
  for n in range(FRAMES):
   t=n/60
   for i in range(7):
    p=center(t,i)
    if 120<p.real<260:
     if i<2:self.assertGreater(t,CUT[i])
     else:self.assertLess(p.imag,-686)
    if i>=2 and abs(t-CUT[min(i,3)])<.06 and abs(p.real+20)<51:
     self.assertLess(p.imag,-140)
 def test_pose(self):
  for i in range(6):
   prev=None
   for n in range(FRAMES):
    p=body(n/60,i)
    if prev:
     for k in p:self.assertLess(abs(p[k]-prev[k]),22,(i,n,k))
    prev=p
 def test_story(self):
  self.assertLess(-body(3.6,0)["head"].imag+12,145)
  self.assertLess(bird(14.8).imag,-679)
  self.assertAlmostEqual(center(.88,0).real,0)
  self.assertAlmostEqual(center(5.75,1).real,0)
 def test_flight_articulation(self):
  for i in range(2,9):
   start=LIFT if i==2 else 31.54+.64*(i-3)
   for n in range(20, 650 if i==2 else 246):
    j=body(start+n/60,i)
    self.assertGreater(j['shoulder'].real,j['hip'].real)
    for side in ('front_', 'back_'):
     self.assertAlmostEqual(abs(j['hip']-j[side+'knee']),34)
     self.assertAlmostEqual(abs(j[side+'ankle']-j[side+'knee']),34)
     self.assertAlmostEqual(abs(j[side+'toe']-j[side+'ankle']),10)
     self.assertLess(j[side+'toe'].imag,0)
   for side in ('front_','back_'):
    offsets=[]
    for frame in range(24,148):
     p=body(start+frame/60,i)
     offsets.append((p[side+'knee']-p['hip']).real)
    self.assertGreater(max(offsets)-min(offsets),12)
 def test_clearance_flight(self):
  for n in range(1157,1800):
   j=body(n/60,2)
   for v in j.values():
    if 126<v.real<260:self.assertLess(v.imag,-690)
    if 19.94<n/60<20.36 and -35<v.real<-6:self.assertLess(v.imag,-152)
