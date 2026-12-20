import hashlib
import json
import unittest
from run import pose, SPEED


class Cycle(unittest.TestCase):
    def test_source(self):
        # Measured independently on the original ep4 frames 300..479.
        ref = []
        for n in range(300,480):
            t = n/60
            x = 72*t + 168*(t-4.5)
            p = pose(x-364,610,364)
            self.assertEqual(len(p),13)
            ref.append([[round(p[k].real,6),round(p[k].imag,6)] for k in sorted(p)])
        digest = hashlib.sha256(json.dumps(ref,separators=(',',':')).encode()).hexdigest()
        self.assertEqual(digest, '80103df866e8b5374be686d6e912d9fccc84b9d73ee7d27b8958666070bd46ec')

    def test_contact_and_repeat(self):
        for i, side in enumerate(('front_', 'back_')):
            start = i*80
            for frame in range(40):
                x = start+frame*SPEED/60
                j = pose(x)
                if frame < 13:
                    self.assertAlmostEqual(j[side+'ankle'].real, start+25.48)
                    self.assertAlmostEqual(j[side+'toe'].imag,-3)
                for key,v in pose(x+160).items():
                    self.assertAlmostEqual(abs(v-160-j[key]),0)
