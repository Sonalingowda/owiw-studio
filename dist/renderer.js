// OWIW cinematic renderer — original real-time geometry, no external assets or services.
const Renderer=(()=>{
const clamp=(n,a=0,b=1)=>Math.min(b,Math.max(a,n)),mix=(a,b,t)=>a+(b-a)*t,ease=t=>{t=clamp(t);return t*t*(3-2*t)},vec=(a,b,t)=>a.map((x,i)=>mix(x,b[i],t));
const add=(a,b)=>a.map((x,i)=>x+b[i]),sub=(a,b)=>a.map((x,i)=>x-b[i]),scale=(a,s)=>a.map(x=>x*s),dot=(a,b)=>a.reduce((s,x,i)=>s+x*b[i],0),cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],unit=a=>scale(a,1/(Math.hypot(...a)||1));
const rgb=c=>typeof c==='string'?[parseInt(c.slice(1,3),16)/255,parseInt(c.slice(3,5),16)/255,parseInt(c.slice(5,7),16)/255]:c;
const shade=(c,f)=>rgb(c).map(x=>clamp(x*f));
function rot(v,x=0,y=0,z=0){let [a,b,c]=v,cs=Math.cos(x),sn=Math.sin(x);[b,c]=[b*cs-c*sn,b*sn+c*cs];cs=Math.cos(y);sn=Math.sin(y);[a,c]=[a*cs+c*sn,-a*sn+c*cs];cs=Math.cos(z);sn=Math.sin(z);return [a*cs-b*sn,a*sn+b*cs,c]}
function rand(seed){return ()=>{seed=(seed*1664525+1013904223)>>>0;return seed/4294967296}}
let GL,screen,prog,buf,software=false,softwareReady=false,softSurface,staticCache=new Map(),staticBuf=null,lastKey='',prevCanvas,stageCanvas;
class Mesh{
 constructor(){this.data=[]}
 tri(a,b,c,col,ns){const n=unit(cross(sub(b,a),sub(c,a))),color=rgb(col);for(let [i,v] of [a,b,c].entries())this.data.push(...v,...(ns?ns[i]:n),...color)}
 quad(a,b,c,d,col,ns){this.tri(a,b,c,col,ns&&[ns[0],ns[1],ns[2]]);this.tri(a,c,d,col,ns&&[ns[0],ns[2],ns[3]])}
 box(p,s,c,r=[0,0,0],bevel=0){let h=s.map(x=>x/2), b=Math.min(bevel,...h.map(x=>x*.92)),faces=[[[1,0,0],[0,0,-1],[0,1,0]], [[-1,0,0],[0,0,1],[0,1,0]], [[0,1,0],[1,0,0],[0,0,-1]],[[0,-1,0],[1,0,0],[0,0,1]],[[0,0,1],[1,0,0],[0,1,0]],[[0,0,-1],[-1,0,0],[0,1,0]]];
 for(let [n,u,v] of faces){let ui=u.findIndex(x=>x),vi=v.findIndex(x=>x),ni=n.findIndex(x=>x);let us=b?[-h[ui],-h[ui]+b,h[ui]-b,h[ui]]:[-h[ui],h[ui]],vs=b?[-h[vi],-h[vi]+b,h[vi]-b,h[vi]]:[-h[vi],h[vi]];
 let point=(U,V)=>{let a=add(add(scale(n,h[ni]),scale(u,U)),scale(v,V)),q=a.map((x,i)=>clamp(x,-h[i]+b,h[i]-b)),normal=b?unit(sub(a,q)):n;return [add(p,rot(b?add(q,scale(normal,b)):a,...r)),rot(normal,...r)]};
 for(let i=0;i<us.length-1;i++)for(let j=0;j<vs.length-1;j++){let points=[point(us[i],vs[j]),point(us[i+1],vs[j]),point(us[i+1],vs[j+1]),point(us[i],vs[j+1])];this.quad(...points.map(t=>t[0]),c,points.map(t=>t[1]))}}
 }
 ball(p,s,c,seg=12,rows=7,r=[0,0,0]){const point=(u,v)=>{let a=[Math.cos(u)*Math.sin(v),Math.cos(v),Math.sin(u)*Math.sin(v)];return [add(p,rot(a.map((x,i)=>x*s[i]),...r)),rot(unit(a.map((x,i)=>x/s[i])),...r)]};for(let i=0;i<seg;i++)for(let j=0;j<rows;j++){let a=i*2*Math.PI/seg,b=(i+1)*2*Math.PI/seg,v=j*Math.PI/rows,w=(j+1)*Math.PI/rows;let q=[point(a,v),point(b,v),point(b,w),point(a,w)];this.quad(...q.map(x=>x[0]),c,q.map(x=>x[1]))}}
 cyl(p,r1,r2,h,c,n=16,rotation=[0,0,0]){const pt=(x,y,z)=>add(p,rot([x,y,z],...rotation));for(let i=0;i<n;i++){let a=i*Math.PI*2/n,b=(i+1)*Math.PI*2/n;let p1=pt(Math.cos(a)*r1,-h/2,Math.sin(a)*r1),p2=pt(Math.cos(b)*r1,-h/2,Math.sin(b)*r1),p3=pt(Math.cos(b)*r2,h/2,Math.sin(b)*r2),p4=pt(Math.cos(a)*r2,h/2,Math.sin(a)*r2);this.quad(p2,p1,p4,p3,c);this.tri(pt(0,h/2,0),p3,p4,c);this.tri(pt(0,-h/2,0),p1,p2,shade(c,.8))}}
 beam(a,b,w,d,c,bevel=.035){let mid=vec(a,b,.5),axis=sub(b,a),len=Math.hypot(...axis);let y=unit(axis),x=unit(cross(y,Math.abs(y[2])>.95?[1,0,0]:[0,0,1])),z=cross(x,y);let corners=[];for(let X of [-1,1])for(let Y of [-1,1])for(let Z of [-1,1])corners.push(add(mid,add(add(scale(x,X*w/2),scale(y,Y*len/2)),scale(z,Z*d/2))));for(let f of [[0,1,3,2],[4,6,7,5],[0,4,5,1],[2,3,7,6],[0,2,6,4],[1,5,7,3]])this.quad(...f.map(i=>corners[i]),c)}
 roof(p,w,h,d,c){let [x,y,z]=p,a=[x-w/2,y,z-d/2],b=[x+w/2,y,z-d/2],e=[x-w/2,y,z+d/2],f=[x+w/2,y,z+d/2],g=[x,y+h,z-d/2],i=[x,y+h,z+d/2];this.tri(a,g,b,shade(c,.9));this.tri(e,f,i,shade(c,.9));this.quad(a,e,i,g,c);this.quad(b,g,i,f,c);this.quad(a,b,f,e,shade(c,.7))}
}
const B=(m,p,s,c,r,b)=>m.box(p,s,c,r,b), S=(m,p,s,c,n=12,row=7)=>m.ball(p,s,c,n,row);
function shadeGround(m,x,z,w,d,y=.016){m.ball([x,y,z],[w,.013,d],'#444c42',16,4)}
function tree(m,x,z,h=4,seed=0){shadeGround(m,x+.6,z-.45,h*.44,h*.30,.02);let c=['#315c46','#4e7650','#607e4d','#3f6956'][seed%4];B(m,[x,h*.28,z],[.22,h*.58,.22],'#655140');S(m,[x,h*.76,z],[h*.38,h*.45,h*.34],c,9,5);S(m,[x+h*.18,h*.73,z+.1],[h*.23,h*.28,h*.24],shade(c,1.12),8,4)}
function pine(m,x,z,h=5){B(m,[x,h*.25,z],[.25,h*.5,.25],'#514637');for(let i=0;i<3;i++)m.cyl([x,h*(.38+i*.23),z],h*(.27-i*.065),.03,h*.48,['#304e45','#3d6151','#50775b'][i],7)}
function lamp(m,x,z){B(m,[x,.12,z],[.55,.24,.55],'#727b76');B(m,[x,1.65,z],[.12,3.2,.12],'#303d41');B(m,[x,3.22,z],[.74,.13,.26],'#303d41');B(m,[x+.22,3.12,z],[.32,.12,.28],'#ffe2a5')}
function window(m,x,y,z,w=.65,h=.72,lit=false){B(m,[x,y,z],[w+.13,h+.13,.08],'#c5beb0');B(m,[x,y,z+.055],[w,h,.05],lit?'#ffcc78':'#456679');B(m,[x,y,z+.09],[.055,h,.045],'#eee9dc');B(m,[x,y,z+.09],[w,.055,.045],'#eee9dc');B(m,[x,y-h/2-.10,z+.10],[w+.22,.12,.2],'#b2b6ac')}
function house(m,x,z,w,d,h,c,roof,lit=false,style=0){B(m,[x+.7,.016,z-.65],[w+1.5,.026,d+1.4],'#465c43');B(m,[x,.13,z],[w+.20,.26,d+.2],'#8d8f80');B(m,[x,h/2+.25,z],[w,h,d],c,[],.04);m.roof([x,h+.25,z],w+.32,d*.29,d+.45,roof);B(m,[x+w*.30,h+.65,z-d*.21],[.46,1.23,.48],'#8d5842');B(m,[x+w*.30,h+1.30,z-d*.21],[.54,.16,.56],'#b9a99a');let front=z+d/2;for(let f=0;f<Math.floor(h/1.65);f++){let y=.98+f*1.7;for(let xx of [-w*.29,w*.29])window(m,x+xx,y,front,.72,.78,lit);}
 B(m,[x,.89,front+.08],[.80,1.75,.14],style%2?'#385e58':'#744d49');B(m,[x,.89,front+.18],[.63,1.57,.06],style%2?'#54746c':'#915e50');S(m,[x+.25,.84,front+.23],[.06,.06,.05],'#dbb66b',8,4);
 B(m,[x,.13,front+.7],[1.64,.25,1.3],'#c0b9a5');B(m,[x,.045,front+1.5],[1.2,.09,1.5],'#b4b3a7');if(style%3===0){B(m,[x,2,front+.65],[2.32,.15,1.5],'#e0d4bb');for(let xx of [-1,1])B(m,[x+xx,1.15,front+1.13],[.12,1.7,.12],'#e9e1cc');}
 for(let i=0;i<Math.floor(w*2);i++){let y=.35+i*.18;if(y>h-.15)break;B(m,[x,y,front+.025],[w,.024,.04],shade(c,.83))}
 let g=style%2?'#657c4c':'#567854';for(let xx of [-1,1]){S(m,[x+xx*(w*.4),.44,front+.52],[.47,.45,.42],g,8,5);B(m,[x+xx*(w*.4),.155,front+.52],[.95,.22,.72],'#8d765d')}
}
function car(m,x,z,c,angle=0){let p=(a,b,d)=>add([x,0,z],rot([a,b,d],0,angle,0));B(m,p(0,.42,0),[1.45,.64,2.65],c,[0,angle,0],.12);B(m,p(0,.93,-.27),[1.23,.63,1.32],'#527984',[0,angle,0],.08);B(m,p(0,1.27,-.27),[1.23,.11,1.31],c,[0,angle,0],.035);for(let a of [-.72,.72])for(let d of [-.78,.78])m.cyl(p(a,.29,d),.29,.29,.18,'#263137',10,[0,angle,Math.PI/2]);for(let a of [-.47,.47])B(m,p(a,.49,1.34),[.29,.18,.07],'#f8e2b0',[0,angle,0]);}
function plaza(m,loc){let night=['lab','forest','parallel','house'].includes(loc),rng=rand(2719),ground=night?'#35464a':'#66834b';
 for(let x=-80;x<85;x+=10)for(let z=-80;z<85;z+=10)B(m,[x,-.24,z],[10,.45,10],ground);
 // Connected street grid surrounding a broad civic plaza.
 for(let x of [-24,0,24]){for(let z=-50;z<=50;z+=5){B(m,[x,.012,z],[5.8,.045,5.02],'#424d54');for(let side of [-1,1])B(m,[x+side*3.45,.055,z],[1.1,.13,5.02],'#aaa99a')}for(let z=-50;z<=50;z+=4)B(m,[x,.044,z],[.10,.015,1.75],'#d6bc80')}
 for(let z of [-24,0,24]){for(let x=-50;x<=50;x+=5){B(m,[x,.024,z],[5.02,.045,5.7],'#485158');for(let side of [-1,1])B(m,[x,.065,z+side*3.4],[5.02,.13,1.08],'#b3b0a1')}for(let x=-50;x<=50;x+=4)B(m,[x,.052,z],[1.7,.017,.10],'#dfc38e')}
 for(let x=-6.5;x<=6.5;x++)for(let z=-6.5;z<=6.5;z++)B(m,[x,.12,z],[1,.21,1],(Math.round(x+z)%2===0?'#b9b19e':'#b3aa96'));for(let i=-6;i<=6;i++){B(m,[i,.232,0],[.025,.015,13.9],'#9f9b8b');B(m,[0,.233,i],[13.9,.015,.025],'#9f9b8b')}
 const palette=['#d2aa88','#819b9c','#b4bd9d','#dccdb1','#bc8e85','#a5a4bc','#d4b98c'],roofs=['#35434c','#865547','#66756d','#614b4d'];
 for(let row=-2;row<=2;row++)for(let col=-3;col<=3;col++){let x=col*9.1+4.6,z=row*11.5-11;if(Math.abs(x)<8&&Math.abs(z)<9||Math.abs(x-24)<4||Math.abs(x+24)<4||Math.abs(z+24)<4||Math.abs(z-24)<4)continue;let w=4.7+rng()*1.4,d=4+rng()*1.1,h=2.7+(rng()<.28?1.6:0);house(m,x,z,w,d,h,palette[Math.floor(rng()*palette.length)],roofs[Math.floor(rng()*roofs.length)],night,(row+col+9));tree(m,x+3.5,z+2.6,2.7+rng()*1.1,col+3)}
 // Signature courthouse: angular dark-copper observatory, not a reference design.
 B(m,[0,2.1,-11],[7.6,4.2,4.5],'#cebca1');B(m,[0,4.3,-11],[8.2,.25,4.9],'#455b62');for(let x of [-3,-1.5,1.5,3]){B(m,[x,2.1,-8.57],[.36,3.7,.35],'#e9dcc2');window(m,x,2.7,-8.55,.62,.85,night)}
 B(m,[0,5.18,-11],[2.5,1.65,2.5],'#9a865f');m.cyl([0,6.15,-11],1.85,0,1.2,'#4f817e',8);m.cyl([0,6.9,-11],.13,.13,.5,'#d1b287',8);B(m,[0,.28,-8],[3.5,.42,1.8],'#ac9c88');B(m,[0,1.25,-8.65],[1.6,2.3,.2],'#3c595d');B(m,[0,3.75,-8.55],[2.8,.32,.25],'#8e725b');
 for(let i=0;i<8;i++){let a=i*Math.PI/4;lamp(m,Math.cos(a)*7.5,Math.sin(a)*7.5);if(i%2===0){let x=Math.cos(a)*5.6,z=Math.sin(a)*5.6;B(m,[x,.37,z],[1.8,.74,.9],'#7f8b74');for(let j=-1;j<=1;j++)S(m,[x+j*.5,.94,z],[.4,.38,.4],'#627e55',8,4)}}
 for(let i=0;i<11;i++)car(m,(i%2?1:-1)*(24+1.7),-38+i*7,palette[i%7]);
 for(let i=0;i<65;i++){let a=rng()*Math.PI*2,r=40+rng()*30;pine(m,Math.cos(a)*r,Math.sin(a)*r,3.5+rng()*5)}
 // Broad rock ridgelines and snow caps, with atmospheric distance and true parallax.
 for(let i=0;i<20;i++){let a=i*Math.PI*2/20,h=15+rng()*21,x=Math.cos(a)*91,z=Math.sin(a)*91,r=15+rng()*11;m.cyl([x,h/2-1,z],r,1,h,'#686f70',5,[0,a,0]);m.cyl([x,h*.80,z],r*.29,.75,h*.37,'#d3d8d7',5,[0,a,0])}
}
function room(m,loc){let isLunch=loc==='lunchbox';B(m,[0,-.3,0],[18,.6,15],isLunch?'#51514a':'#a9aca5');for(let x=-8;x<9;x++)for(let z=-7;z<8;z++)if((x+z)%2===0)B(m,[x,.018,z],[.96,.035,.96],isLunch?'#65665d':'#d8d9d1');B(m,[0,4,-6.8],[18,8,.4],isLunch?'#303b3c':'#b9b4a5');B(m,[-9,4,0],[.4,8,14],isLunch?'#384143':'#adaeaa');B(m,[9,4,0],[.4,8,14],isLunch?'#384143':'#adaeaa');
 if(isLunch){for(let i=-7;i<=7;i+=2)B(m,[i,3.8,-6.5],[.13,7.7,.35],'#566764');B(m,[0,6.5,-6.48],[9,1.7,.22],'#c9b790');for(let i=-3;i<=3;i++)B(m,[i,6.6,-6.30],[.65,.7,.13],'#806c83');B(m,[-5,1,-3],[3.1,2,2.5],'#cbb073',[],.18);}
 else{B(m,[-4,1,-4],[5,2,1.5],'#739095');B(m,[-4,2.05,-4],[5.2,.18,1.65],'#ece3d1');for(let x of [2,4])window(m,x,3.5,-6.5,1.75,2.4,true);B(m,[0,1,0],[3.4,.16,2.3],'#8b5c43');for(let x of [-1.5,1.5])for(let z of [-.9,.9])B(m,[x,.48,z],[.18,1,.18],'#77543f');for(let x of [-3,3]){B(m,[x,.48,0],[1.25,.2,1.2],'#966950');B(m,[x,.95,-.55],[1.25,1.4,.2],'#966950');}m.cyl([0,4.8,0],.9,.3,.7,'#4e625d',16);B(m,[0,4.33,0],[.65,.13,.65],'#ffe3a1');}
}
function staticMesh(loc){let k=loc==='sky'?'sky':loc==='lunchbox'?'lunchbox':loc==='house'||loc==='lab'?'house':loc==='parallel'?'parallel':loc==='forest'?'forest':loc==='street'?'street':loc==='school'?'school':loc==='market'?'market':loc==='carnival'?'carnival':loc==='clinic'?'clinic':loc==='bakery'?'bakery':'town';if(staticCache.has(k))return [k,staticCache.get(k)];let m=new Mesh();if(k==='lunchbox'||k==='house')room(m,k);else if(k==='sky'){let rnd=rand(882);for(let i=0;i<64;i++){let a=rnd()*Math.PI*2,r=9+rnd()*48;let x=Math.cos(a)*r,z=Math.sin(a)*r,y=-5+rnd()*3;S(m,[x,y,z],[3+rnd()*4,1+rnd(),2+rnd()*3],'#d9dfdc',11,5)}}else if(k==='forest'){let r=rand(2931);for(let x=-40;x<=40;x+=5)for(let z=-40;z<=40;z+=5){B(m,[x,-.19,z],[5,.36,5],'#495b46');if(Math.abs(x)>3)pine(m,x+r()*1.7,z+r()*2,4.8+r()*6)}for(let z=-25;z<=25;z+=3)B(m,[0,.02,z],[4,.04,3],'#89785f');for(let i=0;i<20;i++){let a=r()*Math.PI*2,xx=Math.cos(a)*43,zz=Math.sin(a)*43;m.cyl([xx,6,zz],8,1,13,'#5d6767',6)}}
 else{plaza(m,k);let offsets={street:[6,24],school:[-13,12],market:[14,12],clinic:[-14,-15],bakery:[14,-13],carnival:[0,24]};if(offsets[k]){let [x,z]=offsets[k];for(let i=0;i<m.data.length;i+=9){m.data[i]-=x;m.data[i+2]-=z}}}
 const a=new Float32Array(m.data);staticCache.set(k,a);return [k,a]}
function model(m,ch,p,heading,pose,exp,t,sc=1){let col=shade(ch.color,.88),skin=ch.skin,hair=ch.hair,id=ch.id;let local=(v)=>add(p,rot(scale([v[0],v[1]+(id!=="Morph"&&v[1]>.70?.16:0),v[2]],sc),0,heading,0));const bx=(v,s,c,r=[0,0,0],bevel=.045)=>B(m,local(v),scale(s,sc),c,[r[0]||0,(r[1]||0)+heading,r[2]||0],bevel*sc),ball=(v,s,c,n=12)=>S(m,local(v),scale(s,sc),c,n,7),limb=(a,b,w,d,c)=>m.beam(local(a),local(b),w*sc,d*sc,c);
 let isAir=['float','panic','fall','reach'].includes(pose),running=pose==='sprint',walking=['chase','escape','walk','sprint'].includes(pose),press=pose==='press',point=pose==='point'||pose==='reveal',act=press||point||pose==='carry'||pose==='eat',arm=press?ease(t/.55):point?ease(t/.45):0,step=walking?Math.sin(t*(running?13:7)):0;
 if(id==='Morph'){let q=pose==='transform'?mix(.8,2.2,ease(t/1.3)):1;if(pose==='transform'){bx([0,.65*q,0],[1.3*q,1.3*q,1.3*q],'#e4dccc',[],.18*q)}else{ball([0,.40,0],[.55,.43,.50],'#e5dac7');for(let x of [-.35,.35])ball([x,.75,0],[.17,.27,.16],'#927ac9');}for(let i=-1;i<=1;i++){ball([i*.22*q,.59*q,.44*q],[.09,.12,.07],'#faf1da');ball([i*.22*q,.59*q,.50*q],[.038,.064,.028],'#34334b')}return}
 let wid=id==='Niko'?.84:.72, head=id==='Niko'?.70:.68, dark=id==='Null',pants=id==='Ziggy'?'#343342':id==='Mimi'?'#d7af4b':id==='Niko'?'#d8bd90':'#3c4c59';
 // Feet stay on the floor during idle; only walking steps lift one foot.
 for(let side of [-1,1]){let x=side*wid*.27,forward=step*side*(running?.49:.23),footY=walking?Math.max(0,step*side)*(running?.34:.12):0;if(isAir){forward=side*.25;footY=.11*side}if(pose==='sit'){forward=.44;footY=0}let ankle=[x,.18+footY,forward],hip=[x,pose==='sit'?.70:.77,0];if(running){let knee=[x,.48+footY*.38,forward*.40+Math.max(0,-step*side)*.22];limb(hip,knee,.30,.32,pants);limb(knee,ankle,.27,.29,pants)}else limb(hip,ankle,.30,.32,pants);bx([x,.115+footY,forward+.07],[.33,.19,.48],id==='Ziggy'?'#e9dfcf':id==='Mimi'?'#b74b65':'#34363d',[],.04)}
 bx([0,1.05,0],[wid,.65,.45],col,[],.065);bx([0,.745,0],[wid,.12,.47],shade(col,.8),[],.025);
 if(id==='Ziggy'||id==='Niko'){bx([0,1.23,-.18],[wid*.77,.4,.26],shade(col,.83),[],.09);bx([0,.96,.239],[wid*.56,.18,.045],shade(col,.78),[],.025);for(let x of [-.08,.08])bx([x,1.22,.243],[.026,.21,.025],'#e8d8c3')}
 if(id==='Ziggy'||id==='Niko'){for(let side of [-1,1])bx([side*.22,1.05,.237],[.018,.45,.025],shade(col,.73),[0,0,side*.025],.004)}
 if(id==='Grandpa'){bx([0,1.23,.24],[.22,.34,.035],'#e4ddc9');for(let i=0;i<3;i++)bx([0,.86+i*.11,.25],[.045,.045,.018],'#bea98b')}if(id==='Dex'){bx([0,1.25,.24],[.34,.19,.035],'#d7e9dd');for(let i=0;i<3;i++){bx([0,.93+i*.105,.254],[.06,.05,.025],'#dbbb85')}}
 if(id==='Mimi'){for(let x of [-.20,.20])bx([x,1.12,.245],[.10,.48,.045],'#aa8d39');bx([0,.96,.25],[.45,.29,.055],'#f5d66e')}
 for(let side of [-1,1]){let shoulder=[side*(wid/2+.13),1.28,0],swing=walking?-step*side*(running?.49:.28):0;let hand=[side*(wid/2+.16),running?1.01:.71,swing+.04];if(isAir||pose==='celebrate')hand=[side*.68,1.43+(pose==='celebrate'?.26:0),.17];if(pose==='fist')hand=side===1?[side*.43,1.18,.55]:[side*.44,.73,.08];if(side===1&&act)hand=[side*(press?.16:.51),mix(.75,press?1.0:1.47,arm),mix(.05,press?.70:.40,Math.max(arm,.6))];let elbow=vec(shoulder,hand,.53);elbow[0]+=side*.04;limb(shoulder,elbow,.26,.31,col);limb(elbow,hand,.235,.25,shade(col,.94));bx(hand,[.23,.24,.25],skin,[],.045)}
 bx([0,1.42,0],[.30,.14,.30],skin,[],.035);bx([0,1.74,0],[head,.63,.60],skin,[],.105);
 if(dark){bx([0,1.79,-.12],[.79,.77,.72],'#242836',[],.13);bx([0,1.74,.245],[.58,.47,.12],'#151a24',[],.09)}else{bx([0,2.00,-.06],[head+.04,.20,.66],hair,[],.09);bx([0,1.78,-.25],[head+.04,.49,.16],hair,[],.07);if(id==='Ziggy'){for(let v of [-1,1])bx([v*.34,1.72,-.02],[.12,.55,.56],hair,[],.055);bx([-.15,1.95,.29],[.42,.16,.12],hair,[0,0,-.12],.055)}else if(id==='Mimi'){for(let side of [-1,1])ball([side*.40,2.04,-.08],[.22,.23,.24],hair);bx([0,1.96,.29],[.65,.15,.13],hair,[],.07)}else{for(let i=0;i<4;i++)bx([-.22+i*.14,2.03+(i%2)*.04,.13],[.18,.21,.38],hair,[.13,0,-.12+i*.07],.07)}}
 const fz=.301,eyeSize=['scared','surprised'].includes(exp)?1.16:1;
 for(let side of [-1,1]){let x=side*.145,y=1.79;ball([x,y,fz-.008],[.076,.057*eyeSize,.010],dark?'#89e6d5':'#dedbd0',10);if(!dark){ball([x+.012,y-.006,fz+.002],[.039,.041,.009],'#534632',10);ball([x+.012,y-.005,fz+.010],[.020,.032,.006],'#151a1b',9);ball([x+.023,y+.011,fz+.016],[.009,.009,.003],'#fffdf0',7);let sl=exp==='angry'?side*.28:exp==='worried'?-side*.20:0;bx([x,1.89,fz+.016],[.14,.027,.033],hair,[0,0,sl],.01)}if(id==='Dex'){for(let q of [-1,1])bx([x+q*.095,y,fz+.04],[.025,.17,.035],'#cc9b49',[],.01);for(let q of [-1,1])bx([x,y+q*.085,fz+.04],[.20,.025,.035],'#cc9b49',[],.01)}}
 if(!dark){for(let side of [-1,1]){ball([side*(head*.49),1.72,.006],[.051,.098,.066],shade(skin,.94),9);ball([side*(head*.51),1.72,.044],[.026,.060,.019],shade(skin,.83),8)}ball([0,1.70,fz+.018],[.044,.052,.048],shade(skin,.91),9);if(['scared','surprised'].includes(exp))ball([0,1.60,fz+.009],[.052,.034,.014],'#573b40',10);else{let yy=exp==='happy'||exp==='smirk'?.028:exp==='worried'||exp==='angry'?-.024:0;limb([-.09,1.60+yy,fz+.018],[0,1.60,fz+.027],.022,.024,'#644447');limb([0,1.60,fz+.027],[.09,1.60+yy,fz+.018],.022,.024,'#644447')}}
}
// Background population: same block-character silhouettes, less geometry than
// the principal cast because residents occupy distant shots.
function resident(m,c,p,heading,pose,t){let scale=.63,move=pose==='walk',a=move?Math.sin(t*6):0;
 const pos=v=>add(p,rot(v.map(x=>x*scale),0,heading,0)),box=(v,sz,col)=>B(m,pos(v),sz.map(x=>x*scale),col,[0,heading,0]);
 for(let sign of [-1,1]){let z=sign*a*.23;box([sign*.18,.40,z],[.28,.65,.32],'#3e4950');box([sign*.18,.10,z+.06],[.33,.15,.4],'#272d33');box([sign*.44,1.0,-z],[.22,.56,.24],c.color);box([sign*.44,.69,-z],[.21,.17,.22],c.skin)}
 box([0,1.05,0],[.68,.65,.43],c.color);box([0,1.73,0],[.65,.59,.57],c.skin);box([0,2.00,-.03],[.69,.16,.61],c.hair);
}
function button(m,x,z,pressed=0){m.cyl([x,.17,z],.96,.96,.28,'#526069',24);m.cyl([x,.40,z],.73,.73,.27,'#39464a',24);m.cyl([x,.57-pressed*.13,z],.64,.57,.23,'#b93143',24);S(m,[x,.69-pressed*.13,z],[.57,.17,.57],'#ed4b50',24,8);m.cyl([x,.37,z],.82,.82,.065,'#cc9f59',24)}
function sign(m,x,z,back=false){B(m,[x,.9,z],[.13,1.8,.13],'#535851');B(m,[x,1.67,z],[1.8,1.0,.12],'#484d4a',[],.03);B(m,[x,1.67,z+.08],[1.63,.83,.055],back?'#d7aa70':'#ded4b5');for(let i=0;i<3;i++)B(m,[x,1.93-i*.23,z+.113],[1.2-(i%2)*.25,.055,.017],i===0?'#9d4e43':'#78776d');}
function monster(m,p,t,scaleFactor=1){let k=scaleFactor;const q=v=>add(p,scale(v,k)),bx=(v,s,c,r=[],b=.035)=>B(m,q(v),scale(s,k),c,r,b*k),ba=(v,s,c,n=10)=>S(m,q(v),scale(s,k),c,n,6),beam=(a,b,w,d,c)=>m.beam(q(a),q(b),w*k,d*k,c);if(k<.03)return;
 // Hollow Harvester — original chitin-armored creature, long jointed limbs, empty mask and ember slits.
 const obsidian='#242a2b', slate='#3b4546', edge='#59615b', bone='#a9a290',deep='#141919',rust='#795044';
 let sway=Math.sin(t*.53)*.11;
 // narrow rib cage and segmented vertebrae, not an oversized round body
 ba([0,3.70,-.12],[1.34,2.02,1.0],obsidian,12);
 ba([0,4.74,-.14],[1.84,1.15,.94],slate,11);
 for(let row=0;row<7;row++){let y=3.03+row*.31,w=1.02+Math.sin(row/6*Math.PI)*.48;for(let side of [-1,1]){
 beam([side*.10,y-.11,.80],[side*w,y+.14,.45],.15,.20,row%2?edge:slate);
 beam([side*w,y+.14,.45],[side*(w+.11),y+.31,-.23],.18,.22,obsidian);
 bx([side*.18,y,.86],[.10,.16,.15],rust,[0,0,side*.2],.025);
 }}
 for(let i=0;i<7;i++)bx([0,2.7+i*.35,-1.02],[.66,.23,.40],edge,[-.06,0,(i%2?1:-1)*.13],.03);
 // angular shoulder plating; limb joints and skeletal, hooked hands
 for(let side of [-1,1]){
 let sh=[side*1.45,4.97,-.02],el=[side*(2.72+sway*side),3.54,.02],wr=[side*2.58,1.75,.88];
 ba(sh,[.71,.62,.65],slate,9);
 bx([side*1.77,5.12,-.05],[.80,.70,.91],edge,[0,0,-side*.43],.07);
 beam(sh,el,.57,.71,obsidian);ba(el,[.44,.50,.46],slate,9);
 for(let i=0;i<3;i++){let a=vec(sh,el,.23+i*.23);bx([a[0],a[1],a[2]+.26],[.36,.39,.26],edge,[0,0,side*.60],.025)}
 beam(el,wr,.37,.46,slate);beam([el[0]-side*.22,el[1]-.10,el[2]+.04],[wr[0]-side*.10,wr[1]+.10,wr[2]+.03],.14,.14,deep);
 ba(wr,[.35,.30,.30],obsidian,9);
 for(let i=0;i<4;i++){let base=[wr[0]+(i-1.5)*.18,wr[1]-.14,wr[2]+.19],mid=[base[0]+side*.09,base[1]-.43,base[2]+.24],tip=[mid[0]-side*.07,mid[1]-.20,mid[2]-.15];
 beam(base,mid,.13,.15,edge);beam(mid,tip,.11,.12,bone);}
 // jointed legs only partly visible, huge dark silhouette
 let hip=[side*.67,2.30,-.12],knee=[side*1.40,1.15,-.20],foot=[side*1.30,.10,.53];beam(hip,knee,.60,.66,obsidian);ba(knee,[.40,.45,.46],slate,9);beam(knee,foot,.42,.52,deep);bx([foot[0],.19,.63],[.66,.35,1.06],slate,[0,side*.1,0],.05);
 }
 // Tall neck, faceted bone-carapace with dark recessed eyes and a vertical fracture.
 beam([0,4.98,-.08],[sway,6.03,.09],.61,.61,deep);
 for(let i=0;i<5;i++)bx([sway*i/5,5.13+i*.18,.11],[.62-i*.025,.13,.65],slate,[0,0,i*.035],.025);
 let head=[sway,6.52,.19];
 ba(head,[1.12,1.01,.82],obsidian,13);
 let f=[head[0],6.48,.65];ba(f,[.85,.96,.49],bone,12);
 // jagged layered cheek plates continue down from the bone shell;
 // the shape reads as an elongated skull rather than a square robotic face.
 for(let side of [-1,1]){
 ba([head[0]+side*.57,6.35,.81],[.26,.39,.21],edge,8);
 beam([head[0]+side*.53,6.31,.99],[head[0]+side*.22,5.84,.98],.16,.13,bone);
 }
 ba([head[0],5.93,.80],[.34,.31,.26],bone,9);

 for(let side of [-1,1]){
 let X=head[0]+side*.32;
 bx([X,6.71,1.066],[.42,.18,.10],deep,[0,0,side*.14],.027);
 bx([X+side*.04,6.714,1.118],[.20,.037,.025],'#f6a24c',[0,0,side*.14],.006);
 beam([head[0]+side*.17,6.99,1.075],[head[0]+side*.71,6.82,1.030],.055,.045,edge);
 beam([head[0]+side*.74,6.47,1.03],[head[0]+side*.45,6.10,1.06],.09,.06,slate);
 bx([head[0]+side*.90,6.58,.36],[.33,.99,.58],slate,[.14,0,side*.29],.045);
 }
 beam([head[0]-.04,6.44,1.064],[head[0]+.10,6.17,1.07],.032,.044,deep);
 beam([head[0]+.10,6.17,1.07],[head[0]-.04,5.91,1.04],.035,.040,deep);
 // One asymmetric broken crest, visibly distinct from the mask.
 for(let i=0;i<4;i++)beam([head[0]-.75+i*.16,7.01+i*.05,.02],[head[0]-.96+i*.2,7.45+i*.07,-.35],.16,.24,slate);
}
function portal(m,x,y,z,t){for(let i=0;i<38;i++){let a=i*Math.PI*2/38+t*.3;S(m,[x+Math.cos(a)*2.8,y+Math.sin(a)*3.3,z],[.32,.36,.30],i%2?'#a477d6':'#e2afee',7,4)}S(m,[x,y,z-.16],[2.65,3.18,.19],'#392e5a',26,9)}
function prop(m,e,p,t,loc){let [x,y,z]=p;switch(e.prop){case 'homework':for(let i=0;i<6;i++){let fade=e.action==='vanish'?1-ease(t/.9):1;if(fade<.05)break;B(m,[x+(i%3-.8)*.1,y+.85+i*.028+Math.max(0,1-fade),z+.45],[.46,.024,.60],'#eee5c9',[0,i*.09,0]);for(let j=0;j<3;j++)B(m,[x,y+.871+i*.028+Math.max(0,1-fade),z+.32+j*.11],[.29,.004,.016],'#8e9395')}break;
 case 'sandwich':B(m,[x+.25,y+.84,z+.46],[.48,.16,.40],'#a97a43',[],.05);B(m,[x+.25,y+.92,z+.46],[.48,.06,.40],'#6c9551');B(m,[x+.25,y+.99,z+.46],[.48,.15,.40],'#d4ae6d',[],.05);break;
 case 'portal':portal(m,x,3,z-3,t);break;case 'ice':B(m,[x,y+1.05,z],[1.4,2.1,1.15],'#8ab9c9',[],.12);break;case 'letter':B(m,[x,y+.81,z+.52],[.52,.34,.035],'#eae2ca',[],.02);break;
 case 'cushion':S(m,[0,.40,0],[4.6,.55,3.5],'#d8c6de',24,10);break;case 'clock':m.cyl([x+1,y+1.25,z],.65,.65,.13,'#a78965',24,[Math.PI/2,0,0]);m.cyl([x+1,y+1.25,z+.07],.55,.55,.05,'#ece7d6',24,[Math.PI/2,0,0]);B(m,[x+1,y+1.40,z+.11],[.045,.30,.03],'#39474a');break;
 case 'balloon':S(m,[x,y+2.9,z],[.32,.43,.32],'#eab066',12);B(m,[x,y+2.25,z],[.018,1.1,.018],'#dcd7c6');break;case 'coin':m.cyl([x,y+1.1,z+.5],.28,.28,.09,'#d7ac5a',24,[Math.PI/2,0,0]);break;
 case 'gameboard':B(m,[x,y+.28,z+.8],[3,.14,2.3],'#b0a080');for(let i=-2;i<=2;i++)for(let j=-2;j<=2;j++)B(m,[x+i*.48,y+.37,z+.8+j*.4],[.42,.08,.37],(i+j)%2?'#c9a76b':'#6e9897');break;
 case 'door':B(m,[x+1,y+1.1,z],[1.45,2.2,.20],'#6f7774',[],.06);B(m,[x+1,y+1.1,z+.15],[1.18,2,.12],'#45515b');S(m,[x+1.43,y+1.1,z+.24],[.07,.07,.07],'#ceae68');break;
 case 'crystal':m.cyl([x,y+1.0,z+.45],.23,0,.7,'#a88cda',6);break;case 'key':B(m,[x,y+.96,z+.45],[.50,.07,.07],'#ddb866');S(m,[x-.30,y+.96,z+.45],[.17,.17,.055],'#ddb866',10);break;
 case 'cage':for(let i=-2;i<=2;i++)B(m,[x+i*.4,y+1.1,z+.65],[.08,2.2,.08],'#646970');break;}}
function matMul(a,b){let o=new Float32Array(16);for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(let k=0;k<4;k++)o[i*4+j]+=a[k*4+j]*b[i*4+k];return o}
function camera(eye,target,aspect,fov){let z=unit(sub(eye,target)),x=unit(cross([0,1,0],z)),y=cross(z,x),v=new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,eye),-dot(y,eye),-dot(z,eye),1]),f=1/Math.tan(fov*Math.PI/360),n=.08,far=250,p=new Float32Array([f/aspect,0,0,0,0,f,0,0,0,0,(far+n)/(n-far),-1,0,0,2*far*n/(n-far),0]);return matMul(p,v)}
function init(){screen=document.createElement('canvas');GL=screen.getContext('webgl',{antialias:true,preserveDrawingBuffer:true,alpha:false});if(!GL){software=true;softwareReady=true;return true}let g=GL;const shader=(type,src)=>{let sh=g.createShader(type);g.shaderSource(sh,src);g.compileShader(sh);if(!g.getShaderParameter(sh,g.COMPILE_STATUS))throw Error(g.getShaderInfoLog(sh));return sh};prog=g.createProgram();g.attachShader(prog,shader(g.VERTEX_SHADER,`attribute vec3 aPos,aNorm,aColor; uniform mat4 uVP; uniform vec3 uEye; varying vec3 c,n,p; varying float dist; void main(){p=aPos;n=aNorm;c=aColor;dist=length(aPos-uEye);gl_Position=uVP*vec4(aPos,1.0);}`));g.attachShader(prog,shader(g.FRAGMENT_SHADER,`precision mediump float; varying vec3 c,n,p;varying float dist; uniform vec3 uFog;uniform float night;void main(){vec3 N=normalize(n);float sun=max(dot(N,normalize(vec3(-0.60,0.80,0.43))),0.0);float fill=max(dot(N,normalize(vec3(0.65,0.21,-0.60))),0.0);vec3 col=c*(vec3(0.44,0.49,0.55)+sun*vec3(0.83,0.76,0.60)+fill*0.18);col=mix(col,col*vec3(.54,.64,.93),night*.82);float f=smoothstep(40.,145.,dist);gl_FragColor=vec4(mix(col,uFog,f*.64),1.);}`));g.linkProgram(prog);if(!g.getProgramParameter(prog,g.LINK_STATUS))throw Error(g.getProgramInfoLog(prog));g.useProgram(prog);g.enable(g.DEPTH_TEST);g.depthFunc(g.LEQUAL);buf=g.createBuffer();staticBuf=g.createBuffer();return true}
// Depth-buffered software 3D fallback for browsers with no GPU/WebGL. Same
// geometry and camera, rendered at an adaptive preview resolution.
function softDraw(canvas,meshes,M,eye,fog,night){
 if(!softSurface)softSurface=document.createElement('canvas');
 let width=Math.min(canvas.width,360),height=Math.round(width*canvas.height/canvas.width);
 if(softSurface.width!==width||softSurface.height!==height){softSurface.width=width;softSurface.height=height}
 let c=softSurface.getContext('2d'),im=c.createImageData(width,height),px=im.data,depth=new Float32Array(width*height);depth.fill(1e9);
 let sky=night?[23,37,57]:[71,138,195],horizon=fog.map(x=>Math.round(x*255));
 for(let y=0;y<height;y++){let k=ease(y/height),r=mix(sky[0],horizon[0],k)|0,g=mix(sky[1],horizon[1],k)|0,b=mix(sky[2],horizon[2],k)|0;for(let x=0;x<width;x++){let i=(y*width+x)*4;px[i]=r;px[i+1]=g;px[i+2]=b;px[i+3]=255}}
 const project=(x,y,z)=>{let w=M[3]*x+M[7]*y+M[11]*z+M[15];if(w<=.06)return null;return [(M[0]*x+M[4]*y+M[8]*z+M[12])/w*width/2+width/2,(-((M[1]*x+M[5]*y+M[9]*z+M[13])/w)+1)*height/2,1/w]};
 for(let data of meshes){for(let i=0;i<data.length;i+=27){let a=project(data[i],data[i+1],data[i+2]),b=project(data[i+9],data[i+10],data[i+11]),d=project(data[i+18],data[i+19],data[i+20]);if(!a||!b||!d)continue;
 let minX=Math.max(0,Math.floor(Math.min(a[0],b[0],d[0]))),maxX=Math.min(width-1,Math.ceil(Math.max(a[0],b[0],d[0]))),minY=Math.max(0,Math.floor(Math.min(a[1],b[1],d[1]))),maxY=Math.min(height-1,Math.ceil(Math.max(a[1],b[1],d[1])));if(minX>maxX||minY>maxY)continue;
 let area=(b[0]-a[0])*(d[1]-a[1])-(b[1]-a[1])*(d[0]-a[0]);if(Math.abs(area)<.03)continue;
 let nx=(data[i+3]+data[i+12]+data[i+21])/3,ny=(data[i+4]+data[i+13]+data[i+22])/3,nz=(data[i+5]+data[i+14]+data[i+23])/3,sun=Math.max(0,-nx*.55+ny*.75+nz*.40),fill=Math.max(0,nx*.65+ny*.21-nz*.60)*.14,dist=1/((a[2]+b[2]+d[2])/3),f=ease((dist-40)/105)*.64;
 let rr=clamp(mix(data[i+6]*(.44+sun*.83+fill)*(night?.65:1),fog[0],f))*255|0,gg=clamp(mix(data[i+7]*(.49+sun*.76+fill)*(night?.75:1),fog[1],f))*255|0,bb=clamp(mix(data[i+8]*(.55+sun*.60+fill)*(night?.93:1),fog[2],f))*255|0;
 let inv=1/area;
 for(let y=minY;y<=maxY;y++)for(let x=minX;x<=maxX;x++){let u=((x+.5-a[0])*(d[1]-a[1])-(y+.5-a[1])*(d[0]-a[0]))*inv,v=((b[0]-a[0])*(y+.5-a[1])-(b[1]-a[1])*(x+.5-a[0]))*inv;if(u<-.002||v<-.002||u+v>1.002)continue;let dd=1/(a[2]*(1-u-v)+b[2]*u+d[2]*v),k=y*width+x;if(dd>=depth[k])continue;depth[k]=dd;let j=k*4;px[j]=rr;px[j+1]=gg;px[j+2]=bb}
 }}
 c.putImageData(im,0,0);let out=canvas.getContext('2d');out.imageSmoothingEnabled=true;out.drawImage(softSurface,0,0,canvas.width,canvas.height)
}
function drawBuffer(data,b,upload){let g=GL;g.bindBuffer(g.ARRAY_BUFFER,b);if(upload)g.bufferData(g.ARRAY_BUFFER,data,b===staticBuf?g.STATIC_DRAW:g.DYNAMIC_DRAW);for(let [i,n] of ['aPos','aNorm','aColor'].entries()){let a=g.getAttribLocation(prog,n);g.enableVertexAttribArray(a);g.vertexAttribPointer(a,3,g.FLOAT,false,36,i*12)}g.drawArrays(g.TRIANGLES,0,data.length/9)}
const activeEvent=LegacyRenderer.activeEvent,wordsForCaption=LegacyRenderer.wordsForCaption;
function refundSet(kind){
 let key='refund-'+kind;if(staticCache.has(key))return[key,staticCache.get(key)];let m=new Mesh();
 if(kind==='shop'){
  B(m,[0,-.15,0],[18,.3,18],'#4c4943');for(let x=-8;x<9;x++)for(let z=-8;z<9;z++)if((x+z)%2===0)B(m,[x,.009,z],[.98,.018,.98],'#5d574d');
  B(m,[0,3.3,-5.7],[18,6.6,.45],'#302b36');B(m,[-8.8,3.3,0],[.4,6.6,12],'#3b303a');B(m,[8.8,3.3,0],[.4,6.6,12],'#3b303a');
  for(let x=-7;x<=7;x+=3.5){B(m,[x,2.4,-4.82],[3.1,4.75,.20],'#72523d');for(let y=.55;y<=4.4;y+=1.25)B(m,[x,y,-4.0],[3.18,.13,1.5],'#ac774f')}
  B(m,[0,.57,-.95],[5.3,1.14,1.42],'#674936',[],.05);B(m,[0,1.16,-.95],[5.7,.12,1.64],'#c19768',[],.035);
  for(let x of [-6.6,6.6]){B(m,[x,2.7,1.1],[.32,5.4,.32],'#85634d');B(m,[x,4.6,1.1],[1.35,.20,.8],'#e9b968');}
 }else if(kind==='house'){room(m,'house');}
 else{
  plaza(m,'town');for(let q of [-1,1])for(let j=0;j<9;j++){let x=q*6.2,z=-8+j*2.0;B(m,[x,3.55,z],[.05,.06,2.1],'#b7a389');S(m,[x,3.48,z],[.13,.14,.13],['#ffbd70','#f1d991','#a5e4dc','#de8489'][j%4],7,4)}
  B(m,[0,2.2,-3.9],[5.1,4.4,2.7],'#5e4645',[],.05);B(m,[0,4.5,-3.9],[5.6,.25,3.05],'#c99262');B(m,[0,1.5,-2.48],[2.1,2.98,.12],'#362c3b');for(let x of [-1.8,1.8])window(m,x,1.92,-2.45,.83,1.65,true);B(m,[0,3.43,-2.4],[4.55,.56,.17],'#3e2936');for(let x of [-2.2,2.2]){B(m,[x,1.4,-2.2],[.10,2.8,.10],'#e2c086');S(m,[x,2.7,-2.1],[.12,.16,.12],'#ffda8e',8,5)}
  // a quiet bench just beyond the shop plaza
  for(let x of [-1.4,1.4])B(m,[x,.39,2.6],[.12,.78,.65],'#343c3e');B(m,[0,.75,2.6],[3.3,.17,.76],'#a5774d');B(m,[0,1.25,2.21],[3.3,.45,.11],'#956b49');
 }
 let data=new Float32Array(m.data);staticCache.set(key,data);return[key,data]
}
function refundJar(m,x,y,z,c='#98e9dc',size=1,full=true){
 let d=.38*size,h=.65*size;
 m.cyl([x,y+.07*size,z],d*.9,d,.13*size,'#6c6058',16);
 if(full){S(m,[x,y+h*.52,z],[d*.83,h*.47,d*.83],c,12,6);for(let i=0;i<4;i++){let a=i*Math.PI/2;m.cyl([x+Math.cos(a)*d*.86,y+h*.5,z+Math.sin(a)*d*.86],.017*size,.017*size,h,'#bbded3',6)}}
 else {for(let i=0;i<4;i++){let a=i*Math.PI/2;m.cyl([x+Math.cos(a)*d*.86,y+h*.5,z+Math.sin(a)*d*.86],.017*size,.017*size,h,'#9faaa5',6)}}
 m.cyl([x,y+h,z],d,d*.96,.1*size,'#be965b',16);
}
function phone3(m,p,c='#182328',s=1){
 B(m,p,[.41*s,.69*s,.085*s],c,[0,0,-.15],.055*s);B(m,[p[0],p[1],p[2]+.05*s],[.34*s,.58*s,.018*s],'#90adbb',[0,0,-.15],.025*s);
}
function receipt3(m,p){B(m,p,[.48,.66,.025],'#f6ebcf',[0,0,.12],.01);for(let i=0;i<4;i++)B(m,[p[0],p[1]+.18-i*.12,p[2]+.02],[.34,.023,.008],'#746c65')}
function refund3D(canvas,shot,dt,cast,part,index,opts){
 if(!GL&&!softwareReady) init();let g=GL;if(screen.width!==canvas.width||screen.height!==canvas.height){screen.width=canvas.width;screen.height=canvas.height}
 let stage=shot.stage,q=clamp(dt/shot.duration),T=opts.globalTime??dt,p=ease(q),m=new Mesh(),night=.58,rushOutdoor=stage==='rush'&&q<.70,kind=rushOutdoor?'town':['hello','phone','emptyphoto','receipt'].includes(stage)?'house':['town','queue','recap','fireworks'].includes(stage)?'town':'shop',c=id=>cast.find(x=>x.id===id)||CAST.find(x=>x.id===id)||CAST[0];
 let eye,target,fov=49,focus=0,hero=[-1.1,0,1.6],grand=[1.1,0,1.6],clerk=[0,0,-2.1],overlay='',overlay2='',phonePic=null,stamp=false,closeJar=false;
 const person=(id,pos,heading=0,pose='react',exp='neutral',s=1)=>{shadeGround(m,pos[0],pos[2],.39,.28,.035);model(m,c(id),pos,heading,pose,exp,T,s)};
 let colors=['#76b9c9','#b3dcc4','#ddb477','#e4abae','#b69cd5','#e5dd9c'];
 if(kind==='shop'){
  for(let row=0;row<4;row++)for(let i=0;i<25;i++){let x=-7.5+i*.625,y=.65+row*1.25,z=-3.96;let empty=(stage==='refund'&&q>.72&&i%4===1)||(stage==='restore'&&i%4===1)||(stage==='remember'&&i%4===1);refundJar(m,x,y,z,colors[(i+row)%6],.67,!empty)}
  for(let i=0;i<18;i++){let x=(i%2?1:-1)*(3.1+(i%4)*1.12),z=1.8+(i%5)*.99+(i%3)*.13;resident(m,c(CAST[8+i%(CAST.length-8)].id),[x,0,z],i%2?-.9:.9,i%3===0?'walk':'react',T+i)}
  person('Clerk',clerk,0,'react','neutral'); 
 }else if(kind==='town'){
  for(let i=0;i<40;i++){let x=(i%2?1:-1)*(3.6+(i%6)*1.12),z=-8+(i*1.17)%21+(T*.22+i)%1.8;resident(m,c(CAST[8+i%(CAST.length-8)].id),[x,0,z],i%2?-.5:.55,i%5?'walk':'react',T+i)}
 }
 switch(stage){
 case 'town':person('Niko',[0,0,1.2],0,'walk','happy');eye=vec([18,19,29],[8,7,15],p);target=[0,2,-1];fov=57;overlay='YEAR-END REFUND';overlay2='December 31 • 2026';break;
 case 'queue':person('Niko',hero,.30,'walk','happy');person('Ziggy',[-2.6,0,0.75],.05,'react','neutral');person('Niko',[1.3,0,.4],-.38,'react','happy');eye=vec([-7,3.5,9],[2.7,2.3,6],p);target=[0,1.4,.2];fov=54;break;
 case 'purchase':person('Niko',[0,0,1.4],Math.PI,'carry','happy');if(q>.63){phone3(m,[.47,1.15,1.02],'#152b36',1.3);overlay='186 HOURS SOLD';overlay2='Reward: one new phone'}else receipt3(m,[0,1.28,-.2]);eye=vec([4.2,2.6,5.5],[2.6,2.2,3.8],p);target=[0,1.35,-.3];break;
 case 'hello':person('Niko',hero,.85,'fist','happy');person('Grandpa',grand,-.75,'react','worried');eye=vec([-4,2.6,5.5],[.8,2.1,4.5],p);target=[0,1.4,1.6];break;
 case 'phone':person('Niko',hero,0,'carry','worried');person('Grandpa',grand,-.3,'react','worried');phone3(m,[-.6,1.1,2.05]);eye=vec([-.1,2.4,5.7],[-.8,2.0,4.2],p);target=[-.7,1.45,1.6];if(q>.67)phonePic='empty';break;
 case 'emptyphoto':person('Niko',hero,0,'carry','scared');phonePic='empty';eye=vec([-3.1,2.4,4.9],[-1.2,2,4],p);target=[-1.1,1.45,1.6];break;
 case 'receipt':person('Niko',hero,0,'carry','worried');receipt3(m,[-.6,1.15,2.05]);overlay='186 HOURS';overlay2=q>.42?'NIKO + GRANDPA':'MEMORY EXCHANGE';eye=vec([-3.2,2.2,4.7],[-1.4,1.98,4.0],p);target=[-1.1,1.5,1.6];break;
 case 'shelf':person('Niko',[-1+2*p,0,2.5-1.5*p],Math.PI,'walk','worried');eye=vec([-7,3.1,8],[5.4,3.4,6.0],p);target=[0,2.1,-2.8];fov=63;break;
 case 'reachjar':person('Niko',[-1.2,0,.8],.25,'react','scared');refundJar(m,[0][0],1.2,.2,'#e4c57a',1.2,true);B(m,[1.7-1.1*ease(q/.6),1.62,.7],[.95,.24,.27],'#826745',[],.035);B(m,[1.23-1.1*ease(q/.6),1.62,.7],[.25,.23,.25],'#dcad87',[],.045);eye=vec([3.5,2.8,5],[.5,2.1,3.3],p);target=[0,1.7,.1];overlay='11:59 PM';overlay2='All exchanges close at midnight';break;
 case 'recap':person('Niko',[-.8,0,2.6],0,'sit','neutral');person('Grandpa',[.8,0,2.6],0,'sit','happy');eye=vec([-5,2.8,6.6],[1.5,2.5,6.1],p);target=[0,1.3,2.6];if(q>.45)phonePic='empty';break;
 case 'rush':{
  if(rushOutdoor){
   const u=q/.70,z=11.8-13.1*u,x=.8*Math.sin(u*Math.PI*3)*(1-u),heading=Math.PI+Math.atan2(x-.8*Math.sin(Math.max(0,u-.01)*Math.PI*3)*(1-Math.max(0,u-.01)),.131);
   person('Niko',[x,0,z],heading,'sprint','scared');
   // Full-size townspeople flank the route; they turn toward Dex as he passes.
   for(let j=0;j<7;j++){const side=j%2?1:-1,rz=10.4-j*1.64;person(CAST[8+j%(CAST.length-8)].id,[side*(1.75+.30*(j%3)),0,rz],side>0?-1.55:1.55,'react',Math.abs(z-rz)<2?'surprised':'neutral',.94)}
   // Shop shutter visibly descends as Dex approaches the entrance.
   let down=clamp((u-.57)/.43),h=.18+down*2.05;B(m,[0,2.99-h/2,-2.32],[2.13,h,.12],'#766767',[],.025);
   for(let j=0;j<8;j++)if(j*.27<h)B(m,[0,2.96-j*.27,-2.23],[2.12,.025,.03],'#a99b91');
   if(u<.34){eye=[7.7,4.6,14.2];target=[0,1.25,7.9];fov=62}
   else if(u<.76){eye=[4.3,2.6,z+2.7];target=[0,1.2,z-.65];fov=52}
   else{eye=[2.2,2.7,3.4];target=[0,1.55,-1.25];fov=58}
  }else{
   person('Niko',[0,0,1.25],Math.PI,'carry','scared');phone3(m,[.10,1.24,-.48],'#182a34');
   eye=vec([3.4,2.8,5.2],[1.8,2.22,3.8],ease((q-.70)/.30));target=[0,1.35,-.45];fov=52;
  }break;}
 case 'rules':person('Niko',[0,0,1.1],Math.PI,'react','worried');eye=vec([3.2,2.7,5.2],[1.2,2.45,4.1],p);target=[0,1.4,-.5];overlay='REFUND POLICY';overlay2='RETURN REWARD • UNSOLD MEMORIES ONLY';break;
 case 'refund':person('Niko',[0,0,1.1],Math.PI,'carry','determined');if(q<.45)phone3(m,[.1,1.24,.5]);else{phone3(m,[.7,1.24,-.65]);receipt3(m,[-.7,1.25,-.55]);}if(q>.50){overlay='REFUNDED';stamp=true;overlay2=q>.72?'Unsold memories returning':''}eye=vec([3.8,3.15,5.5],[1.1,2.65,3.8],p);target=[0,1.3,-.5];break;
 case 'restore':person('Niko',hero,0,'carry','surprised');phonePic=q<.65?'restored':'missing';eye=vec([-3,2.4,5],[-1.4,2,4.1],p);target=[-1.1,1.5,1.6];break;
 case 'revealgrandpa':person('Niko',[-1.4,0,1.7],.6,'react','surprised');if(q>.60){person('Grandpa',[1.0,0,.8],-.18,'carry','worried');refundJar(m,1.43,1.08,1.28,'#e4c57a',.8,true)}eye=vec([-2.4,2.75,6.8],[3.1,2.12,4.6],p);target=vec([-1.1,1.5,1.6],[1,1.6,.8],p);break;
 case 'grandpabuy':person('Grandpa',[0,0,1.25],Math.PI,'carry','worried');refundJar(m,.52,1.2,-.1,'#e4c57a',.8,true);receipt3(m,[-.7,1.24,-.1]);eye=vec([-4.7,2.6,6.2],[2.8,2.3,5],p);target=[0,1.4,-.4];overlay='EARLIER';break;
 case 'envelope':person('Grandpa',[.9,0,1.5],-.4,'react','worried');person('Niko',[-.9,0,1.5],.5,'react','worried');B(m,[0,1.21,-.35],[.88,.06,.55],'#ead5a5');eye=vec([3.4,2.7,5.5],[.7,2.4,4.5],p);target=[0,1.25,.2];overlay2='TO DEX • HAPPY NEW YEAR';break;
 case 'remember':person('Grandpa',[.82,0,1.6],-.7,q>.56?'fist':'carry',q>.56?'happy':'worried');person('Niko',[-.82,0,1.6],.7,q>.56?'fist':'react',q>.56?'happy':'worried');if(q<.58)refundJar(m,.35,1.14,2.04,'#e4c57a',.78,q<.25);eye=vec([-3.5,2.6,5.8],[.1,2.2,4.5],p);target=[0,1.45,1.6];break;
 case 'fireworks':person('Niko',[-.8,0,2.6],0,'sit','happy');person('Grandpa',[.8,0,2.6],0,'sit','happy');for(let j=0;j<6;j++){let cx=(j%3-1)*7,cy=7+(j%2)*3,z=-10-j*.4,tt=(T*.85+j*.37)%1,rr=tt*2.4;for(let a=0;a<20;a++){let rad=a*Math.PI/10;S(m,[cx+Math.cos(rad)*rr,cy+Math.sin(rad)*rr,z],[.08,.08,.08],colors[j],6,3)}}eye=vec([-3,2.9,7.2],[6.7,7.8,16],p);target=[0,2.6,0];fov=55;break;
 }
 let fog=[.19,.24,.35],vp=camera(eye,target,screen.width/screen.height,fov),[key,data]=refundSet(kind),dynamic=new Float32Array(m.data);
 if(software)softDraw(screen,[data,dynamic],vp,eye,fog,night);else{g.viewport(0,0,screen.width,screen.height);g.clearColor(...fog,1);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.useProgram(prog);g.uniformMatrix4fv(g.getUniformLocation(prog,'uVP'),false,vp);g.uniform3fv(g.getUniformLocation(prog,'uEye'),eye);g.uniform3fv(g.getUniformLocation(prog,'uFog'),fog);g.uniform1f(g.getUniformLocation(prog,'night'),night);drawBuffer(data,staticBuf,key!==lastKey);lastKey=key;drawBuffer(dynamic,buf,true)}
 let ctx=canvas.getContext('2d'),w=canvas.width,h=canvas.height;ctx.drawImage(screen,0,0);
 if(phonePic){
 let x=w*.15,y=h*.18,ww=w*.7,hh=h*.46;ctx.save();ctx.fillStyle='#161921';ctx.beginPath();ctx.roundRect(x,y,ww,hh,ww*.05);ctx.fill();ctx.fillStyle='#c6d8d5';ctx.fillRect(x+ww*.045,y+hh*.075,ww*.91,hh*.76);let py=y+hh*.075,px=x+ww*.045,pw=ww*.91,ph=hh*.76;ctx.fillStyle='#849f92';ctx.fillRect(px,py+ph*.50,pw,ph*.5);ctx.fillStyle='#6b5745';ctx.fillRect(px+pw*.13,py+ph*.56,pw*.74,ph*.10);ctx.fillRect(px+pw*.13,py+ph*.42,pw*.74,ph*.07);for(let j of [.19,.79])ctx.fillRect(px+pw*j,py+ph*.63,pw*.04,ph*.17);
 if(phonePic!=='empty'){for(let i=0;i<2;i++){let cx=px+pw*(.37+i*.26),cy=py+ph*.38;ctx.fillStyle=i?'#806247':'#34756a';ctx.fillRect(cx-pw*.07,cy,pw*.14,ph*.22);ctx.fillStyle='#d5a47f';ctx.fillRect(cx-pw*.065,cy-ph*.15,pw*.13,ph*.15);ctx.fillStyle=i?'#a5a5a1':'#42332e';ctx.fillRect(cx-pw*.07,cy-ph*.17,pw*.14,ph*.05);}}
 ctx.fillStyle='#eee8d8';ctx.textAlign='center';ctx.font='600 '+w*.039+'px system-ui';ctx.fillText(phonePic==='empty'?'FRIDAY • EMPTY BENCH':phonePic==='missing'?'ONE MEMORY MISSING':'FRIDAY • RESTORED',w/2,y+hh*.91);ctx.restore();
 }
 if(overlay||overlay2){ctx.save();ctx.textAlign='center';let y=h*.095;ctx.fillStyle='#191923e6';ctx.beginPath();ctx.roundRect(w*.055,y,w*.89,overlay&&overlay2?h*.10:h*.064,10);ctx.fill();ctx.fillStyle=stamp?'#8fe6b6':'#f7d596';ctx.font='800 '+w*.046+'px system-ui';if(overlay)ctx.fillText(overlay,w/2,y+h*.04,w*.83);if(overlay2){ctx.fillStyle='#f9f2e6';ctx.font='600 '+w*.026+'px system-ui';ctx.fillText(overlay2,w/2,y+(overlay?h*.076:h*.039),w*.83)}ctx.restore()}
 return true
}

