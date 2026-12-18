from presets._stage import preset, FLOW

PRESET = preset("underwater", "underwater", "chill", 680, {
    "water": ("Water", ["tropical", "deep", "emerald", "twilight"]),
    "life": ("Sea life", ["fish", "jellyfish", "whales", "none"]),
    "bed": ("Sea floor", ["coral", "kelp", "sand", "none"]),
}, FLOW + r"""
const WA={tropical:['#37d6d0','#0c6a9a','150,255,240'],deep:['#0b3a6a','#020a1c','100,170,255'],emerald:['#2fd69a','#06483a','150,255,200'],twilight:['#6a4ac0','#0a0830','200,160,255']}[choose('water',['tropical','deep','emerald','twilight'],51)];
const LIFE=choose('life',['fish','jellyfish','whales','none'],52), BED=choose('bed',['coral','kelp','sand','none'],53);
const FONT=fontOf("'Trebuchet MS',Verdana,sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?156:138)*U,FONT,W*.8,TALL?4:3)));
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t);
  grad(c,WA[0],WA[1]);
  c.save(); c.globalCompositeOperation='lighter'; for(let i=0;i<7;i++){ const x=W*(i+.5)/7+Math.sin(t*.4+i)*90*U; c.fillStyle=`rgba(${WA[2]},.07)`; c.beginPath(); c.moveTo(x-24*U,0); c.lineTo(x+24*U,0); c.lineTo(x+Math.sin(t*.3+i)*160*U+160*U,H); c.lineTo(x+Math.sin(t*.3+i)*160*U-160*U,H); c.fill(); } c.restore();
  for(let i=0;i<8;i++){ const u=mod(t*(.03+.02*R(i))+R(i+1),1), x=R(i+2)*W+Math.sin(t*.5+i)*80*U, y=H*.15+u*H*.7; if(LIFE==='fish') { c.save(); c.translate(x,y); c.scale(R(i+3)<.5?-1:1,1); c.fillStyle='rgba(8,24,40,.6)'; c.beginPath(); c.ellipse(0,0,36*U,16*U,0,0,TAU); c.fill(); c.beginPath(); c.moveTo(-30*U,0); c.lineTo(-54*U,-16*U+Math.sin(t*9+i)*6*U); c.lineTo(-54*U,16*U+Math.sin(t*9+i)*6*U); c.fill(); c.restore(); }
    else if(LIFE==='jellyfish'){ glow(c,x,y,110*U,WA[2],.25); c.fillStyle=`rgba(${WA[2]},.5)`; c.beginPath(); c.ellipse(x,y,44*U,(34+8*Math.sin(t*2+i))*U,0,Math.PI,TAU); c.fill(); for(let k=-2;k<=2;k++) stroke(c,[[x+k*16*U,y],[x+k*16*U+Math.sin(t*3+k+i)*14*U,y+70*U]],3*U,`rgba(${WA[2]},.5)`); }
    else if(LIFE==='whales'&&i<2){ c.save(); c.translate(mod(t*40*U*(1+i)+i*W*.6,W*1.6)-W*.3,H*(.2+.25*i)); c.fillStyle='rgba(6,20,40,.55)'; c.beginPath(); c.ellipse(0,0,170*U,50*U,0,0,TAU); c.fill(); c.beginPath(); c.moveTo(150*U,0); c.lineTo(230*U,-50*U+Math.sin(t)*14*U); c.lineTo(220*U,24*U); c.fill(); c.restore(); } }
  if(BED!=='none'){ c.fillStyle='#0a1a2a'; c.beginPath(); c.moveTo(0,H); for(let x=0;x<=W+20;x+=20) c.lineTo(x,H*.93-Math.sin(x*.008)*24*U); c.lineTo(W,H); c.fill();
    for(let i=0;i<9;i++){ const x=R(i+30)*W, h=(90+170*R(i+31))*U; if(BED==='kelp'){ const pts=[]; for(let k=0;k<12;k++) pts.push([x+Math.sin(t*1.2+k*.5+i)*k*5*U,H*.95-k*h/11]); stroke(c,pts,12*U,'#0f5a3a'); }
      else if(BED==='coral'){ for(let k=0;k<5;k++){ const a=-Math.PI/2+(k-2)*.4; stroke(c,[[x,H*.95],[x+Math.cos(a)*h*.8,H*.95+Math.sin(a)*h*.8]],14*U,['#ff6f91','#ff9a5c','#c06aff'][i%3]); } } } }
  const cy=H*(.46+POSY);
  c.save(); c.translate(W/2,cy); c.transform(1,Math.sin(t*1.2)*.03,Math.sin(t*.9)*.07,1,0,0);
  lines(c,LAY,t,0,0,FONT,(w,on)=>on>.3?'#ffffff':'#e8fbff',{glow:`rgb(${WA[2]})`,spark:'#ffffff',from:2.4});
  c.restore();
  const k=Math.max(0,lastAt(WORDS,t)), w=WORDS[k];
  if(w&&t<Math.max(w.e,w.s+.6)) for(let i=0;i<14;i++){ const u=mod((t-w.s)*.8+R(i+k)*.5,1); c.strokeStyle='rgba(255,255,255,.7)'; c.lineWidth=2*U; c.beginPath(); c.arc(W/2+(R(i+k*3)-.5)*W*.6+Math.sin(u*9+i)*20*U,cy+60*U-u*H*.5,(5+14*R(i+1))*U,0,TAU); c.stroke(); }
  for(let i=0;i<40;i++){ const u=mod(t*(.05+.06*R(i))+R(i+40),1); c.globalAlpha=.5*Math.sin(Math.PI*u); c.strokeStyle='#fff'; c.lineWidth=2*U; c.beginPath(); c.arc(R(i+41)*W+Math.sin(u*8+i)*24*U,H-u*H*1.05,(4+10*R(i+42))*U,0,TAU); c.stroke(); } c.globalAlpha=1;
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,cy,W*.25,cy); for(let i=0;i<pts.length;i+=3){ const r=(8+12*R(i))*U; c.strokeStyle='#fff'; c.lineWidth=3*U; c.beginPath(); c.arc(pts[i][0]+Math.sin(t*3+i)*8*U,pts[i][1]-((t*60+i*4)%40)*U,r,0,TAU); c.stroke(); }
    if(pts.length){ const [x,y]=pts[pts.length-1]; c.fillStyle='#ffb84a'; c.beginPath(); c.ellipse(x,y,38*U,18*U,0,0,TAU); c.fill(); c.beginPath(); c.moveTo(x-34*U,y); c.lineTo(x-58*U,y-16*U+Math.sin(t*9)*6*U); c.lineTo(x-58*U,y+16*U+Math.sin(t*9)*6*U); c.fill(); } }
};
""")
