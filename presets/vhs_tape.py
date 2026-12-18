from presets._stage import preset, FLOW

PRESET = preset("vhs-tape", "vhs-tape", "artistic", 670, {
    "tint": ("Tape tint", ["blue", "warm", "green", "mono"]),
    "hud": ("Camcorder text", ["rec", "play", "karaoke"]),
    "glitch": ("Glitch level", ["low", "medium", "high"]),
}, FLOW + r"""
const TN={blue:['#0a1a5c','#1a3a9c','#a8c8ff'],warm:['#3a1408','#8a3a14','#ffd2a0'],green:['#02200f','#0c5a2a','#a8ffc0'],mono:['#0a0a0c','#33333a','#e8e8ee']}[choose('tint',['blue','warm','green','mono'],51)];
const HUD=choose('hud',['rec','play','karaoke'],52), GL={low:.5,medium:1,high:1.7}[choose('glitch',['low','medium','high'],53)];
const FONT=fontOf("'DejaVu Sans Mono','Courier New',monospace");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?148:132)*U,FONT,W*.84,TALL?4:3)));
const MM="JAN FEB MAR APR MAY JUN JUL AUG SEP OCT NOV DEC".split(' ')[Math.floor(R(61)*12)], YY=1986+Math.floor(R(62)*12), DD=1+Math.floor(R(63)*28);
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), k=Math.max(0,lastAt(WORDS,t)), age=WORDS[k]?t-WORDS[k].s:9;
  grad(c,TN[0],TN[1]);
  for(let i=0;i<4;i++) glow(c,W*(.25+.5*R(i)),mod(R(i+1)*H+t*40*U,H),340*U,'255,255,255',.05);
  const jx=age>=0&&age<.18?(R(Math.floor(t*60))-.5)*26*U*GL:0;
  c.save(); c.translate(jx,0);
  const col=['#ff2b4a','#2bf0ff'];
  lines(c,LAY,t,W/2-6*U*GL,H*(.5+POSY),FONT,col[0],{impact:false,plain:true,edge:null});
  c.globalCompositeOperation='lighter';
  lines(c,LAY,t,W/2+6*U*GL,H*(.5+POSY),FONT,col[1],{impact:false,plain:true,edge:null}); c.globalCompositeOperation='source-over';
  lines(c,LAY,t,W/2,H*(.5+POSY),FONT,(w,on)=>on>.3?'#fff36a':'#ffffff',{spark:TN[2],from:2.4});
  c.restore();
  const bandY=mod(t*140*U,H*1.3)-H*.15; c.fillStyle='rgba(255,255,255,.1)'; c.fillRect(0,bandY,W,60*U*GL);
  for(let i=0;i<4*GL;i++){ const y=R(Math.floor(t*12)+i*13)*H, h=(6+30*R(i+Math.floor(t*12)))*U; c.drawImage(c.canvas,0,y,W,h,(R(i+Math.floor(t*9))-.5)*70*U*GL,y,W,h); }
  c.fillStyle='rgba(0,0,0,.18)'; for(let y=0;y<H;y+=6*U) c.fillRect(0,y,W,2*U);
  for(let i=0;i<120*GL;i++){ c.fillStyle=`rgba(255,255,255,${.1+.25*R(i+Math.floor(t*30))})`; c.fillRect(R(i+Math.floor(t*30)*3)*W,R(i*3+Math.floor(t*30))*H,(2+6*R(i))*U,2*U); }
  const hf=44*U; c.textBaseline='middle';
  if(HUD==='rec'){ if(Math.floor(t*1.6)%2){ c.fillStyle='#ff2b2b'; c.beginPath(); c.arc(W*.1,H*.07,16*U,0,TAU); c.fill(); } txt(c,'REC',W*.17,H*.07,hf,FONT,'#ffffff','left'); }
  else if(HUD==='play'){ txt(c,'▶ PLAY',W*.07,H*.07,hf,FONT,'#ffffff','left'); }
  else { txt(c,'♪ KARAOKE',W*.07,H*.07,hf,FONT,'#ffffff','left'); }
  const sec=Math.floor(t), ts=`${String(Math.floor(sec/60)).padStart(2,'0')}:${String(sec%60).padStart(2,'0')}`;
  txt(c,ts,W*.93,H*.07,hf,FONT,'#ffffff','right'); txt(c,`${MM} ${String(DD).padStart(2,'0')} ${YY}`,W*.07,H*.94,hf,FONT,'#ffd24a','left');
  stroke(c,[[W*.04,H*.04],[W*.04,H*.1]],4*U,'#fff'); stroke(c,[[W*.04,H*.04],[W*.1,H*.04]],4*U,'#fff'); stroke(c,[[W*.96,H*.96],[W*.96,H*.9]],4*U,'#fff'); stroke(c,[[W*.96,H*.96],[W*.9,H*.96]],4*U,'#fff');
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.5,W*.25,H*.5).map((q,i)=>[q[0]+(R(i+Math.floor(t*20))-.5)*16*U*GL,q[1]]); stroke(c,pts,14*U,'#ff2b4a'); stroke(c,pts.map(q=>[q[0]+8*U,q[1]+5*U]),14*U,'rgba(43,240,255,.8)'); stroke(c,pts,5*U,'#fff'); txt(c,'◀◀',W/2,H*.12,90*U,FONT,'#ffffff'); }
};
""")
