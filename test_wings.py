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
