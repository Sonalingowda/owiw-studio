import math,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from motion import step_target,solve_leg
class Gait(unittest.TestCase):
    def test_stance_planted(self):
        # Distance increases but relative foot moves backward equivalently.
        vals=[step_target(d,.54,0,.13)[0]-d for d in (.01,.10,.27,.45)]
        self.assertLess(max(vals)-min(vals),1e-8)
    def test_ik(self):
        for y,z in [(.25,-.91),(-.31,-.95),(0,-.75)]:
            h,k=solve_leg(y,z)
            self.assertAlmostEqual(.52*math.sin(h)+.55*math.sin(h+k),y,places=5)
            self.assertAlmostEqual(-.52*math.cos(h)-.55*math.cos(h+k),z,places=5)
    def test_swing_lift(self):
        self.assertAlmostEqual(step_target(.81,.54,0,.2)[1],.2)
if __name__=='__main__':unittest.main()