function render3D(canvas,shot,dt,cast,part,index,opts){if(shot.stage)return refund3D(canvas,shot,dt,cast,part,index,opts);if(!GL&&!softwareReady&&!init())return false;let g=GL;if(screen.width!==canvas.width||screen.height!==canvas.height){screen.width=canvas.width;screen.height=canvas.height}let loc=shot.location,ev=activeEvent(shot,dt),t=ev.localT,mode=ev.action,T=opts.globalTime??dt,pilot=opts.pilot!==false&&shot.narration===STARTER.parts[part]?.[index]?.narration,sky=loc==='sky',roomy=['lunchbox','house','lab'].includes(loc),night=['forest','parallel','lab','house'].includes(loc)?1:0,cloud=sky,baseY=sky?2:0,wide=shot.focus==='wide',close=shot.focus==='close',count=shot.cast.length,hero=Math.max(0,shot.cast.indexOf(ev.actor));let positions=shot.cast.map((_,i)=>[(i-(count-1)/2)*1.42,baseY,roomy?1.1:1.3+(i%2)*.35]);let hasButton=loc==='square'||loc==='parallel'||ev.prop==='button'&&!sky,hasMonster=sky&&(part===1&&index>=6||part===2&&[0,6].includes(index)||mode==='monster'||ev.actor==='Monster')||loc==='parallel'&&mode==='monster';let m=new Mesh(),R=rand(23);
 if(!sky&&!roomy){for(let i=0;i<12;i++){let c=cast[6+i%(cast.length-6)]||cast[0],x=(i%2?1:-1)*(7.8+(i%3)*1.05),z=-5+i*.93,walking=(mode==='float'||mode==='panic')?mode:'walk',y=walking==='walk'?0:Math.min(8,dt*.9+i*.22);resident(m,c,[x,y,z+(walking==='walk'?((T*.45+i)%3):0)],i%2?Math.PI/2:-Math.PI/2,walking,T+i)}}
 if(hasButton){button(m,0,.05,mode==='press'?Math.sin(Math.PI*clamp(t/.8)):0);sign(m,-1.55,-.5,part===2&&index>=8)}
 if(pilot&&part===1&&[2,3].includes(index)){positions[0]=[.08,baseY,.96];for(let i=1;i<count;i++)positions[i]=[(i%2?-1:1)*(1.4+Math.floor(i/2)),baseY,1.75]}
 if(mode==='press'){positions[hero]=[.08,baseY,.96];for(let i=0;i<count;i++)if(i!==hero)positions[i]=[(i%2?-1:1)*(1.5+Math.floor(i/2)),baseY,1.7]}
 if(pilot&&part===1&&index===0){positions=[[-1.4,0,1.6],[1.3,0,1.45]]}
 if(pilot&&part===1&&index===4){positions=positions.map((p,i)=>[p[0]*1.4,Math.min(8,dt*.8)+i*.24,p[2]])}
 if(mode==='float'||mode==='panic'){positions=positions.map((p,i)=>[p[0],sky?baseY+.20*Math.sin(T+i)+i*.25:Math.min(9,(pilot&&part===1&&index===3?t:dt)*.9+i*.25),p[2]])}
 if(mode==='fall'){positions=positions.map((p,i)=>[p[0],sky?Math.max(-5,baseY+3-t*1.2):Math.max(.5,7-t*2.2),p[2]])}
 if(mode==='land'){positions=positions.map((p,i)=>[p[0],.48+Math.max(0,1-ease(t/.7))*2,p[2]])}
 if(mode==='chase'||mode==='escape'){positions=positions.map((p,i)=>[p[0]+Math.min(4,t*.85),p[1],p[2]+t*.3])}
 if(mode==='hide')positions=positions.map(p=>[p[0],p[1]-.18,p[2]]);
 if(hasMonster&&sky&&wide){
 // stagger people in depth beside the monster rather than presenting a line of dolls.
 positions=positions.map((p,i)=>[p[0]*1.18+(i%2?.32:-.12),baseY+.4+i%3*.40,1.3+(i%3)*1.3]);
 }
 if(hasMonster){let k=mode==='portal'?1.6*(1-ease(t/2)):1.6;monster(m,[0,sky?-1.5:0,pilot&&part===1&&index===6?mix(-16,-8,ease(dt/3)):-8],T,k);if(sky&&((part===1&&index===7)||(part===2&&index===0)||ev.prop==='lunchbox')){B(m,[0,-.1,-.6],[6.7,1.6,4.6],'#4e5b59',[],.18);let th=pilot&&part===1&&index===7?mix(-Math.PI/2,-.3,ease(dt/2)):-.3;B(m,[0,.74+2.2*Math.cos(th),-2.9-2.2*Math.sin(th)],[6.7,4.4,.25],'#43514f',[th,0,0],.12);B(m,[0,.75,-.6],[6.25,.12,4.15],'#707c70');}}
 for(let i=0;i<count;i++){let c=cast.find(x=>x.id===shot.cast[i])||CAST[0],chosen=ev.actor==='all'||ev.actor===c.id,pose=chosen?mode:['float','panic','fall','land','celebrate'].includes(mode)?mode:hasMonster&&sky?'panic':'react',exp=chosen?ev.expression:hasMonster?'scared':'neutral';let heading=mode==='press'&&i===hero?mix(0,Math.PI,ease(t/.45)):mode==='point'&&i===hero?-.25:sky?Math.sin(T*.35+i)*.18:((i%2)?-.16:.18);if(hasMonster&&sky&&wide)heading=i%2?2.65:-2.65;if(close&&i===hero&&mode!=='press')heading=0;let p=positions[i];if(p[1]<.8&&!sky&&!roomy)shadeGround(m,p[0],p[2],.45,.30,.244);model(m,c,p,heading,pose,exp,t,1);if(chosen&&i===hero)prop(m,ev,p,t,loc)}
 if(ev.actor==='Monster'&&ev.prop==='portal')portal(m,0,4,-3,t);
 if(!hasMonster&&mode==='monster')monster(m,[0,0,-5],T,1.2);
 let actor=positions[hero]||[0,0,0],progress=ease(dt/shot.duration),eye,target,fov=51;
 // Directing grammar: aerial establishing, lateral drive-by, shoulder, action insert, low-angle threat, reaction.
 if(pilot&&part===1&&index===0){eye=vec([30,27,42],[5.0,4.4,12],progress);target=vec([0,0,-5],[0,1.3,0],progress);fov=55;}
 else if(pilot&&part===1&&index===1){eye=vec([-5.4,2.4,5.1],[-2.7,2.12,3.8],progress);target=vec([-1.1,1.40,-.2],[actor[0],1.74,actor[2]],progress);fov=49}
 else if(mode==='press'){eye=vec([3.2,2.2,4.1],[1.7,1.65,2.7],ease(t/.95));target=[.08,.79,.25];fov=50}
 else if(hasMonster&&wide){eye=vec([-8,2.0,15],[3.9,1.8,10.5],progress);target=[0,5.75,-4];fov=58}
 else if(hasMonster&&close){eye=add(actor,vec([-2.1,1.75,3.7],[-.25,1.76,2.6],progress));target=add(actor,[0,1.55,0]);fov=46}
 else if(mode==='float'&&!sky||mode==='panic'){let y=actor[1];eye=vec([10,3+y,18],[-6,4+y,13],progress);target=[0,1+y,0];fov=62}
 else if(mode==='fall'||mode==='land'){eye=[mix(-6.4,4.4,progress),Math.max(2,actor[1]+3),10];target=[0,actor[1]+.8,1];fov=53}
 else if(close){let dir=index%2===0?-1:1;eye=add(actor,vec([dir*2.6,2.25,3.65],[dir*.40,1.90,2.35],progress));target=add(actor,[0,1.55,.05]);fov=46}
 else if(wide){let dir=index%2===0?-1:1;eye=vec([dir*18,13+baseY,25],[-dir*9,7+baseY,17],progress);target=[0,baseY+1,0];fov=56}
 else {let dir=index%2===0?1:-1;eye=vec([dir*6.2,3.6+baseY,8],[-dir*2.9,2.9+baseY,6.7],progress);target=[0,1.25+baseY,1.15];fov=50;}
 if(roomy&&wide){eye=vec([6,5,9],[2,3.6,7.2],progress);target=[0,1.3,0]}
 if(sky&&!hasMonster&&mode==='transform'){eye=vec([5,5,8],[2.8,4.1,5],progress);target=add(actor,[0,1.15,0])}
 if(hasMonster||loc==='lunchbox')night=.64;let fog=night?[.21,.29,.38]:sky?[.51,.70,.84]:[.55,.70,.80],vp=camera(eye,target,screen.width/screen.height,fov);
 let [key,data]=staticMesh(loc),dynamic=new Float32Array(m.data);
 if(software){softDraw(screen,[data,dynamic],vp,eye,fog,night)}
 else{g.viewport(0,0,screen.width,screen.height);g.clearColor(...fog,1);g.clear(g.COLOR_BUFFER_BIT|g.DEPTH_BUFFER_BIT);g.useProgram(prog);g.uniformMatrix4fv(g.getUniformLocation(prog,'uVP'),false,vp);g.uniform3fv(g.getUniformLocation(prog,'uEye'),eye);g.uniform3fv(g.getUniformLocation(prog,'uFog'),fog);g.uniform1f(g.getUniformLocation(prog,'night'),night);drawBuffer(data,staticBuf,key!==lastKey);lastKey=key;drawBuffer(dynamic,buf,true)}

 let ctx=canvas.getContext('2d');ctx.drawImage(screen,0,0);let w=canvas.width,h=canvas.height,grad=ctx.createRadialGradient(w/2,h*.45,w*.24,w/2,h*.47,h*.65);grad.addColorStop(0,'#00000000');grad.addColorStop(1,'#101a2b40');ctx.fillStyle=grad;ctx.fillRect(0,0,w,h);
 // Real sign text only when the sign's information is the narrative beat.
 if(ev.prop==='sign'&&close&&t>.1){ctx.save();ctx.font='700 '+w*.042+'px system-ui';ctx.textAlign='center';ctx.fillStyle='#191e26dd';let yy=h*.13;ctx.fillRect(w*.10,yy,w*.80,h*.09);ctx.fillStyle='#f3dfb2';ctx.fillText(part===2&&index>=8?'NOTHING IS DELETED':'REMOVE ONE PROBLEM',w/2,yy+h*.056);ctx.restore()}
 return true}
