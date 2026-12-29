/* Original animated toy-town renderer. Actor poses and expressions follow timed
   visual events; the narrator is off-screen and never controls mouths. */
const LegacyRenderer=(()=>{
const W=540,H=960;let ctx;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x)),mix=(a,b,t)=>a+(b-a)*t,ease=t=>{t=clamp(t);return t*t*(3-2*t)},pulse=t=>Math.sin(clamp(t)*Math.PI);
const shade=(hex,p)=>{let h=hex.slice(1);if(h.length!==6)return hex;return '#'+[0,2,4].map(i=>Math.max(0,Math.min(255,parseInt(h.slice(i,i+2),16)+p)).toString(16).padStart(2,'0')).join('')};
function poly(pts,color,stroke){ctx.beginPath();pts.forEach(([x,y],i)=>i?ctx.lineTo(x,y):ctx.moveTo(x,y));ctx.closePath();ctx.fillStyle=color;ctx.fill();if(stroke){ctx.strokeStyle=stroke;ctx.lineWidth=1;ctx.stroke()}}
function rect(x,y,w,h,c,r=0){ctx.beginPath();ctx.roundRect(x,y,w,h,Math.min(r,w/2,h/2));ctx.fillStyle=c;ctx.fill()}
function circle(x,y,rx,ry,c){ctx.beginPath();ctx.ellipse(x,y,Math.max(.01,rx),Math.max(.01,ry),0,0,Math.PI*2);ctx.fillStyle=c;ctx.fill()}
function grad(x,y,x2,y2,a,b){let g=ctx.createLinearGradient(x,y,x2,y2);g.addColorStop(0,a);g.addColorStop(1,b);return g}
function box(x,y,w,h,d,c,r=6){poly([[x,y],[x+d,y-d*.53],[x+w+d,y-d*.53],[x+w,y]],shade(c,36));poly([[x+w,y],[x+w+d,y-d*.53],[x+w+d,y+h-d*.53],[x+w,y+h]],grad(x+w,y,x+w+d,y+h,shade(c,-18),shade(c,-46)));rect(x,y,w,h,grad(x,y,x+w,y+h,shade(c,18),shade(c,-12)),r)}
function text(str,x,y,size,color,align='center',weight=800){ctx.fillStyle=color;ctx.textAlign=align;ctx.textBaseline='middle';ctx.font=weight+' '+size+'px system-ui,sans-serif';ctx.fillText(str,x,y)}
function shadow(x,y,w,alpha=.27){let g=ctx.createRadialGradient(x,y,1,x,y,w);g.addColorStop(0,'rgba(35,25,55,'+alpha+')');g.addColorStop(1,'rgba(35,25,55,0)');circle(x,y,w,w*.27,g)}
function cloud(x,y,s){ctx.globalAlpha=.92;circle(x,y,49*s,21*s,grad(x,y-34*s,x,y+25*s,'#fffdf5','#d4edf0'));circle(x-28*s,y-5*s,25*s,22*s,'#f9f8e9');circle(x+3*s,y-20*s,32*s,32*s,grad(x,y-52*s,x,y+10*s,'#fffdf7','#e9f2e5'));circle(x+45*s,y-5*s,19*s,15*s,'#f5f6e8');ctx.globalAlpha=1}
function tree(x,y,s){ctx.save();ctx.translate(x,y);ctx.scale(s,s);shadow(0,0,40);box(-8,-54,16,53,5,'#996a4e',3);circle(-19,-62,27,31,grad(-35,-95,10,-32,'#69b47d','#337b67'));circle(17,-62,27,35,grad(-5,-100,40,-27,'#80c78f','#3f896e'));circle(0,-90,29,35,grad(-20,-125,30,-55,'#a3d397','#498e70'));ctx.restore()}
function house(x,y,s,c,label=''){ctx.save();ctx.translate(x,y);ctx.scale(s,s);shadow(8,3,105);box(-72,-128,144,128,40,c,6);
poly([[-86,-128],[3,-202],[90,-128]],grad(-86,-200,90,-128,shade(c,-10),shade(c,-44)));poly([[3,-202],[48,-229],[132,-154],[90,-128]],shade(c,-30));poly([[90,-128],[132,-154],[132,-138],[90,-112]],shade(c,-54));
box(-15,-62,34,62,6,'#7a544b',4);for(let p of [-53,28]){box(p,-94,34,40,5,'#f5dfa4',4);rect(p+14,-94,4,40,'#8199a0');rect(p,-77,34,4,'#8199a0');rect(p-2,-53,38,6,'#f6efe2',2)}
circle(12,-32,3,3,'#f2c66e');if(label){rect(-65,-123,130,22,'#fff1d4',5);text(label,0,-112,12,'#49374a')}
rect(-81,-5,163,7,'#d7ccb3',2);ctx.restore()}
function lamp(x,y,s=1){ctx.save();ctx.translate(x,y);ctx.scale(s,s);box(-3,-128,6,128,3,'#474b66',2);circle(0,-134,14,16,'#f9de8a');circle(-4,-138,6,7,'#fff8cd');ctx.restore()}
function road(){poly([[0,616],[W,590],[W,899],[0,899]],grad(0,590,0,900,'#68717e','#424a60'));poly([[0,604],[W,576],[W,607],[0,638]],'#d8c9ad');rect(0,887,W,20,'#d9c8a5');for(let x=-40;x<W;x+=108)poly([[x,750],[x+63,746],[x+63,753],[x,757]],'#ebe3b8')}
function environment(loc,t,action){
let parallel=loc==='parallel',dark=['forest','lab'].includes(loc),sky=loc==='sky',inside=loc==='lunchbox';
ctx.fillStyle=grad(0,0,0,H,dark?'#393354':parallel?'#77639f':'#65b9d8',dark?'#bd9eb5':parallel?'#f5c2bd':'#f4e6c8');ctx.fillRect(0,0,W,H);
if(!inside){circle(448,124,43,43,dark?'#e4d1f3':'#fff3af');for(let i=0;i<5;i++)cloud(((i*167+t*2.8+120)%760)-110,98+(i%3)*65,.7+(i%2)*.35)}
if(sky){for(let i=0;i<7;i++)cloud((i*121+t*3)%660-55,435+(i%4)*112,1.05+(i%2)*.45);return}
if(inside){ctx.fillStyle=grad(0,0,540,960,'#fae6c8','#d9909a');ctx.fillRect(0,0,W,H);poly([[0,230],[540,230],[470,930],[70,930]],'#f3bea8');poly([[0,230],[70,930],[0,960]],'#a95b78');poly([[540,230],[470,930],[540,960]],'#bd7184');rect(35,250,470,28,'#fff1bd',8);for(let x=0;x<5;x++)circle(80+x*100,440,9,9,'#c48186');box(25,300,490,150,16,'#d69d8e',9);text('LUNCH BOX',270,380,34,'#76344f');return}
rect(0,395,W,565,grad(0,395,0,H,dark?'#416f66':parallel?'#9da58e':'#92c79b',dark?'#254b53':parallel?'#679481':'#6aa889'));
poly([[0,450],[135,400],[290,450],[420,395],[540,433],[540,600],[0,600]],dark?'#527f71':'#a9d4a2');
if(dark){for(let i=0;i<8;i++)tree(15+i*78,550+(i%3)*36,1.1+(i%3)*.18);if(loc==='lab'){house(270,615,1.42,'#8791a4','RESTRICTED LAB');rect(206,519,128,10,'#b0fae8',3);rect(205,611,130,18,'#5f6176',4)}}
else if(loc==='square'||loc==='parallel'){
house(49,580,.78,'#e09ab5','BAKERY');house(457,570,.82,'#65b6ac','MARKET');
ctx.save();ctx.translate(270,570);ctx.rotate(-.055);box(-30,-218,63,219,17,'#d2a781');poly([[-38,-220],[1,-284],[45,-220]],'#a85069');circle(1,-181,27,27,'#fff4d2');circle(1,-181,22,22,'#f7e2bf');ctx.lineWidth=3;ctx.strokeStyle='#6a4b57';ctx.beginPath();ctx.moveTo(1,-181);ctx.lineTo(0,-197);ctx.moveTo(1,-181);ctx.lineTo(14,-175);ctx.stroke();ctx.restore();
circle(270,615,155,37,'#d8b49a');circle(270,614,128,27,'#e8c4ad');tree(115,598,.75);tree(415,593,.67);lamp(167,610,.66);lamp(368,605,.66);road();}
else if(['market','school','clinic','bakery'].includes(loc)){house(266,600,1.68,{market:'#73b7c2',school:'#e6ab5c',clinic:'#e79b9f',bakery:'#e2b78d'}[loc],loc.toUpperCase());tree(60,604,1);tree(479,598,.87);road()}
else if(loc==='carnival'){let x=275,y=424;circle(x,y,126,126,'#a589c8');circle(x,y,112,112,'#e8cff1');for(let i=0;i<8;i++){let a=i*Math.PI/4+t*.09;ctx.beginPath();ctx.moveTo(x,y);ctx.lineTo(x+114*Math.cos(a),y+114*Math.sin(a));ctx.strokeStyle='#8271ae';ctx.lineWidth=4;ctx.stroke();box(x+115*Math.cos(a)-15,y+115*Math.sin(a)-11,30,22,5,['#f7cf76','#e991a9','#75c9ae'][i%3],4)}poly([[222,606],[275,424],[332,606]],'#655e96');house(82,605,.65,'#e69ab7');house(466,610,.65,'#eabf71')}
else if(loc==='house'){house(269,638,1.85,'#9f91ce');tree(39,610,.95);tree(495,624,.95);road()}
else{for(let i=0;i<6;i++)house(16+i*105,586+(i%2)*12,.65,['#ad92d8','#78bdb1','#efadac','#f3cc6d','#93afd9','#c4d59a'][i]);for(let i=0;i<5;i++)tree(64+i*109,608,.52);road();lamp(53,668,.8);lamp(483,653,.75)}
}
function face(ch,hy,hw,expr,t,index){
const skin=ch.skin;const blink=Math.sin(t*1.7+index*2.1)>.993||expr==='sleep';let ey=hy+33;
if(ch.id==='Null'){box(-37,hy-8,74,75,13,'#343042',12);rect(-22,hy+13,44,45,'#222234',8);circle(-10,hy+35,4,expr==='scared'?10:7,'#a4f5e2');circle(10,hy+35,4,expr==='scared'?10:7,'#a4f5e2');return}
box(-hw/2,hy-5,hw,23,12,ch.hair,8);
if(ch.id==='Ziggy'){rect(-hw/2-3,hy+2,15,48,ch.hair,7);poly([[-26,hy+8],[22,hy+3],[-5,hy+30]],ch.hair)}
if(ch.id==='Mimi'){circle(-32,hy+1,14,17,ch.hair);circle(33,hy+1,14,17,ch.hair);circle(-36,hy-7,6,7,shade(ch.hair,24));circle(30,hy-6,6,7,shade(ch.hair,24))}
if(ch.id==='Niko'){for(let i=0;i<4;i++)circle(-25+i*15,hy-3,12,12,grad(-26,hy-15,4,hy+5,shade(ch.hair,22),ch.hair))}
if(ch.id==='Baker'||ch.id==='Nurse')rect(-30,hy-12,60,18,'#fff8e4',5);
const eyeH=['surprised','scared'].includes(expr)?10:7;
for(let a of [-13,13]){circle(a,ey,7,blink?1:eyeH,'#fff6e5');circle(a+(expr==='smirk'?2:0),ey+1,3.6,blink?1:5.4,'#3b2f3d');if(!blink)circle(a-1,ey-2,1.4,1.6,'#fff')}
if(ch.id==='Dex'){ctx.strokeStyle='#7f503f';ctx.lineWidth=3;for(let a of [-13,13]){ctx.beginPath();ctx.arc(a,ey,11,0,Math.PI*2);ctx.stroke()}rect(-3,ey-1,6,3,'#765044',1)}
ctx.strokeStyle=shade(ch.hair,-12);ctx.lineWidth=3;ctx.lineCap='round';for(let a of [-1,1]){ctx.beginPath();let tilt=expr==='angry'||expr==='determined'?a*4:expr==='worried'||expr==='scared'?-a*4:0;ctx.moveTo(a*13-7,ey-13-tilt);ctx.lineTo(a*13+7,ey-13+tilt);ctx.stroke()}
circle(-22,hy+46,5,2.8,'#dc817c66');circle(22,hy+46,5,2.8,'#dc817c66');
// Expression-only mouth poses; no audio or phoneme input.
let my=hy+51;
if(['scared','surprised'].includes(expr)){circle(0,my,5.3,7.2,'#683545');circle(0,my+4,3,2,'#da878c')}
else if(expr==='happy'||expr==='smirk'){ctx.beginPath();ctx.moveTo(-9,my-2);ctx.quadraticCurveTo(0,my+14,10,my-3);ctx.quadraticCurveTo(0,my+3,-9,my-2);ctx.fillStyle='#753749';ctx.fill();rect(-4,my+1,9,2,'#ffeedb',1)}
else{ctx.strokeStyle='#8e4f52';ctx.lineWidth=2.7;ctx.beginPath();ctx.moveTo(-6,my+2);ctx.quadraticCurveTo(0,my+(expr==='worried'||expr==='angry'?-5:2),6,my+2);ctx.stroke()}
}
function character(ch,x,y,scale,t,mode,index,expr='neutral',localT=0,look=1){
ctx.save();ctx.translate(x,y);ctx.scale(scale,scale);const float=['float','fall','panic','reach'].includes(mode),walking=['chase','escape','carry','press'].includes(mode);let bounce=mode==='freeze'||mode==='sleep'?0:Math.sin(t*5+index*.9)*(walking?6:1.7);if(!float)shadow(0,5,43);ctx.translate(0,bounce);if(mode==='celebrate')ctx.translate(0,-15*Math.abs(Math.sin(t*5+index)));
if(ch.id==='Morph'){if(['transform','fall'].includes(mode)){let w=mix(42,75,ease(localT));box(-w,-w*1.4,w*2,w*1.4,24,ch.color,12);for(let i=0;i<3;i++)circle(-w*.52+i*w*.52,-w*.8,8,10,'#39354b')}else{circle(0,-31,42,34,grad(-36,-60,34,0,'#fff7e6','#d3c8bc'));circle(-31,-49,11,12,'#a183dc');circle(30,-46,11,12,'#a183dc');for(let i=0;i<3;i++){circle(-17+i*17,-34,7,10,'#392d4c');circle(-19+i*17,-37,2,2,'#fff')}circle(-16,-2,10,7,'#d2cabe');circle(16,-2,10,7,'#d2cabe');circle(0,-16,7,3.5,'#805466')}ctx.restore();return}
let h=ch.id==='Niko'?106:122,w=ch.id==='Niko'?69:56,skin=ch.skin,legmove=walking?Math.sin(t*11+index)*9:0,hy=-h-40,hw=ch.id==='Niko'?70:66;
if(mode==='hide'){ctx.scale(1,.83)}if(mode==='sleep'){ctx.rotate(.8)}
box(-w*.44,-43+legmove,25,36,8,ch.id==='Niko'?'#d7c1a4':'#44485c',4);box(4,-43-legmove,25,36,8,ch.id==='Niko'?'#d7c1a4':'#44485c',4);box(-w*.45-3,-12+legmove,29,13,8,'#eee8dd',4);box(4,-12-legmove,29,13,8,'#eee8dd',4);box(-w/2,-h+21,w,h-58,11,ch.color,9);
if(ch.id==='Ziggy'||ch.id==='Niko'){rect(-13,-h+45,26,15,shade(ch.color,-18),4);rect(-8,-h+24,3,15,'#ece1d6',1);rect(7,-h+24,3,15,'#ece1d6',1)}
if(ch.id==='Mimi'){rect(-18,-h+22,6,40,'#fce4a1',2);rect(12,-h+22,6,40,'#fce4a1',2);rect(-13,-h+48,26,17,'#f8df93',4)}
let swing=walking?Math.sin(t*12+index)*.7:float?.75:Math.sin(t*3+index)*.10;
let armL=swing+.1,armR=-swing-.1;
if(['reach','panic','celebrate'].includes(mode)){armL=2.3;armR=-2.3}
if(mode==='point'||mode==='reveal')armR=-1.55;
if(mode==='press')armR=-.65-.7*pulse(localT/1.1);
if(mode==='eat'||mode==='carry')armL=1.15,armR=-1.15;
ctx.save();ctx.translate(-w/2,-h+29);ctx.rotate(armL);box(-14,0,20,45,6,shade(ch.color,-8),6);rect(-12,35,16,14,skin,5);ctx.restore();
ctx.save();ctx.translate(w/2+3,-h+29);ctx.rotate(armR);box(0,0,20,45,6,ch.color,6);rect(2,35,15,14,skin,5);ctx.restore();
box(-hw/2,hy,hw,68,13,skin,12);
face(ch,hy,hw,expr,t,index);
if(mode==='freeze'){ctx.globalAlpha=.55;rect(-45,hy-15,94,-hy+17,'#9bdef0',9);ctx.globalAlpha=1}
ctx.restore()}
function monster(t,x=270,y=510,scale=1,expr='happy'){ctx.save();ctx.translate(x,y+Math.sin(t*2)*7);ctx.scale(scale,scale);circle(0,-40,186,157,grad(-160,-210,180,100,'#925fb0','#54356c'));circle(-105,-164,43,46,'#a273bc');circle(108,-164,44,49,'#9c6cbd');circle(-136,-80,55,84,'#774b90');circle(139,-80,55,84,'#774b90');circle(0,-80,156,131,grad(-120,-190,90,45,'#ad86c7','#755096'));circle(-63,-110,37,43,'#f7e7c5');circle(63,-110,37,43,'#f7e7c5');circle(-55,-102,15,22,'#3b2b46');circle(55,-102,15,22,'#3b2b46');circle(-65,-125,5,7,'#fff');circle(48,-125,5,7,'#fff');let open=expr==='scared'?52:40;circle(0,-10,91,open,'#38213f');for(let j=0;j<6;j++)poly([[-75+j*29,-42],[-63+j*29,-18],[-51+j*29,-42]],'#fff3d6');ctx.restore()}
function button(t,x=270,y=650,pressed=0){ctx.save();ctx.translate(x,y);shadow(0,24,98);box(-76,-6,152,53,30,'#686279',8);circle(0,-21,63,26,'#b83b52');circle(0,-31+pressed*11,64,25,grad(-40,-52,50,-6,'#ff7d8b','#df3a55'));circle(-18,-41+pressed*10,17,5,'#ffc4bd');rect(-65,12,130,19,'#eee3cc',5);text('REMOVE ONE PROBLEM',0,21,9,'#473047');ctx.restore()}
function portal(t,x=270,y=470){ctx.save();ctx.translate(x,y);for(let i=0;i<9;i++){ctx.strokeStyle=['#fbc5fa','#a17de8','#7966c0'][i%3];ctx.lineWidth=8;ctx.beginPath();ctx.ellipse(0,0,150-i*12,185-i*13,t*.25+i*.12,0,Math.PI*2);ctx.stroke()}ctx.restore()}
function sign(x,y,loc,t){ctx.save();ctx.translate(x,y);if(loc==='lunchbox'){rect(-100,-70,200,126,'#efd7b9',10);for(let i=0;i<3;i++){box(-78+i*54,-29,32,36,5,'#bda0bd',3);poly([[-82+i*54,-29],[-61+i*54,-48],[-41+i*54,-29]],'#a16b8c')}text('TARGETS',0,30,17,'#854b60');}
else{box(-5,-24,10,118,4,'#8c6a58');box(-102,-94,204,111,15,'#f2debd',7);if(t>3){text('NOTHING IS DELETED',0,-62,13,'#634c5b');text('IT IS TRANSFERRED',0,-37,15,'#855074')}else{text('REMOVE ONE',0,-57,18,'#664c5f');text('PROBLEM',0,-32,18,'#664c5f')}}ctx.restore()}
function paper(x,y,a,scale=1){ctx.save();ctx.translate(x,y);ctx.rotate(a);ctx.scale(scale,scale);rect(-19,-27,38,54,'#fff4d5',3);for(let j=0;j<4;j++)rect(-12,-15+j*8,24,2,'#b7b5bf',1);ctx.restore()}
function prop(type,t,loc,action,actorX=270,actorY=760,shot){const ptime=t;switch(type){
case 'button':if(loc!=='sky')button(t,270,680,action==='press'?pulse(t/1)*.9:0);else{ctx.save();ctx.translate(270,580);ctx.scale(.45,.45);button(t,0,0);ctx.restore()}break;
case 'sign':sign(270,loc==='lunchbox'?470:583,loc,shot&&shot.narration.toLowerCase().includes('transferred')?8:0);break;
case 'homework':{let vanish=action==='vanish'?ease(t/1.65):0;for(let i=0;i<9;i++){ctx.globalAlpha=1-vanish;let x=actorX+Math.sin(i*3.4+t*1.2)*(.3+i*.08)*140,y=action==='fall'?290+((t*105+i*50)%450):actorY-110-i*12-vanish*170;paper(x,y,Math.sin(i+t)*.6+.13*i,.75+Math.sin(i)*.2)}ctx.globalAlpha=1;break}
case 'lunchbox':if(loc!=='lunchbox'){ctx.save();ctx.translate(270,535);box(-125,0,250,130,28,'#e89a9b',14);poly([[-125,0],[-92,-80],[152,-92],[125,0]],'#f8c2af');rect(-77,35,154,40,'#efcfac',8);text('LUNCH',0,55,24,'#823e5b');ctx.restore()}break;
case 'sandwich':{let x=actorX+24,y=actorY-60;poly([[x-42,y],[x+41,y],[x+17,y-23]],'#ecba74');poly([[x-42,y+5],[x+41,y+5],[x+20,y-7]],'#81bb78');rect(x-39,y+1,76,12,'#d88b65',4);rect(x-41,y+10,82,10,'#edba80',4);break}
case 'cushion':circle(270,805,210,41,grad(50,775,490,833,'#f5ecdb','#c8b3d8'));circle(270,776,204,47,'#e5d7e6');for(let x of [220,270,320])circle(x,779,9,13,'#857294');break;
case 'lamppost':lamp(120,820,.8);break;
case 'portal':portal(t);break;case 'shadow':circle(270,350,232,35,'#36274790');break;
case 'clock':circle(270,505,88,88,'#8c719e');circle(270,505,74,74,'#fff1d3');rect(265,442,10,64,'#6b4360',5);rect(270,503,48,9,'#6b4360',4);break;
case 'door':box(210,450,130,215,28,'#a76b8c',7);rect(228,467,96,181,'#744a74',5);circle(308,568,6,6,'#f2cb77');break;
case 'letter':box(actorX-35,actorY-130,72,47,6,'#f6e8c7',3);poly([[actorX-35,actorY-130],[actorX,actorY-102],[actorX+37,actorY-130]],'#dfbe9b');break;
case 'gameboard':box(105,605,330,110,20,'#e2c58b',7);for(let i=0;i<7;i++)rect(115+i*44,616,37,37,i%2?'#a1d4b5':'#dd9cb1',4);break;
case 'coin':circle(actorX,actorY-145,28,28,'#d6a14a');circle(actorX,actorY-145,22,22,'#f8d97c');text('?',actorX,actorY-145,28,'#aa7137');break;
case 'ice':ctx.globalAlpha=.55;box(actorX-45,actorY-177,92,173,20,'#93d9f3',9);ctx.globalAlpha=1;break;
case 'crystal':poly([[270,430],[310,503],[287,575],[242,575],[230,503]],'#a78de3');poly([[270,430],[287,575],[242,575]],'#d4bcee');break;
case 'cage':for(let i=0;i<6;i++)rect(135+i*45,448,8,285,'#6c667c',3);rect(117,444,260,14,'#71677c',5);rect(117,728,260,14,'#71677c',5);break;
case 'key':circle(actorX,actorY-115,18,18,'#eec66b');circle(actorX,actorY-115,9,9,'#956f7c');rect(actorX+13,actorY-119,46,9,'#eec66b',3);rect(actorX+45,actorY-105,9,13,'#eec66b',2);break;
case 'balloon':circle(actorX,actorY-200,28,38,'#f49bb0');ctx.beginPath();ctx.moveTo(actorX,actorY-164);ctx.quadraticCurveTo(actorX+12,actorY-133,actorX,actorY-105);ctx.strokeStyle='#74596a';ctx.stroke();break;
}}
function activeEvent(shot,t){let ev=shot.events||[{at:0,action:shot.action,actor:'all',prop:'none',expression:'neutral'}];let i=ev.findLastIndex(e=>e.at<=t);i=Math.max(0,i);return {...ev[i],localT:Math.max(0,t-ev[i].at),eventIndex:i}}
function wordsForCaption(timing,shot,dt){
if(timing?.words?.length){let words=timing.words;let active=words.findIndex(w=>dt>=w.start&&dt<w.end);if(active<0){active=words.findLastIndex(w=>w.end<=dt);if(active<0||dt-words[active].end>.34)return null}let from=Math.floor(active/4)*4;return {words:words.slice(from,from+4).map(w=>w.word),active:active-from}}
let words=shot.narration.trim().split(/\s+/),i=Math.min(words.length-1,Math.floor(dt/shot.duration*words.length));let from=Math.floor(i/4)*4;return {words:words.slice(from,from+4),active:i-from}
}
function caption(canvas,shot,dt,timing,show=true){if(!show)return;ctx=canvas.getContext('2d');ctx.save();ctx.scale(canvas.width/W,canvas.height/H);let group=wordsForCaption(timing,shot,dt);if(!group){ctx.restore();return}let size=36;ctx.font='900 '+size+'px system-ui,sans-serif';let widths=group.words.map(w=>ctx.measureText(w).width),total=widths.reduce((a,b)=>a+b,0)+9*(widths.length-1);if(total>476){size=Math.max(21,size*476/total);ctx.font='900 '+size+'px system-ui,sans-serif';widths=group.words.map(w=>ctx.measureText(w).width);total=widths.reduce((a,b)=>a+b,0)+9*(widths.length-1)}let x=(W-total)/2;rect(Math.max(10,x-15),839,Math.min(520,total+30),58,'#211b36ec',14);ctx.textAlign='left';ctx.textBaseline='middle';group.words.forEach((w,i)=>{ctx.fillStyle=i===group.active?'#ffe27d':'#fff6e8';ctx.fillText(w,x,868);x+=widths[i]+9});ctx.restore()}
function drawScene(canvas,shot,dt,cast,part=1,shotIndex=0,globalTime=dt){
ctx=canvas.getContext('2d');ctx.save();ctx.clearRect(0,0,canvas.width,canvas.height);ctx.scale(canvas.width/W,canvas.height/H);
let ev=activeEvent(shot,dt),focus=shot.focus,mode=ev.action,t=ev.localT,loc=shot.location,primary=shot.cast.map(id=>cast.find(c=>c.id===id)||CAST[0]),count=primary.length;
let actor=primary.findIndex(c=>c.id===ev.actor);let xOf=i=>270+(i-(count-1)/2)*Math.min(126,400/Math.max(1,count));
let heroX=actor<0?270:xOf(actor),heroY=loc==='sky'?700:loc==='lunchbox'?778:795;
let cameraZoom=focus==='close'?1.24:focus==='wide'?1.015:1.10;
let pan=focus==='close'&&actor>=0?clamp((270-heroX)*.40,-80,80):0;
let change=ease(Math.min(1,dt/.9));cameraZoom+=.025*ease(dt/shot.duration);
ctx.save();ctx.translate(270+pan*change,610);ctx.scale(cameraZoom,cameraZoom);ctx.translate(-270,-610);
environment(loc,globalTime,mode);
const hasMonster=mode==='monster'||mode==='chase'||ev.actor==='Monster'||(ev.prop==='lunchbox'&&loc==='sky');if(hasMonster){let sz=mode==='portal'?1-.8*ease(t/2):mode==='fall'?.62:.86,yy=mode==='fall'?260+Math.min(190,t*75):455;monster(globalTime,270,yy,sz,ev.expression)}
if(mode==='portal'&&ev.prop!=='portal')portal(globalTime);
if(mode==='button'&&ev.prop==='none')button(globalTime);
if(ev.prop!=='none')prop(ev.prop,t,loc,mode,heroX,heroY,shot);
if(['square','street','market','school','carnival','clinic','bakery'].includes(loc)&&focus!=='close'){
for(let i=0;i<5;i++){let c=cast[6+i];if(c&&!shot.cast.includes(c.id)){let floating=['float','panic'].includes(mode),y=floating?590-Math.min(140,t*45)+i*12:666,xx=47+i*107+Math.sin(globalTime*.7+i)*8;character(c,xx,y,.45,globalTime,floating?'float':'react',i,floating?'scared':'neutral',t)}}}
for(let i=0;i<count;i++){
let ch=primary[i],chosen=ev.actor==='all'||ch.id===ev.actor,x=xOf(i),y=heroY;let act=chosen?mode:(['float','panic','fall','land'].includes(mode)?mode:'react');let exp=chosen?ev.expression:mode==='monster'||mode==='portal'||mode==='fall'?'scared':mode==='celebrate'?'happy':'neutral';
if(loc==='sky'&&!['fall','transform','land'].includes(act))y=695+Math.sin(globalTime*1.55+i)*24;
if(act==='float'||act==='panic')y=heroY-Math.min(130,t*45)+Math.sin(globalTime*1.8+i)*21;
if(act==='fall')y=480+Math.min(295,t*105)+i*14;
if(act==='land')y=heroY-100*Math.max(0,1-ease(t/.85));
if(act==='reach')x+=Math.sin(t*1.9)*13;
if(act==='chase'||act==='escape')x+=Math.sin(t*3+i)*35;
if(act==='hide')y+=24;
if(act==='press'){x=mix(x,actor>=0&&actor===i?210:x,ease(Math.min(1,t/.8)));y=mix(y,735,ease(t/.85))}
if(ev.prop==='cushion'&&ch.id==='Morph'){if(mode==='fall'||mode==='land'||mode==='react')continue}
let sc=count===1?1.70:count===2?1.44:count===3?1.18:count===4?1.05:.91;
if(focus==='close'&&actor===i)sc*=1.10;
character(ch,x,y,sc,globalTime,act,i,exp,t)
}
ctx.restore();
// Cinematic vignette and original franchise opener.
let v=ctx.createRadialGradient(270,480,180,270,480,540);v.addColorStop(0,'#130f2300');v.addColorStop(1,'#130f2346');ctx.fillStyle=v;ctx.fillRect(0,0,W,H);
if(shotIndex===0&&part===1&&dt<2.4){let alpha=dt<1.8?1:1-ease((dt-1.8)/.6);ctx.globalAlpha=alpha;rect(43,60,454,86,'#281e3ce6',15);text('OUR WORLD',270,89,27,'#fff5e0');text('IS WEIRD.',270,123,36,'#ffe090');ctx.globalAlpha=1}
ctx.restore()}
let previousCanvas;
function render(canvas,shot,dt,cast,part=1,shotIndex=0,options={}){
drawScene(canvas,shot,dt,cast,part,shotIndex,options.globalTime??dt);
let previous=options.previous,fade=shot.transition==='dissolve'?.45:shot.transition==='match'?.16:0;
if(previous&&dt<fade){if(!previousCanvas)previousCanvas=document.createElement('canvas');if(previousCanvas.width!==canvas.width||previousCanvas.height!==canvas.height){previousCanvas.width=canvas.width;previousCanvas.height=canvas.height}drawScene(previousCanvas,previous,previous.duration-.04,cast,part,shotIndex-1,(options.globalTime??dt)-dt-.04);ctx=canvas.getContext('2d');ctx.save();ctx.globalAlpha=1-ease(dt/fade);ctx.drawImage(previousCanvas,0,0);ctx.restore()}
caption(canvas,shot,dt,options.timing,options.captions!==false);
}
return {render,activeEvent,wordsForCaption};})();
