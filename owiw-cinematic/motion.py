"""Deterministic two-leg sagittal IK. No character geometry is replaced."""
import math

def smooth(x):
    x=max(0., min(1.,x)); return x*x*(3-2*x)

def step_target(distance, step, side, lift):
    """Local forward-axis (negative Y) ankle position; stance is planted in world space.
    distance and step are in character-local metres.
    """
    phase=(distance/(2*step)+side*.5)%1.
    if phase<.5:
        return -step*.5+2*step*phase,0.
    swing=(phase-.5)*2
    return step*.5-step*smooth(swing),lift*math.sin(math.pi*swing)

def solve_leg(y,z,upper=.52,lower=.55):
    """Return hip, knee bends for a hip-relative ankle target; clamp unreachable targets."""
    r=math.hypot(y,z)
    d=max(abs(upper-lower)+1e-5,min(upper+lower-1e-5,r))
    a=math.atan2(y,-z)
    hip=a-math.acos(max(-1.,min(1.,(upper*upper+d*d-lower*lower)/(2*upper*d))))
    knee=math.pi-math.acos(max(-1.,min(1.,(upper*upper+lower*lower-d*d)/(2*upper*lower))))
    return hip,knee


def rigid_leg_pose(distance, step, lift):
    """Whole-leg pendulum gait: hip rotation, hip lift, and support height.

    The shoes stay rigidly attached. The support foot's bounding sole corner
    sits on the floor; the other entire leg lifts clear during its swing.
    """
    length=1.12
    angles=[]; clearances=[]; bottoms=[]
    for side in (0,1):
        y, clearance=step_target(distance,step,side,lift)
        angle=math.asin(max(-.75,min(.75,y/length)))
        # Sole spans local y [-.32, .18], z=-1.12 at the bottom.
        bottom=length + min(-.32*math.sin(angle),.18*math.sin(angle))-length*math.cos(angle)
        angles.append(angle); clearances.append(clearance); bottoms.append(bottom)
    stance=0 if clearances[0]<=clearances[1] else 1
    body_z=-bottoms[stance]
    hip_lifts=[clearances[k]-bottoms[k]-body_z for k in (0,1)]
    return angles,hip_lifts,body_z