function caption(canvas,shot,dt,timing){let g=wordsForCaption(timing,shot,dt);if(!g)return;let ctx=canvas.getContext('2d'),w=canvas.width,h=canvas.height,sz=w*.065;ctx.save();ctx.font='900 '+sz+'px system-ui,sans-serif';let widths=g.words.map(x=>ctx.measureText(x).width),gap=sz*.24,total=widths.reduce((a,b)=>a+b,0)+gap*(widths.length-1);if(total>w*.90){sz*=w*.90/total;ctx.font='900 '+sz+'px system-ui,sans-serif';widths=g.words.map(x=>ctx.measureText(x).width);gap=sz*.24;total=widths.reduce((a,b)=>a+b,0)+gap*(widths.length-1)}let x=(w-total)/2,y=h*.77;ctx.lineJoin='round';ctx.lineWidth=sz*.18;ctx.strokeStyle='#20212cff';ctx.textBaseline='middle';for(let i=0;i<g.words.length;i++){ctx.strokeText(g.words[i],x,y);ctx.fillStyle=i===g.active?'#f4d47e':'#ffffff';ctx.fillText(g.words[i],x,y);x+=widths[i]+gap}ctx.restore()}
let failed=false;
function render(canvas,shot,dt,cast,part=1,index=0,opts={}){if(failed)return LegacyRenderer.render(canvas,shot,dt,cast,part,index,opts);try{if(!render3D(canvas,shot,dt,cast,part,index,opts))throw Error('WebGL not available');let prev=opts.previous,fade=shot.transition==='dissolve'?.28:0;if(prev&&dt<fade){if(!prevCanvas)prevCanvas=document.createElement('canvas');prevCanvas.width=canvas.width;prevCanvas.height=canvas.height;render3D(prevCanvas,prev,prev.duration-.03,cast,part,index-1,{globalTime:(opts.globalTime??dt)-dt});let ctx=canvas.getContext('2d');ctx.save();ctx.globalAlpha=1-ease(dt/fade);ctx.drawImage(prevCanvas,0,0);ctx.restore()}if(opts.captions!==false)caption(canvas,shot,dt,opts.timing)}catch(e){console.error('3D renderer unavailable:',e);failed=true;LegacyRenderer.render(canvas,shot,dt,cast,part,index,opts)}}
return{render,activeEvent,wordsForCaption,mode:()=>failed?'Legacy fallback':software?'Software 3D':'WebGL 3D'};
})();
