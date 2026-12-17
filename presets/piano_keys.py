from presets._stage import preset, FLOW

PRESET = preset("piano-keys", "piano-keys", "sad", 530, {
    "notes": ("Falling notes", ["bars", "drops", "petals", "stars"]),
    "keys": ("Piano", ["classic", "black-gold", "glass", "upright"]),
    "mood": ("Colours", ["blue", "amber", "violet", "grey"]),
}, FLOW + r"""
const MOOD={blue:['#030816','#0f2450','#6fb4ff','111,180,255'],amber:['#100803','#3a200c','#ffc266','255,194,102'],violet:['#0b0416','#2b1250','#c79bff','199,155,255'],grey:['#08090b','#23262d','#dfe6f2','223,230,242']}[choose('mood',['blue','amber','violet','grey'],51)];
const NOTE=choose('notes',['bars','drops','petals','stars'],52), KEYS=choose('keys',['classic','black-gold','glass','upright'],53);
const FONT=fontOf("Georgia,'DejaVu Serif',serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?148:132)*U,FONT,W*.82,TALL?4:3)));
const NK=TALL?14:24, KW=W/NK, KY=H*(TALL?.77:.7), KH=H-KY;
const keyOf=w=>Math.floor(R(w.i+70)*NK);
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), FALL=1.3;
  grad(c,MOOD[0],MOOD[1]);
  for(let i=0;i<26;i++) glow(c,mod(R(i+80)*W+t*12*U,W),mod(R(i+81)*KY-t*16*U,KY),(30+70*R(i+82))*U,MOOD[3],.09+.08*Math.sin(t+i)**2);
  for(let l=0;l<5;l++){ const pts=[]; for(let x=-20;x<=W+20;x+=24) pts.push([x,H*(.1+.035*l)+Math.sin(x*.006-t*1.4)*40*U]); stroke(c,pts,2*U,'rgba(255,255,255,.14)'); }
  for(let i=0;i<9;i++){ const x=mod(R(i+90)*W+t*60*U,W), y=H*(.1+.035*(i%5))+Math.sin(x*.006-t*1.4)*40*U; txt(c,i%2?'♪':'♩',x,y,60*U,'sans-serif','rgba(255,255,255,.35)'); }
  const hit={};
  WORDS.forEach(w=>{
    const u=(t-(w.s-FALL))/FALL, k=keyOf(w), x=(k+.5)*KW;
    if(t>=w.s&&t<Math.max(w.e,w.s+.35)) hit[k]=1;
    if(u<0||u>=1) return;
    const y=u*u*KY;
    if(NOTE==='bars'){ const g=c.createLinearGradient(0,y-200*U,0,y); g.addColorStop(0,`rgba(${MOOD[3]},0)`); g.addColorStop(1,`rgba(${MOOD[3]},.95)`); c.fillStyle=g; box(c,x-KW*.3,y-200*U,KW*.6,200*U,14*U); c.fill(); }
    else if(NOTE==='drops'){ glow(c,x,y,70*U,MOOD[3],.8); c.fillStyle='#fff'; c.beginPath(); c.moveTo(x,y-60*U); c.quadraticCurveTo(x+26*U,y,x,y+12*U); c.quadraticCurveTo(x-26*U,y,x,y-60*U); c.fill(); }
    else if(NOTE==='petals'){ c.save(); c.translate(x+Math.sin(u*9)*40*U,y); c.rotate(u*8); c.fillStyle=MOOD[2]; c.beginPath(); c.ellipse(0,0,26*U,13*U,0,0,TAU); c.fill(); c.restore(); }
    else { glow(c,x,y,60*U,MOOD[3],.7); c.fillStyle='#fff'; star(c,x,y,34*U); c.fill(); }
  });
  const base=KEYS==='black-gold'?['#141418','#c9a24a']:KEYS==='glass'?['rgba(200,225,255,.22)','rgba(255,255,255,.5)']:['#f4f1ea','#111116'];
  if(KEYS==='upright'){ c.fillStyle='#3b1f12'; c.fillRect(0,KY-46*U,W,46*U); }
  for(let i=0;i<NK;i++){ const down=hit[i]?14*U:0; c.fillStyle=hit[i]?MOOD[2]:base[0]; box(c,i*KW+2,KY+down,KW-4,KH,10*U); c.fill(); if(hit[i]) glow(c,(i+.5)*KW,KY,210*U,MOOD[3],.65); }
  for(let i=0;i<NK-1;i++){ if([2,6].includes(i%7)) continue; c.fillStyle=base[1]; box(c,(i+.68)*KW,KY,KW*.64,KH*.58,8*U); c.fill(); }
  stroke(c,[[0,KY],[W,KY]],(6+10*b)*U,MOOD[2]);
  const n=lineAt(t), cy=H*(.42+POSY*.8);
  const draw=(k,out)=>{ const lay=LAY[k]; lay.words.forEach(q=>{ const w=q.w, u=prog(t,w.s,.45); if(u<=0) return; const sx=(keyOf(w)+.5)*KW, e=eOut(u); if(u<1&&!out) stroke(c,[[sx,KY],[sx+(W/2+q.x-sx)*e,KY+(cy+q.y-KY)*e]],18*U*(1-u),`rgba(${MOOD[3]},.6)`); }); drawLine(c,lay,t,W/2,cy,FONT,(w,on)=>on>.3?MOOD[2]:'#ffffff',out,{glow:MOOD[2],spark:MOOD[2],from:.3}); };
  if(n>0){ const out=prog(t,LINES[n].s-.3,.45); if(out<1) draw(n-1,out); }
  draw(n,0);
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,cy,W*.25,cy);
    stroke(c,pts,5*U,MOOD[2]);
    for(let i=4;i<pts.length;i+=9){ const bob=Math.sin(t*5+i)*12*U; txt(c,['♪','♫','♩','♬'][i%4],pts[i][0],pts[i][1]-24*U+bob,(62+20*Math.sin(t*4+i))*U,'sans-serif','#ffffff'); }
    if(pts.length){ const h=pts[pts.length-1]; glow(c,...h,90*U,MOOD[3],.95); const k=Math.floor(mod(h[0],W)/KW); c.fillStyle=`rgba(${MOOD[3]},.7)`; c.fillRect(k*KW+2,KY,KW-4,KH); } }
};
""")
