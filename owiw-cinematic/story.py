"""Writes the two episode files from the approved script. Edit here, then run: python story.py"""
import json, os
def A(who, at, face=0.0, **k): return dict(who=who, at=at, face=face, **k)
def C(frm, look, to=None, look_to=None, lens=45, fstop=None):
    d = dict([('from', frm), ('look', look), ('lens', lens)])
    if to: d['to'] = to
    if look_to: d['look_to'] = look_to
    if fstop: d['fstop'] = fstop
    return d
def S(sec, say, mood, cam, **k): return dict(seconds=sec, say=say, mood=mood, cam=cam, **k)
def N(**k): return A('niko', k.pop('at', (0, 1, 0)), k.pop('face', 0.0), **k)

p1 = [
 S(3, "Our world is weird.", 'hook', C((5, -44, 24), (0, 14, 3), to=(1.5, -24, 12), look_to=(0, 12, 5), lens=30), crowd=14, papers=True, fx=['fireworks']),
 S(4, "Imagine living in a town where, every New Year's Eve, you can erase one thing from your past. Forever.", 'hook',
   C((1.5, -9, 1.2), (0, 11, 5.5), to=(.8, -5, 1.0), look_to=(0, 11, 7.5), lens=30), crowd=14, papers=True, fx=['fireworks']),
 S(5, "You simply write down what you wish had never happened,", 'calm',
   C((2.0, -3.6, 2.3), (0, 0, 1.4), to=(1.2, -3.0, 2.1), lens=50, fstop=2.2), crowd=8, actors=[A('res', (0, 0, 0), .25, id=3, act='write', paper=True, expr='worried')]),
 S(6, "and at midnight, the clock erases it, along with everything that happened because of it.", 'mystery',
   C((.3, -6.4, 1.6), (0, 0, 2.25), to=(0, -5.5, 1.7), lens=45, fstop=2.0), crowd=8, still=.4, fx=['umbrella'], actors=[A('grandpa', (0, .5, 0), 0, act='hold_up', expr=[(0, 'neutral'), (.6, 'surprised')])]),
 S(3, "Niko knew exactly what he wanted to forget.", 'calm', C((-1.2, -3.4, 2.5), (0, 1, 1.95), to=(-.7, -2.4, 2.35), lens=65, fstop=1.8),
   crowd=8, papers=True, actors=[N(act='hold', paper=True, expr='worried')]),
 S(5, "Months ago, he'd tripped in front of the entire town and accidentally rung the emergency bell.", 'calm',
   C((-.3, 3.2, 2.6), (2.35, 7.5, 1.85), to=(.05, 3.7, 2.45), look_to=(2.35, 7.5, 1.85), lens=34), crowd=10, fx=['bell'], actors=[N(at=(2.45, 7.9, 0), face=-.55, act='fall', expr='scared')]),
 S(5, "Everyone laughed at him.", 'soft', C((3.0, 2.0, 2.6), (-.3, 7.5, 1.4), to=(2.4, 3.0, 2.3), lens=38), crowd=16, crowd_act='laugh',
   actors=[N(at=(.3, 8.0, 0), face=.4, act='look_hands', expr='worried')]),
 S(5, "He wrote, the day I fell.", 'quiet', C((-2.9, 7.7, 2.0), (.15, 10.0, 1.75), to=(-2.45, 8.05, 1.95), lens=50, fstop=1.8), actors=[N(at=(.6, 9.65, 0), face=-2.45, act='write_to_slot', paper=True, drop_paper=True, expr='worried')], fx=['gears']),
 S(7, "But when the clock started previewing his wish, something went horribly wrong.", 'mystery',
   C((0, -10, 1.6), (0, 11, 6.0), to=(0, -6, 1.3), look_to=(0, 11, 7.0), lens=32), crowd=10, fx=['disaster', 'ghosts'], crowd_expr='scared', crowd_act='look_up', clock_speed=14),
 S(5, "Niko ran to cancel his wish.", 'danger', C((-3.65, 1.5, 1.45), (0, .08, 1.32), lens=36), track='niko', fx=['disaster'],
   crowd=6, crowd_expr='scared', actors=[N(at=(.4, 4.0, 0), to=(.1, 9.7, 0), face=3.14, act='run', expr='scared')]),
 S(3, "But the paper was already locked inside the clock.", 'danger', C((-3.1, 6.3, 2.2), (.1, 10.0, 2.15), to=(-2.6, 6.8, 2.15), lens=46, fstop=2.4), fx=['disaster', 'redwindow'],
   actors=[N(at=(.6, 9.4, 0), face=-2.45, act='pound', expr='scared')]),
 S(3, "And now, even his own hands were disappearing.", 'quiet', C((0, -2.2, 2.2), (0, .65, 1.65), to=(0, -1.8, 2.1), lens=38, fstop=4.0), fx=['disaster', 'wave', 'digits'],
   digits=(10, 12), wave=(36, 26, 5, 9), actors=[N(act='look_hands', expr='scared', fade_hands=True)]),
 S(4, "I only wanted to erase one embarrassing moment. Why is my entire town disappearing?", 'cliff',
   C((0, -5.5, .7), (0, 6, 4.0), to=(0, -4.6, .6), look_to=(0, 8, 5.0), lens=28), fx=['disaster', 'wave'], wave=(30, 17, 9, 14), actors=[N(at=(0, .4, 0), act='look_up', expr='scared')]),
 S(2, "Come back for Part 2 to find out what happens to me.", 'cliff', C((0, -2.5, 2.1), (0, 1, 2.0), to=(0, -1.7, 2.1), lens=50), fx=['wave'], wave=(16, 6, 12, 15),
   actors=[N(expr='scared', act='idle')], blackout=.55, still=.3, card='THE TOWN THAT ERASES ITS PAST\nPART 2'),
]
p2 = [
 S(4, "Niko tried to erase his most embarrassing memory.", 'danger', C((0, -5.5, .7), (0, 6, 4.0), to=(0, -4.8, .65), lens=28), fx=['disaster', 'wave'],
   wave=(30, 20, 9, 13), actors=[N(at=(0, .4, 0), act='look_up', expr='scared')]),
 S(4, "Instead, he was about to erase his entire town. And he had ten seconds to stop it.", 'danger', C((2.5, 1.0, 3.5), (0, 10.3, 7.8), to=(1.2, 4.0, 5.5), lens=45),
   fx=['disaster', 'wave', 'digits'], digits=(7, 10), wave=(36, 24, 8, 13)),
 S(5, "Then the clock showed him something he'd never seen.", 'mystery', C((1.6, -2.2, 2.4), (0, 1, 2.0), to=(.6, -1.3, 2.25), lens=60, fstop=1.6),
   actors=[N(act='look_up', expr=[(0, 'confused'), (.6, 'surprised')])]),
 S(5, "When he accidentally rang that bell, workers rushed to inspect the mountain dam.", 'calm', C((-5, 17, 3.4), (0, 40, 6.2), to=(-3.5, 21, 3.2), lens=32), fx=['workers', 'crackonly'],
   actors=[A('res', (x, 32 + n * .7, 0), 3.14, id=40 + n, act='run', to=(x * .6, 36.5 + n * .5, 0), worker=True, expr='worried') for n, x in enumerate((-2.2, -.4, 1.5, 2.6))]),
 S(4, "They discovered a massive crack and repaired it just before it collapsed.", 'mystery', C((3.5, 25, 3.0), (-.2, 39.5, 5.0), to=(2.2, 28.5, 3.0), lens=34), fx=['workers'],
   actors=[A('res', (-1.3, 34.2, 0), 2.7, id=40, act='reach', worker=True, expr='surprised'), A('res', (1.0, 37.4, 0), 3.14, id=41, act='pound', worker=True, expr='worried'),
           A('res', (-.6, 37.8, 0), 3.14, id=42, act='pound', worker=True, expr='worried')]),
 S(10, "Without his mistake, nobody would have discovered the crack. The flood would have destroyed the town months ago. The embarrassing moment Niko hated was the exact reason everyone was alive.", 'soft',
   C((0, -17, 9), (0, 10, 3.5), to=(0, -13, 7), lens=32), split=True, crowd=14),
 S(6, "Niko couldn't make another wish. But a little girl beside him still had her blank paper.", 'mystery', C((-2.2, 5.6, 1.9), (0, 9.4, 1.1), to=(-1.6, 6.3, 1.75), lens=45, fstop=2.0),
   fx=['disaster'], actors=[N(at=(-.55, 9.3, 0), face=.5, act='idle', expr=[(0, 'worried'), (.55, 'surprised')]), A('girl', (.55, 9.3, 0), -.4, act='hold', paper=True, expr='worried')]),
 S(4, "He grabbed a pencil and whispered three words: Niko's last wish.", 'whisper', C((.2, 6.6, 1.5), (0, 9.4, 1.15), to=(.1, 7.4, 1.4), lens=60, fstop=1.6),
   fx=['disaster'], actors=[N(at=(-.38, 9.3, 0), face=.6, act='whisper', turn=.35, pencil=True, expr='worried'), A('girl', (.38, 9.3, 0), -.45, act='write', paper=True, expr='surprised')]),
 S(4, "She dropped it into the clock with one second remaining.", 'danger', C((2.4, 7.6, 1.7), (0, 10.2, 1.4), to=(1.7, 8.3, 1.65), lens=48, fstop=2.0),
   fx=['disaster', 'digits'], digits=(1, 3), digits_at=(0, 10.1, 2.55), digits_size=.36, actors=[A('girl', (.1, 9.65, 0), 3.0, act='reach', paper=True, drop_paper=True, expr='worried')]),
 S(4, "Her wish erased his wish. The wave vanished. The town returned.", 'reveal', C((0, 7.3, 1.5), (0, 10.2, 1.3), to=(0, 6.6, 1.55), lens=45),
   fx=['wishes', 'digits'], still=.48, digits=(0, 0), digits_at=(0, 10.1, 2.55), digits_size=.36),
 S(5, "And when Niko opened his eyes, he saw what the town had been hiding beneath a giant cloth all evening.", 'reveal',
   C((1.7, -1.0, 3.1), (4.6, 5.0, 2.05), to=(2.6, .8, 2.9), look_to=(4.6, 5.0, 2.2), lens=42), fx=['unveil'], revealed=False, crowd=12, crowd_act='cheer'),
 S(3, "They weren't laughing at him anymore.", 'soft', C((-2.6, -1.6, 2.4), (.6, 3.0, 1.6), to=(-2.0, -1.0, 2.3), lens=45, fstop=2.4), revealed=True,
   crowd=14, crowd_act='cheer', actors=[N(at=(.3, 2.2, 0), face=-.25, expr=[(0, 'surprised'), (.5, 'happy')])]),
 S(2, "They'd named him their hero of 2026. His worst memory had become their greatest one.", 'soft', C((4.05, -1.25, 2.1), (4.05, 4.6, 2.25), to=(4.1, -1.0, 2.15), look_to=(4.05, 4.6, 2.4), lens=32),
   revealed=True, fx=['gold'], crowd=6, crowd_positions=[(1.1,6.0),(2.0,7.0),(3.3,7.5),(5.8,7.0),(2.0,8.0),(5.6,8.0)], crowd_act='cheer', actors=[N(at=(3.5, 4.2, 0), face=-.2, expr='happy')], card='Not every mistake belongs in the past.'),
]
DAY = {1: (5, 6), 2: (3, 4)}   # memories and explanations play in daylight
for n, shots in ((1, p1), (2, p2)):
    for i, s in enumerate(shots): s['night'] = i not in DAY[n]
os.makedirs('stories', exist_ok=True)
for n, shots in ((1, p1), (2, p2)):
    json.dump(dict(title='The Town That Erases Its Past', part=n, shots=shots), open(f'stories/erases_part{n}.json', 'w'), indent=1)
