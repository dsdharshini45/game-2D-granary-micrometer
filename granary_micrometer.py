
#!/usr/bin/env python3
"""G0686 - Granary Micrometer"""
import http.server
import socketserver
import threading
import webbrowser

HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>Granary Micrometer</title>
<style>
:root{--bg:#080b1c;--card:#131a30;--line:#26304f;--txt:#e8ecf8;--mut:#8c97b5;--acc:#f5b942}
*{box-sizing:border-box;-webkit-tap-highlight-color:transparent}
body{margin:0;min-height:100vh;background:radial-gradient(circle at 50% -10%,#241a52,var(--bg) 60%);color:var(--txt);font-family:Inter,system-ui,Segoe UI,Roboto,sans-serif;display:flex;flex-direction:column;align-items:center;padding:12px;gap:10px;user-select:none}
header{width:100%;max-width:960px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:6px}
h1{font-size:clamp(16px,3vw,22px);margin:0;letter-spacing:.5px}h1 span{color:var(--acc)}
.tag{font-size:12px;color:var(--mut)}
#wrap{width:100%;max-width:960px;border:1px solid var(--line);border-radius:16px;overflow:hidden;box-shadow:0 12px 50px #000a,0 0 0 1px #f5b94212}
canvas{display:block;width:100%;height:auto;touch-action:none;cursor:pointer}
.bar{width:100%;max-width:960px;display:flex;flex-wrap:wrap;gap:8px;justify-content:center}
button{background:var(--card);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:10px 15px;font-size:14px;cursor:pointer;transition:.15s;touch-action:none}
button:hover{border-color:var(--acc)}button:active{transform:scale(.95)}
button.p{background:linear-gradient(#ffd479,#f5b942);color:#2a1d00;border-color:#f5b942;font-weight:700}
.help{max-width:960px;font-size:12.5px;color:var(--mut);text-align:center;line-height:1.7}
kbd{background:#1d2540;border:1px solid var(--line);border-radius:5px;padding:1px 6px;color:var(--txt)}
</style>
</head>
<body>
<header><h1>G0686 · <span>Granary Micrometer</span></h1><div class="tag">Space · Medium · Dial-driven</div></header>
<div id="wrap"><canvas id="c" width="1920" height="1080"></canvas></div>
<div class="bar">
<button id="bl">◀ Dial</button><button id="br">Dial ▶</button><button id="nx">Next Dial</button>
<button id="go" class="p">Play</button><button id="ps">Pause</button><button id="mu">Sound: On</button><button id="rs">Restart</button><button id="mn">Menu</button>
</div>
<div class="help">Select a micrometer (tap it / <kbd>1</kbd>-<kbd>5</kbd> / <kbd>Tab</kbd> / <kbd>↑</kbd><kbd>↓</kbd>), turn it with <kbd>←</kbd><kbd>→</kbd> or <kbd>A</kbd><kbd>D</kbd>, wheel or drag (<kbd>Shift</kbd> = fine).
Calibrate every bridge, press <kbd>Space</kbd> to release the marble, pass barriers only when the phase light matches, dodge the hoppers.
<kbd>P</kbd> pause · <kbd>M</kbd> sound · <kbd>R</kbd> restart · <kbd>Esc</kbd> menu</div>

<script>
const cv=document.getElementById('c'),ctx=cv.getContext('2d'),W=960,H=540,PY=358;
ctx.scale(2,2);
const COL=['#f87171','#fbbf24','#22d3ee'],PH=2.2,R=11;
const LV=[
{name:'Tutorial Room',tol:.3,exit:910,ys:[120,190,260],b:[{x:250,w:120,t:4.2},{x:560,w:120,t:6.4}],bar:[{x:440,c:0}],hop:[]},
{name:'Silo Steps',tol:.25,exit:910,ys:[120,175,230,285],b:[{x:190,w:110,t:3.4},{x:410,w:110,t:6.1},{x:630,w:110,t:4.8}],bar:[{x:340,c:0},{x:565,c:2}],hop:[]},
{name:'Auger Alley',tol:.2,exit:915,ys:[110,165,220,275],b:[{x:170,w:100,t:5.2},{x:390,w:100,t:2.8},{x:610,w:100,t:7.4}],bar:[{x:330,c:1},{x:550,c:2}],hop:[{x:440,cy:165,a:32,s:1.904,p:4.23},{x:660,cy:220,a:31,s:2.856,p:.43}]},
{name:'Phase Shift',tol:.15,exit:915,ys:[100,150,200,250,300],b:[{x:150,w:90,t:3.1},{x:330,w:90,t:6.7},{x:510,w:90,t:4.4},{x:690,w:90,t:8.2}],bar:[{x:285,c:2},{x:465,c:0},{x:645,c:1}],hop:[{x:375,cy:150,a:37,s:2.856,p:4.27},{x:735,cy:250,a:45,s:1.904,p:1.59}]},
{name:'Chute Cascade',tol:.12,exit:915,ys:[90,128,166,204,242,280],b:[{x:110,w:70,t:3.6},{x:255,w:70,t:7.1},{x:400,w:70,t:2.4},{x:545,w:70,t:8.5},{x:690,w:70,t:5.3}],bar:[{x:215,c:0},{x:360,c:1},{x:505,c:2},{x:650,c:0}],hop:[{x:290,cy:128,a:44,s:1.904,p:.47},{x:580,cy:204,a:34,s:1.904,p:3.78}]},
{name:'Grand Finale',tol:.1,exit:915,ys:[90,128,166,204,242,280],b:[{x:110,w:70,t:6.3},{x:255,w:70,t:2.9},{x:400,w:70,t:7.8},{x:545,w:70,t:4.1},{x:690,w:70,t:5.9}],bar:[{x:215,c:2},{x:360,c:0},{x:505,c:1},{x:650,c:2}],hop:[{x:145,cy:90,a:34,s:2.856,p:5.17},{x:435,cy:166,a:45,s:2.856,p:2.5},{x:725,cy:242,a:37,s:1.904,p:4.51}]}
];

let L=0,S,keys={},drag=null,last=performance.now(),clock=0,tm=0,menu=true,P=[],marbleTrail=[],AC=null,muted=false,warnT=0,shakeT=0,calibrationFlash=0,lastPhase=0,phasePulse=0,dialPulse=0;
try{muted=localStorage.getItem('granaryMuted')==='true';}catch(e){}
let save={unlocked:1,best:[]};
try{save=Object.assign(save,JSON.parse(localStorage.getItem('granaryV3')||'{}'));}catch(e){}
let dialSelections={};
try{dialSelections=JSON.parse(localStorage.getItem('granaryDialSelections')||'{}')||{};}catch(e){}

const store=()=>{try{localStorage.setItem('granaryV3',JSON.stringify(save));}catch(e){}};
const cl=(v,a,b)=>Math.max(a,Math.min(b,v));
const phase=()=>Math.floor(clock/PH)%3;
const stars=Array.from({length:110},()=>({x:Math.random()*W,y:Math.random()*PY,r:Math.random()*1.3+.3,p:Math.random()*6}));

function aud(){if(AC){if(AC.state==='suspended')AC.resume();return;}try{AC=new(window.AudioContext||window.webkitAudioContext)();}catch(e){AC=null;}}
function tone(f,d,ty,v,sl){if(!AC||muted)return;const o=AC.createOscillator(),g=AC.createGain(),n=AC.currentTime;o.type=ty||'square';o.frequency.setValueAtTime(f,n);if(sl)o.frequency.exponentialRampToValueAtTime(sl,n+d);g.gain.setValueAtTime(v||.08,n);g.gain.exponentialRampToValueAtTime(.001,n+d);o.connect(g);g.connect(AC.destination);o.start();o.stop(n+d);}
const seq=(fs,d,ty,v,gap)=>fs.forEach((f,i)=>setTimeout(()=>tone(f,d,ty,v),i*gap));
const SFX={tick:()=>tone(1500,.025,'square',.025),chime:()=>seq([660,880,1320],.14,'triangle',.08,70),buzz:()=>tone(110,.2,'sawtooth',.06),go:()=>tone(200,.3,'triangle',.07,500),fall:()=>tone(500,.6,'sine',.1,70),warn:()=>tone(900,.07,'square',.035),win:()=>seq([392,523,659,784,1047],.22,'triangle',.1,120),lose:()=>tone(260,.6,'sawtooth',.09,70)};

const ok=i=>Math.abs(S.v[i]-S.d.b[i].t)<=S.d.tol;

function spark(x,y,c,n,g){for(let i=0;i<n;i++){const a=Math.random()*6.28,s=40+Math.random()*130;P.push({x,y,vx:Math.cos(a)*s,vy:Math.sin(a)*s-40,l:.8,m:.8,c,g:g||260,r:2.2});}}

function load(i){
 L=i;marbleTrail=[];const d=LV[i];
 S={d,v:d.b.map(b=>cl(b.t+(Math.random()<.5?-1:1)*(1.8+Math.random()*2),.5,9.5)),sel:0,m:{x:50,y:d.ys[0],vy:0,fall:false,rot:0,hide:false},state:'ready',msg:'',t:0,endT:0,tick:0,dust:0,okp:[],buzzed:false,prev:'ready',autoPaused:false,newBest:false};
 S.sel=cl(Number.isInteger(dialSelections[i])?dialSelections[i]:0,0,d.b.length-1);
 S.okp=d.b.map((_,k)=>ok(k));
 dialPulse=.25;
}

function turn(dv){if(S.state!=='ready'&&S.state!=='roll')return;const o=S.v[S.sel];S.v[S.sel]=cl(o+dv,0,10);S.tick+=Math.abs(S.v[S.sel]-o);if(S.tick>=.1){S.tick=0;SFX.tick();}}
function startLevel(i){load(i);menu=false;}
function release(){if(menu)return;if(S.state==='ready'){S.state='roll';SFX.go();}else if(S.state==='won'&&S.endT>.6){L+1<LV.length?load(L+1):(menu=true);}else if(S.state==='lost'&&S.endT>.5)load(L);}
function pause(){if(menu)return;if(S.state==='roll'||S.state==='ready'){S.prev=S.state;S.state='pause';S.autoPaused=false;}else if(S.state==='pause'){S.state=S.prev;S.autoPaused=false;}}
function lose(t,crush){S.state='lost';S.msg=t;S.endT=0;SFX.lose();if(crush){shakeT=.32;S.m.hide=true;spark(S.m.x,S.m.y,'248,113,113',22);}else{S.m.fall=true;SFX.fall();}}

function update(dt){
 tm+=dt;shakeT=Math.max(0,shakeT-dt);calibrationFlash=Math.max(0,calibrationFlash-dt);phasePulse=Math.max(0,phasePulse-dt);dialPulse=Math.max(0,dialPulse-dt);
 P.forEach(p=>{p.x+=p.vx*dt;p.y+=p.vy*dt;p.vy+=(p.g||0)*dt;p.l-=dt;});P=P.filter(p=>p.l>0);
 marbleTrail.forEach(t=>t.life-=dt);marbleTrail=marbleTrail.filter(t=>t.life>0);
 if(menu||S.state==='pause')return;
 clock+=dt;
 const currentPhase=phase();if(currentPhase!==lastPhase){lastPhase=currentPhase;phasePulse=.35;}
 const d=S.d,m=S.m;
 if(S.state==='ready'||S.state==='roll'){
  const f=(keys.Shift?.3:1.6)*dt;
  if(keys.ArrowLeft||keys.a)turn(-f);
  if(keys.ArrowRight||keys.d)turn(f);
  d.b.forEach((b,i)=>{const o=ok(i);if(o&&!S.okp[i]){SFX.chime();calibrationFlash=.22;spark(b.x+b.w/2,d.ys[i]+R+4,'110,231,183',14);}S.okp[i]=o;});
 }
 if(S.state==='lost'||S.state==='won')S.endT+=dt;
 if(m.fall){m.vy+=900*dt;m.y+=m.vy*dt;return;}
 if(S.state==='won'||S.state==='lost')return;
 let k=0;d.b.forEach(b=>{if(m.x>b.x+b.w)k++;});
 m.y+=(d.ys[k]-m.y)*Math.min(1,dt*10);
 if(S.state!=='roll')return;
 S.t+=dt;let blocked=false;
 d.bar.forEach(b=>{if(m.x<b.x&&m.x+R>=b.x-6&&phase()!==b.c)blocked=true;});
 if(blocked){if(!S.buzzed){SFX.buzz();S.buzzed=true;}}
 else{
  S.buzzed=false;m.x+=95*dt;m.rot+=95*dt/R;
  marbleTrail.push({x:m.x,y:m.y,life:.32,maxLife:.32});
  if(marbleTrail.length>22)marbleTrail.shift();
  S.dust-=dt;
  if(S.dust<=0){S.dust=.06;P.push({x:m.x-R,y:m.y+R-2,vx:-20-Math.random()*20,vy:-10-Math.random()*15,l:.45,m:.45,c:'210,200,170',r:2.2});}
 }
 d.b.forEach((b,i)=>{if(m.x>b.x+8&&m.x<b.x+b.w&&!ok(i))lose('Marble dropped into the gap - bridge not calibrated!');});
 if(S.state!=='roll')return;
 warnT-=dt;
 d.hop.forEach(h=>{const hy=h.cy+Math.sin(clock*h.s+h.p)*h.a,dist=Math.hypot(m.x-h.x,m.y-hy);if(dist<R+17&&S.state==='roll')lose('Crushed by a clogged auger hopper!',true);else if(dist<75&&warnT<=0){SFX.warn();warnT=.35;}});
 if(S.state==='roll'&&m.x>=d.exit){
  S.state='won';S.endT=0;S.msg='Level cleared!';SFX.win();spark(m.x,m.y,'251,191,36',40,200);spark(m.x,m.y,'94,234,212',30,200);
  if(!save.best[L]||S.t<save.best[L]){save.best[L]=S.t;S.newBest=true;}
  save.unlocked=Math.max(save.unlocked,Math.min(L+2,LV.length));store();
 }
}

function rr(x,y,w,h,r){ctx.beginPath();ctx.roundRect(x,y,w,h,r);}
const glow=(c,b)=>{ctx.shadowColor=c;ctx.shadowBlur=b;};
const noGlow=()=>{ctx.shadowBlur=0;};

function drawBg(){
 const g=ctx.createLinearGradient(0,0,0,H);g.addColorStop(0,'#0a0e2a');g.addColorStop(.55,'#1b1442');g.addColorStop(1,'#0c1226');ctx.fillStyle=g;ctx.fillRect(0,0,W,H);
 stars.forEach(s=>{ctx.globalAlpha=.35+.35*Math.sin(tm+s.p);ctx.fillStyle='#fff';ctx.beginPath();ctx.arc(s.x,s.y,s.r,0,7);ctx.fill();});
 const pg=ctx.createRadialGradient(835,75,5,850,90,60);pg.addColorStop(0,'#fcd34d');pg.addColorStop(1,'#92400e');ctx.globalAlpha=.5;ctx.fillStyle=pg;ctx.beginPath();ctx.arc(850,86,46,0,7);ctx.fill();
 for(let i=0;i<7;i++){const x=40+i*140,sg=ctx.createLinearGradient(x,0,x+60,0);sg.addColorStop(0,'#1a2244');sg.addColorStop(.5,'#2f3c70');sg.addColorStop(1,'#1a2244');ctx.globalAlpha=.5;ctx.fillStyle=sg;rr(x,60+(i%3)*14,60,PY-60,8);ctx.fill();ctx.fillStyle='#0a1030';for(let y=96;y<PY;y+=46)ctx.fillRect(x,y,60,3);}
 ctx.globalAlpha=1;
}

function drawTrack(){
 const d=S.d,n=d.b.length;
 for(let k=0;k<=n;k++){
  const x0=k?d.b[k-1].x+d.b[k-1].w:30,x1=k<n?d.b[k].x:930,y=d.ys[k]+R;
  ctx.fillStyle='#0a1030aa';ctx.fillRect(x0+8,y+16,6,PY-y-16);ctx.fillRect(x1-14,y+16,6,PY-y-16);
  const g=ctx.createLinearGradient(0,y,0,y+16);g.addColorStop(0,'#9fb2e4');g.addColorStop(.25,'#5b6b99');g.addColorStop(1,'#2b3555');ctx.fillStyle=g;rr(x0,y,x1-x0,16,4);ctx.fill();
  ctx.fillStyle='#e2e8f055';for(let x=x0+10;x<x1-6;x+=24){ctx.beginPath();ctx.arc(x,y+10,1.5,0,7);ctx.fill();}
 }
 glow('#34d399',18);ctx.fillStyle='#34d399';rr(d.exit,d.ys[n]-34,12,48,5);ctx.fill();noGlow();
 d.b.forEach((b,i)=>{
  const y=d.ys[i]+R,good=ok(i),pl=Math.min(b.w*S.v[i]/b.t,b.w*1.15,b.w);
  const pit=ctx.createLinearGradient(0,y,0,y+90);pit.addColorStop(0,'#000c');pit.addColorStop(1,'#0000');ctx.fillStyle=pit;ctx.fillRect(b.x,y,b.w,90);
  ctx.fillStyle='#fbbf2477';for(let x=b.x+2;x<b.x+b.w;x+=14)ctx.fillRect(x,y+20,7,3);
  if(good)glow('#34d399',16);
  const pg=ctx.createLinearGradient(0,y,0,y+9);
  if(good){pg.addColorStop(0,'#86efac');pg.addColorStop(1,'#059669');}else{pg.addColorStop(0,'#cbd5e1');pg.addColorStop(1,'#64748b');}
  ctx.fillStyle=pg;rr(b.x,y,pl,9,3);ctx.fill();noGlow();
  ctx.fillStyle=good?'#d1fae5':'#f87171';ctx.fillRect(b.x+pl-3,y-2,3,13);
  ctx.fillStyle='#ffffff55';for(let x=b.x+8;x<b.x+pl-4;x+=16){ctx.beginPath();ctx.arc(x,y+4.5,1.2,0,7);ctx.fill();}
  ctx.fillStyle='#8c97b5';ctx.font='600 11px system-ui';ctx.textAlign='center';ctx.fillText('B'+(i+1),b.x+b.w/2,y+40);
 });
 d.bar.forEach(b=>{
  const k=d.b.filter(x=>x.x<b.x).length,y0=d.ys[k]-40,y1=d.ys[k]+R,open=phase()===b.c,c=COL[b.c];
  ctx.fillStyle='#64748b';rr(b.x-7,y0-6,14,8,2);ctx.fill();rr(b.x-7,y1-2,14,8,2);ctx.fill();
  if(open){ctx.strokeStyle=c+'66';ctx.setLineDash([3,6]);ctx.lineWidth=2;}else{glow(c,18);ctx.strokeStyle=c;ctx.lineWidth=4;}
  ctx.beginPath();ctx.moveTo(b.x,y0);ctx.lineTo(b.x,y1);ctx.stroke();ctx.setLineDash([]);noGlow();
 });
}

function hopper(x,y,near){
 ctx.save();ctx.translate(x,y);
 const trap=()=>{ctx.beginPath();ctx.moveTo(-19,-17);ctx.lineTo(19,-17);ctx.lineTo(8,17);ctx.lineTo(-8,17);ctx.closePath();};
 if(near)glow('#ef4444',20);
 const g=ctx.createLinearGradient(-19,0,19,0);g.addColorStop(0,'#78350f');g.addColorStop(.5,'#e08a1e');g.addColorStop(1,'#78350f');
 ctx.fillStyle=g;trap();ctx.fill();noGlow();ctx.save();trap();ctx.clip();ctx.strokeStyle='#fde68a99';ctx.lineWidth=1.6;
 for(let k=-3;k<5;k++){const o=(tm*18)%12+k*12;ctx.beginPath();ctx.moveTo(-22+o,-19);ctx.lineTo(-8+o,19);ctx.stroke();}
 ctx.restore();ctx.strokeStyle='#fbbf24';ctx.lineWidth=2;trap();ctx.stroke();ctx.fillStyle='#9ca3af';ctx.beginPath();ctx.arc(-6,-18,6,0,7);ctx.arc(5,-19,5,0,7);ctx.fill();
 if(near){ctx.fillStyle='#fecaca';ctx.font='800 14px system-ui';ctx.textAlign='center';ctx.fillText('!',0,-28);}ctx.restore();
}

function drawMarbleTrail(){
 const trailColor=COL[phase()];
 marbleTrail.forEach(t=>{const a=Math.max(0,t.life/t.maxLife);ctx.globalAlpha=a*.55;glow(trailColor,8*a);ctx.fillStyle=trailColor;ctx.beginPath();ctx.arc(t.x,t.y,2.5+3*a,0,7);ctx.fill();});
 ctx.globalAlpha=1;noGlow();
}

function marble(m){
 if(m.hide)return;
 ctx.fillStyle='#0007';ctx.beginPath();ctx.ellipse(m.x,m.y+R+2,R*.9,3,0,0,7);ctx.fill();
 ctx.save();ctx.translate(m.x,m.y);glow('#5eead4',14);
 const g=ctx.createRadialGradient(-3,-4,1,0,0,R);g.addColorStop(0,'#ecfeff');g.addColorStop(.5,'#2dd4bf');g.addColorStop(1,'#0f766e');
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(0,0,R,0,7);ctx.fill();noGlow();
 ctx.rotate(m.rot);ctx.strokeStyle='#ffffff99';ctx.lineWidth=2;ctx.beginPath();ctx.arc(0,0,R-3,.3,1.6);ctx.stroke();ctx.restore();
}

function panels(){
 const d=S.d,n=d.b.length,pw=(W-40-(n-1)*10)/n;
 const bg=ctx.createLinearGradient(0,PY-6,0,H);bg.addColorStop(0,'#11172e');bg.addColorStop(1,'#080c1b');ctx.fillStyle=bg;ctx.fillRect(0,PY-6,W,H);ctx.fillStyle='#2b3555';ctx.fillRect(0,PY-6,W,2);
 d.b.forEach((b,i)=>{
  const x=20+i*(pw+10),y=PY+4,sel=i===S.sel,good=ok(i),cx=x+pw/2,cy=y+86,r=Math.min(46,pw/2-14);
  const cg=ctx.createLinearGradient(0,y,0,y+168);cg.addColorStop(0,'#1b2344');cg.addColorStop(1,'#10162b');ctx.fillStyle=cg;rr(x,y,pw,168,14);ctx.fill();
  if(sel){
   const pulse=1+Math.sin((.25-dialPulse)/.25*Math.PI)*.35;
   glow('#f5b942',14+12*pulse);
   ctx.strokeStyle='#f5b942';
   ctx.lineWidth=2.5+1.2*pulse;
  }else{
   ctx.strokeStyle=good?'#34d399':'#2b3555';
   ctx.lineWidth=1.5;
  }
  ctx.stroke();noGlow();
  ctx.textAlign='left';ctx.fillStyle='#8c97b5';ctx.font='600 11px system-ui';ctx.fillText('DIAL '+(i+1),x+12,y+20);
  ctx.textAlign='right';ctx.fillText('TARGET '+b.t.toFixed(2),x+pw-30,y+20);
  glow(good?'#34d399':'#ef4444',8);ctx.fillStyle=good?'#34d399':'#ef4444';ctx.beginPath();ctx.arc(x+pw-16,y+16,5,0,7);ctx.fill();noGlow();
  const br=ctx.createRadialGradient(cx-8,cy-8,4,cx,cy,r+6);br.addColorStop(0,'#fde68a');br.addColorStop(.6,'#b8862b');br.addColorStop(1,'#5c3d0e');
  ctx.fillStyle=br;ctx.beginPath();ctx.arc(cx,cy,r+6,0,7);ctx.fill();
  ctx.fillStyle='#0d1226';ctx.beginPath();ctx.arc(cx,cy,r,0,7);ctx.fill();
  ctx.save();ctx.translate(cx,cy);ctx.rotate(-S.v[i]*Math.PI/5);
  for(let t=0;t<50;t++){ctx.rotate(Math.PI/25);const big=(t+1)%5===0;ctx.fillStyle=big?'#fde68a':'#7b88aa';ctx.fillRect(-1,-r+2,big?2:1,big?9:5);}
  ctx.restore();
  ctx.fillStyle='#ef4444';ctx.beginPath();ctx.moveTo(cx,cy-r-8);ctx.lineTo(cx-6,cy-r-18);ctx.lineTo(cx+6,cy-r-18);ctx.closePath();ctx.fill();
  ctx.textAlign='center';ctx.fillStyle=good?'#6ee7b7':'#f1f5f9';ctx.font='700 '+Math.round(r*.42)+'px ui-monospace,monospace';ctx.fillText(S.v[i].toFixed(2),cx,cy+r*.15);
  const gx=x+12,gy=y+143,gw=pw-24,gh=5,targetX=gx+gw*b.t/10,currentX=gx+gw*S.v[i]/10,tolW=gw*d.tol/10;
  ctx.fillStyle='#26304f';rr(gx,gy,gw,gh,3);ctx.fill();
  ctx.fillStyle='#34d39966';rr(Math.max(gx,targetX-tolW),gy,Math.max(2,Math.min(gx+gw,targetX+tolW)-Math.max(gx,targetX-tolW)),gh,3);ctx.fill();
  ctx.fillStyle='#e2e8f0';ctx.fillRect(targetX-1,gy-3,2,gh+6);
  ctx.fillStyle=good?'#34d399':'#f87171';ctx.beginPath();ctx.arc(currentX,gy+gh/2,4,0,7);ctx.fill();
  ctx.font='600 11px system-ui';ctx.fillStyle=good?'#34d399':'#f87171';ctx.fillText(good?'CALIBRATED':'OFF BY '+Math.abs(S.v[i]-b.t).toFixed(2),cx,y+162);
 });
}

function hud(){
 const d=S.d,calibrated=d.b.filter((b,i)=>ok(i)).length,progress=calibrated/d.b.length;
 ctx.fillStyle='#0a1024cc';rr(10,8,W-20,96,10);ctx.fill();
 ctx.textAlign='left';ctx.fillStyle='#f1f5f9';ctx.font='700 15px system-ui';ctx.fillText('LEVEL '+(L+1)+'/'+LV.length+'  -  '+d.name,24,32);
 for(let i=0;i<3;i++){
  const on=phase()===i,pulse=on&&phasePulse>0?Math.sin((.35-phasePulse)/.35*Math.PI)*3:0;
  if(on)glow(COL[i],14+pulse*3);
  ctx.globalAlpha=on?1:.25;ctx.fillStyle=COL[i];ctx.beginPath();ctx.arc(W/2-34+i*34,27,9+pulse,0,7);ctx.fill();noGlow();
 }
 ctx.globalAlpha=1;ctx.textAlign='right';ctx.font='600 13px system-ui';ctx.fillStyle='#8c97b5';ctx.fillText('TIME '+S.t.toFixed(1)+'s   BEST '+(save.best[L]?save.best[L].toFixed(1)+'s':'-'),W-24,32);
 ctx.fillStyle='#26304f';rr(24,44,180,8,4);ctx.fill();ctx.fillStyle=progress===1?'#34d399':'#f5b942';rr(24,44,180*progress,8,4);ctx.fill();
 ctx.textAlign='left';ctx.font='600 11px system-ui';ctx.fillStyle='#cbd5e1';ctx.fillText('BRIDGES '+calibrated+'/'+d.b.length,214,52);
 const selected=S.sel,target=d.b[selected].t,error=Math.abs(S.v[selected]-target),dialGood=ok(selected),low=Math.max(0,target-d.tol),high=Math.min(10,target+d.tol);
 ctx.textAlign='left';ctx.font='600 11px system-ui';ctx.fillStyle=dialGood?'#6ee7b7':'#fbbf24';
 ctx.fillText('SELECTED DIAL '+(selected+1)+'  VALUE '+S.v[selected].toFixed(2)+'  TARGET '+target.toFixed(2)+'  ERROR '+error.toFixed(2),24,70);
 ctx.fillStyle='#cbd5e1';ctx.fillText('ACCEPTABLE RANGE '+low.toFixed(2)+' - '+high.toFixed(2)+'  |  TOLERANCE +/- '+d.tol.toFixed(2),24,86);
 if(S.state==='roll'){
  const distance=Math.max(0,d.exit-S.m.x);
  ctx.textAlign='right';ctx.font='700 13px system-ui';ctx.fillStyle='#5eead4';
  ctx.fillText('DISTANCE TO EXIT: '+distance.toFixed(0)+' units',W-24,70);
 }else if(S.state==='won'){
  ctx.textAlign='right';ctx.font='800 14px system-ui';ctx.fillStyle='#34d399';
  ctx.fillText('EXIT REACHED!',W-24,70);
 }
 if(S.state==='ready'){ctx.textAlign='center';ctx.fillStyle='#f5b942';ctx.font='600 13px system-ui';ctx.fillText('Calibrate every bridge, then press SPACE to release the marble',W/2,116);}
}

function banner(a,col,title,l1,l2){
 ctx.fillStyle='rgba(0,0,0,'+.7*a+')';ctx.fillRect(0,0,W,H);ctx.globalAlpha=a;ctx.textAlign='center';ctx.fillStyle=col;ctx.font='800 34px system-ui';ctx.fillText(title,W/2,215);
 ctx.fillStyle='#e8ecf8';ctx.font='16px system-ui';ctx.fillText(l1,W/2,252);ctx.fillStyle='#8c97b5';ctx.font='13px system-ui';ctx.fillText(l2,W/2,284);ctx.globalAlpha=1;
}

const CARDS=LV.map((_,i)=>({x:45+(i%3)*295,y:175+Math.floor(i/3)*150,w:275,h:130}));

function drawMenu(){
 ctx.fillStyle='#000a';ctx.fillRect(0,0,W,H);ctx.textAlign='center';glow('#f5b942',24);ctx.fillStyle='#f5b942';ctx.font='800 44px system-ui';ctx.fillText('GRANARY MICROMETER',W/2,95);noGlow();
 ctx.fillStyle='#8c97b5';ctx.font='15px system-ui';ctx.fillText('Dial the screw-thimbles, calibrate the bridges, roll the marbles home',W/2,128);
 CARDS.forEach((c,i)=>{
  const lock=i>=save.unlocked,cc=COL[i%3];ctx.fillStyle='#121a33';rr(c.x,c.y,c.w,c.h,14);ctx.fill();ctx.strokeStyle=lock?'#2b3555':cc;ctx.lineWidth=2;ctx.stroke();
  ctx.fillStyle=lock?'#64748b':cc;ctx.font='700 13px system-ui';ctx.fillText('LEVEL '+(i+1),c.x+c.w/2,c.y+28);
  ctx.fillStyle=lock?'#64748b':'#e8ecf8';ctx.font='700 18px system-ui';ctx.fillText(LV[i].name,c.x+c.w/2,c.y+56);
  ctx.fillStyle='#8c97b5';ctx.font='12px system-ui';ctx.fillText(LV[i].b.length+' bridges - '+LV[i].hop.length+' hoppers - tol '+LV[i].tol.toFixed(2),c.x+c.w/2,c.y+82);
  ctx.fillText(lock?'LOCKED - clear the previous level':'Best '+(save.best[i]?save.best[i].toFixed(1)+'s':'-')+'  -  tap to play',c.x+c.w/2,c.y+108);
 });
 const completed=LV.reduce((count,_,i)=>count+(save.best[i]?1:0),0);
 const campaignProgress=completed/LV.length;
 ctx.textAlign='center';ctx.font='700 12px system-ui';ctx.fillStyle='#cbd5e1';
 ctx.fillText('CAMPAIGN COMPLETED  '+completed+'/'+LV.length+' LEVELS',W/2,469);
 ctx.fillStyle='#26304f';rr(W/2-150,478,300,7,4);ctx.fill();
 if(campaignProgress>0){ctx.fillStyle='#34d399';rr(W/2-150,478,300*campaignProgress,7,4);ctx.fill();}
 ctx.fillStyle='#8c97b5';ctx.font='13px system-ui';ctx.fillText('Enter = continue  -  P pause  -  M sound  -  Esc menu',W/2,510);
}

function draw(){
 ctx.save();
 if(shakeT>0){const strength=shakeT*18;ctx.translate((Math.random()-.5)*strength,(Math.random()-.5)*strength);}
 drawBg();
 if(menu){drawMenu();ctx.restore();return;}
 const d=S.d;drawTrack();
 d.hop.forEach(h=>{const hy=h.cy+Math.sin(clock*h.s+h.p)*h.a;hopper(h.x,hy,S.state==='roll'&&Math.hypot(S.m.x-h.x,S.m.y-hy)<75);});
 drawMarbleTrail();marble(S.m);
 P.forEach(p=>{ctx.fillStyle='rgba('+p.c+','+(p.l/p.m)+')';ctx.beginPath();ctx.arc(p.x,p.y,p.r||2.5,0,7);ctx.fill();});
 panels();hud();
 if(calibrationFlash>0){ctx.save();ctx.globalAlpha=(calibrationFlash/.22)*.12;ctx.fillStyle='#34d399';ctx.fillRect(0,0,W,H);ctx.restore();}
 if(S.state==='won')banner(Math.min(1,S.endT/.6),'#34d399','LEVEL CLEARED','Time '+S.t.toFixed(1)+'s'+(S.newBest?'  -  NEW BEST!':''),L+1<LV.length?'Press Space for the next level':'All levels done - press Space for the menu');
 else if(S.state==='lost'&&S.endT>.5)banner(Math.min(1,(S.endT-.5)/.5),'#f87171','MARBLE LOST',S.msg,'Press Space or R to retry');
 else if(S.state==='pause')banner(1,'#f5b942','PAUSED',S.autoPaused?'Game paused because this tab became inactive':'Press P or tap to resume',S.autoPaused?'Press P or tap to continue':'');
 ctx.restore();
}

function loop(n){const dt=Math.min(.05,(n-last)/1000);last=n;update(dt);draw();document.getElementById('go').textContent=menu?'Play':S.state==='won'?'Next':S.state==='lost'?'Retry':'Release Marble';requestAnimationFrame(loop);}

const pos=e=>{const r=cv.getBoundingClientRect();return{x:(e.clientX-r.left)*W/r.width,y:(e.clientY-r.top)*H/r.height};};

function selectDial(index){
 const n=S.d.b.length;
 S.sel=((index%n)+n)%n;
 dialSelections[L]=S.sel;
 dialPulse=.25;
 try{localStorage.setItem('granaryDialSelections',JSON.stringify(dialSelections));}catch(e){}
}

function pick(p){
 const n=S.d.b.length,pw=(W-40-(n-1)*10)/n,i=Math.floor((p.x-20)/(pw+10));
 if(i>=0&&i<n)selectDial(i);
}

function act(){aud();if(menu)startLevel(Math.min(save.unlocked,LV.length)-1);else release();}

cv.addEventListener('pointerdown',e=>{
 aud();const p=pos(e);
 if(menu){CARDS.forEach((c,i)=>{if(i<save.unlocked&&p.x>c.x&&p.x<c.x+c.w&&p.y>c.y&&p.y<c.y+c.h)startLevel(i);});return;}
 if(S.state==='pause'){pause();return;}
 if(p.y>=PY){pick(p);drag=p.x;cv.setPointerCapture(e.pointerId);}else if(S.state!=='roll')release();
});
cv.addEventListener('pointermove',e=>{if(drag===null)return;const p=pos(e);turn((p.x-drag)/(keys.Shift?160:40));drag=p.x;});
cv.addEventListener('pointerup',()=>drag=null);
cv.addEventListener('pointercancel',()=>drag=null);
cv.addEventListener('lostpointercapture',()=>drag=null);
addEventListener('blur',()=>{drag=null;keys={};});

document.addEventListener('visibilitychange',()=>{
 if(document.hidden&&!menu&&(S.state==='ready'||S.state==='roll')){S.prev=S.state;S.state='pause';S.autoPaused=true;drag=null;keys={};}
});

cv.addEventListener('wheel',e=>{if(menu)return;e.preventDefault();turn(e.deltaY<0?.05:-.05);},{passive:false});

const K=e=>e.key.length>1?e.key:e.key.toLowerCase();
addEventListener('keydown',e=>{
 const k=K(e);keys[k]=true;aud();
 if(k==='Enter'){act();return;}
 if(menu)return;
 const n=S.d.b.length;
 if(k===' '){e.preventDefault();release();}
 else if(k==='r')load(L);
 else if(k==='p')pause();
 else if(k==='m')mute();
 else if(k==='Escape')menu=true;
 else if(k==='Tab'){e.preventDefault();selectDial(S.sel+1);}
 else if(k==='ArrowUp')selectDial(S.sel-1);
 else if(k==='ArrowDown')selectDial(S.sel+1);
 else if(+k>=1&&+k<=n)selectDial(+k-1);
 if(k.startsWith('Arrow'))e.preventDefault();
});
addEventListener('keyup',e=>delete keys[K(e)]);

function mute(){muted=!muted;try{localStorage.setItem('granaryMuted',String(muted));}catch(e){}document.getElementById('mu').textContent='Sound: '+(muted?'Off':'On');}

const hold=(id,dir)=>{
 const b=document.getElementById(id);let iv;
 const st=e=>{e.preventDefault();aud();if(!menu){turn(dir*.1);iv=setInterval(()=>turn(dir*.06),50);}};
 const en=()=>clearInterval(iv);
 b.addEventListener('pointerdown',st);
 ['pointerup','pointerleave','pointercancel'].forEach(t=>b.addEventListener(t,en));
};
hold('bl',-1);hold('br',1);

document.getElementById('nx').onclick=()=>{if(!menu)selectDial(S.sel+1);};
document.getElementById('go').onclick=act;
document.getElementById('ps').onclick=pause;
document.getElementById('mu').onclick=mute;
document.getElementById('mu').textContent='Sound: '+(muted?'Off':'On');
document.getElementById('rs').onclick=()=>{if(!menu)load(L);};
document.getElementById('mn').onclick=()=>{menu=true;};

load(0);lastPhase=phase();requestAnimationFrame(loop);
</script>
</body>
</html>"""


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        data = HTML.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


def main():
    socketserver.TCPServer.allow_reuse_address = True
    for port in range(8686, 8700):
        try:
            server = socketserver.ThreadingTCPServer(("127.0.0.1", port), Handler)
            break
        except OSError:
            continue
    else:
        raise SystemExit("No free port found.")

    url = f"http://127.0.0.1:{port}"
    print(f"Granary Micrometer running at {url} (Ctrl+C to quit)")
    threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nBye!")


if __name__ == "__main__":
    main()
