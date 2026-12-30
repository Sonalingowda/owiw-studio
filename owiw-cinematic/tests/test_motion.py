import math,sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from motion import step_target,solve_leg,rigid_leg_pose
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
    def test_rigid_legs_support_and_swing(self):
        for step,lift in ((.54,.10),(.70,.20)):
            for i in range(101):
                d=i*step/50
                angles,lifts,bz=rigid_leg_pose(d,step,lift)
                heights=[1.12+min(-.32*math.sin(a),.18*math.sin(a))-1.12*math.cos(a)+z+bz
                         for a,z in zip(angles,lifts)]
                self.assertAlmostEqual(min(heights),0.,places=7)
                self.assertLessEqual(max(heights),lift+1e-7)
                self.assertTrue(all(abs(a)<.35 for a in angles))
if __name__=='__main__':unittest.main()
