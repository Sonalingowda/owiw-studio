"""Stable square geography and reusable crowd slots, independent of Blender."""
import math
LANDMARKS={'clock':(0,4,0),'bell':(-3.3,3,3.22),'statue':(4,5,.60),'dam':(0,5,0)}
ENVIRONMENTS={'night','day','snow','storm'}
def environment_for(shot):
    default='day' if shot.get('action') in ('bell_mishap','dam_repair') else 'night'
    return shot.get('environment',default)
def crowd_slots(action):
    # Slots avoid the central path and retain stable geography within the square.
    if action=='bell_mishap':
        return [(-1.1+(i%2)*.95,4.8+(i//2)*.95,0,1.2) for i in range(8)]
    if action in ('restore_reveal','hero_payoff'):
        return [(.3+(i%2)*.9,4.8+(i//2)*.9,0,-.9) for i in range(8)]
    return [((-1 if i%2==0 else 1)*(2.1+.42*(i//2)),1.0+(i//2)*1.25,0,.35 if i%2==0 else -.35) for i in range(8)]
