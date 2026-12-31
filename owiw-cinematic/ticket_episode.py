"""Exact owner-approved dialogue and original deterministic story blocking."""
import json, pathlib

def A(who,x,y,act='idle',expr='neutral',**kw):
    return dict(who=who,at=[x,y,0],act=act,expr=expr,**kw)
def C(frm,look,lens=39,to=None,**kw):
    return dict({'from':frm,'look':look,'lens':lens},**({'to':to} if to else {}),**kw)
def S(say,mood,seconds,cam,actors=(),**kw):
    return dict(say=say,mood=mood,seconds=seconds,cam=cam,actors=list(actors),night=True,**kw)
def town(say,mood,seconds,cam,actors=(),**kw):
    return S(say,mood,seconds,cam,actors,**kw)
def near(say,mood,seconds,actors,**kw):
    return S(say,mood,seconds,C([0,-5.2,2.1],[0,0,1.4],42,[.25,-4.6,2.0]),actors,**kw)

P1=[
town("Our world is weird. Imagine living in a town where every New Year's Eve, you receive a golden ticket. You can write the name of one person you want to take into the next year.","hook",9,C([10,-9,10],[0,5,3],28,[5,-8,6]),[A('niko',0,-2,act='walk',to=[0,2,0],ticket='')],crowd=16,fx=['wide_fireworks']),
near("Obviously, I wrote my girlfriend's name. We'd been together for five years.","calm",4,[A('niko',-.55,0,'write','happy',ticket='MARA'),A('mara',.66,.2,'hold','happy',ticket='')],crowd=5),
near("But when I looked at her ticket… she'd written her ex-boyfriend's name.","betray",5,[A('niko',-.55,0,'look_hands','surprised',ticket='MARA'),A('mara',.62,.1,'hold_up','worried',ticket='ARJUN')],crowd=4,ticket_insert=['MARA','ARJUN']),
near("Aww, he's been through so much this year. I hope you understand, Niko.","betray",4,[A('mara',.55,0,'shrug','worried',ticket='ARJUN'),A('niko',-.55,.1,'idle','worried',ticket='MARA')],crowd=4),
S("I understood.","soft",1.6,C([.1,-3.2,2.1],[0,0,1.9],55,[.1,-2.9,2.05]),[A('niko',0,0,'nod','worried')]),
S("At least, that's what I told her.","soft",2.3,C([-.8,-4.0,2.2],[0,0,1.45],48,[-.2,-3.5,2.0]),[A('niko',0,0,'idle','worried',ticket='MARA')]),
S("She went to the party with him. I sat alone outside, watching them kiss through the window.","betray",7,C([-1.9,-6.2,2.0],[.1,1.5,1.65],34,[-1.4,-5.7,2]),[A('niko',-1.15,0,'sit','worried',face=-.35),A('mara',-.39,2.75,'hug','happy',face=1.57,lean_toward=-.13),A('arjun',.39,2.75,'hug','happy',face=-1.57,lean_toward=.13),A('res',-2.8,3.15,'cheer','happy',id=32),A('res',2.6,3.2,'cheer','happy',id=36)],ticket_set='party',party_window=True,bench=True,bench_at=[-1.15,0,0],bench_angle=-.35),
town("Then I noticed an old street sweeper. Everyone had ignored him, and his ticket was blank.","mystery",5,C([-1.6,-5.2,2.0],[0,.35,1.4],40,[-.8,-4.5,2.0]),[A('niko',-1.45,.2,'idle','confused'),A('sweeper',.55,.5,'idle','worried',broom=True,ticket='')],crowd=6),
near("So we crossed out our old choices and wrote each other's names.","reveal",4,[A('niko',-.65,0,'write','happy',ticket='ELIAS'),A('sweeper',.65,0,'write','happy',ticket='NIKO')],crowd=3),
S("At midnight, our tickets started glowing gold. But my girlfriend's turned black.","shock",5,C([.1,-5.3,2],[.1,0,1.55],43,[.1,-4.7,1.9]),[A('niko',-1.3,0,'hold_up','surprised',ticket='ELIAS'),A('sweeper',0,0,'hold_up','surprised',ticket='NIKO'),A('mara',1.35,0,'look_hands','scared',ticket='ARJUN',ticket_state='black')],fx=['fireworks'],crowd=6,ticket_insert=['ELIAS','NIKO','ARJUN'],black_last=True),
town("Then an enormous golden door opened in front of us. The old man looked at me and said something I never expected.","reveal",7,C([-3.2,-7,3.0],[0,5,2.8],29,[-1.6,-5.6,2.7]),[A('niko',-.7,1.5,'look_up','surprised',face=3.14),A('sweeper',.75,1.5,'point','happy',face=3.14)],gate=True,crowd=5),
S("Niko, everything on the other side is going to be yours.","reveal",4,C([-1.1,-4.8,2.1],[0,0,1.65],40,[-.4,-4.2,2.05]),[A('niko',-.65,0,'idle','surprised'),A('sweeper',.65,0,'point','happy')],gate=True,gate_open=True),
S("Come back for Part 2. Because what I saw on the other side changed my entire life.","cliff",5,C([0,-6,2],[0,4.5,2.6],32,[0,-4.5,2]),[A('niko',-.7,1,'walk','surprised',to=[-.7,5,0]),A('sweeper',.7,1,'walk','happy',to=[.7,5,0])],gate=True,gate_open=True,blackout=.01,card='PART 2'),
]
P2=[
S("Turns out, you could only enter the new year with someone who chose you back.","hook",5,C([-2.5,-6.5,2.4],[0,5,2.5],32,[-1.8,-5.6,2.3]),[A('niko',-.7,1,'hold_up','happy',face=3.14,ticket='ELIAS'),A('sweeper',.7,1,'hold_up','happy',face=3.14,ticket='NIKO')],gate=True,gate_open=True),
near("My girlfriend had chosen her ex. Her ex had chosen another girl.","betray",4,[A('mara',-1.2,0,'hold_up','worried',ticket='ARJUN',ticket_state='black'),A('arjun',0,0,'hold_up','worried',ticket='OTHER',ticket_state='black'),A('other',1.2,0,'hold','neutral',ticket='')],crowd=4),
near("And that girl? She'd chosen someone else.","shock",3,[A('arjun',-.65,.1,'idle','surprised'),A('other',.65,0,'hold_up','happy',ticket='SOMEONE ELSE',ticket_state='black')],crowd=4),
S("Meanwhile, the old man and I stepped through the golden door.","reveal",4,C([0,-6.3,2.3],[0,4.8,2.5],32,[0,-4.8,2.3]),[A('niko',-.65,1,'walk','surprised',to=[-.65,6.0,0]),A('sweeper',.65,1,'walk','happy',to=[.65,6.0,0])],gate=True,gate_open=True),
S("I thought we'd entered another town. But there were skyscrapers, private gardens, sports cars and a mansion bigger than our entire neighborhood.","reveal",8,C([0,-19,9],[0,8,4.0],32,[0,-16,7.5]),[A('niko',-.7,0,'look_up','surprised',face=3.14),A('sweeper',.7,0,'point','happy',face=3.14)],ticket_set='estate'),
near("Then the old man took off his dusty jacket. Underneath, he was wearing a perfectly tailored suit.","reveal",5,[A('niko',-.7,0,'idle','surprised'),A('owner',.7,0,'idle','happy',jacket_reveal=True)],ticket_set='estate'),
near("I've owned this city for years. Every New Year's Eve, I dress as a street sweeper to see how people treat me when they think I have nothing.","reveal",9,[A('niko',-.65,0,'idle','surprised'),A('owner',.65,0,'point','happy')],ticket_set='estate'),
near("You were the first person who chose me.","soft",3,[A('niko',-.65,0,'idle','happy'),A('owner',.65,0,'nod','happy')],ticket_set='estate'),
S("He handed me a golden key. He'd named me the heir to his entire billion-dollar fortune.","joy",6,C([0,-6.2,2.15],[0,0,1.4],39,[.12,-5.6,2.05]),[A('niko',-.95,0,'reach','surprised',face=.72,handoff='receive'),A('owner',.95,0,'reach','happy',face=-.72,handoff='give')],ticket_set='estate',key_transfer=True),
S("Nobody back home knew.","mystery",2,C([0,-15,6],[0,8,3],32,[0,-13,5]),[A('niko',0,1,'idle','happy',face=3.14)],ticket_set='estate'),
S("The next morning, my girlfriend texted me.","calm",3,C([1,-5.2,2.2],[0,1.45,1.65],43,[.6,-4.5,2]),[A('niko',0,1.4,'phone','neutral',phone=True)],ticket_set='interior'),
S("Babe, I'm so sorry. Can you come pick me up?","betray",4,C([0,-4.3,1.7],[0,0,1.55],51,[0,-3.9,1.65]),[],ticket_set='interior',message=['Babe, I’m so sorry.','Can you come','pick me up?']),
S("I looked at the fleet of cars outside my new home.","calm",4,C([0,-11,4.5],[0,2.2,1.4],30,[0,-9.5,4]),[A('niko',0,-.3,'look','happy',face=3.14)],ticket_set='estate'),
S("And replied…","mystery",1.6,C([.5,-4.5,2],[0,1.4,1.7],48,[.3,-4,2]),[A('niko',0,1.4,'phone','happy',phone=True)],ticket_set='interior'),
S("I hope you understand.","reveal",3,C([0,-4.1,1.7],[0,0,1.55],51,[0,-3.8,1.65]),[],ticket_set='interior',message=['I hope you','understand.'],reply=True),
S("", "soft", 3.5,C([3.7,-5.8,2.3],[0,1.0,2.0],35,[3.3,-5.2,2.3]),[A('niko',0,1.4,'idle','happy',face=1.8)],ticket_set='interior',final_phone=True,card='She chose her past. He inherited his future.',final_silent=True),
]
def main():
    folder=pathlib.Path(__file__).parent/'stories'
    for i,shots in enumerate((P1,P2),1):
        (folder/f'town_chooses_2027_part{i}.json').write_text(json.dumps(dict(title='THE TOWN THAT CHOOSES WHO ENTERS 2027',part=i,shots=shots),indent=2)+'\n')
if __name__=='__main__':main()
