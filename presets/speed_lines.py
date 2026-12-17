from presets._stage import preset, FLOW

PRESET = preset("speed-lines", "speed-lines", "energetic", 590, {
    "travel": ("Travel", ["warp", "highway", "sideways", "vortex"]),
    "sky": ("Colours", ["midnight", "sunset", "white-manga", "toxic"]),
    "rider": ("Flying objects", ["streaks", "arrows", "sparks", "rings"]),
}, FLOW + r"""
const SKY={midnight:['#02030c','#101a4a','#8fd0ff','#ffffff'],sunset:['#1c0522','#c23a55','#ffd27a','#ffffff'],'white-manga':['#f4f1ea','#d8d2c4','#14121a','#14121a'],toxic:['#02140c','#0c5a3a','#b8ff3a','#ffffff']}[choose('sky',['midnight','sunset','white-manga','toxic'],51)];
const GO=choose('travel',['warp','highway','sideways','vortex'],52), RIDE=choose('rider',['streaks','arrows','sparks','rings'],53);
const FONT=fontOf("'Arial Black',Impact,'DejaVu Sans',sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?164:148)*U,FONT,W*.82,TALL?4:3)));
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), a=activity(t), far=Math.hypot(W,H)*.62, sp=.55+a*.5;
  grad(c,SKY[0],SKY[1]);
  if(GO==='highway'){ const hz=H*.34; c.fillStyle='rgba(0,0,0,.45)'; c.beginPath(); c.moveTo(W*.46,hz); c.lineTo(W*.54,hz); c.lineTo(W*1.25,H); c.lineTo(-W*.25,H); c.fill();
    for(let i=0;i<14;i++){ const u=mod(i/14+t*.8,1)**2.2, y=hz+u*(H-hz), wd=4+26*u; c.fillStyle=SKY[2]; c.fillRect(W/2-wd*U/2,y,wd*U,(10+110*u)*U); for(const s of [-1,1]) c.fillRect(W/2+s*(.05+.7*u)*W,y-60*u*U,wd*U*.7,(20+170*u)*U); } }
  c.save(); c.translate(W/2,H/2); if(GO==='vortex') c.rotate(t*.5);
  for(let i=0;i<70;i++){ const u=mod(t*sp*(.5+R(i))+R(i+1),1), e=u*u;
    let x,y,an;
    if(GO==='sideways'){ x=W*.7-u*W*1.5; y=(R(i+2)-.5)*H*1.1; an=Math.PI; }
    else { an=R(i+2)*TAU+(GO==='vortex'?u*2.2:0); const r=(.12+e*.95)*far; x=Math.cos(an)*r; y=Math.sin(an)*r; }
    const len=(50+330*(GO==='sideways'?R(i+3):e))*U*(1+b), z=(4+14*e)*U;
    c.globalAlpha=Math.min(1,u*4)*.8; c.save(); c.translate(x,y); c.rotate(an);
    if(RIDE==='streaks'){ c.fillStyle=SKY[2]; c.beginPath(); c.moveTo(-len,0); c.lineTo(0,-z*.6); c.lineTo(z,0); c.lineTo(0,z*.6); c.fill(); }
    else if(RIDE==='arrows'){ stroke(c,[[-z*2,-z*2],[0,0],[-z*2,z*2]],z*.8,SKY[2]); }
    else if(RIDE==='sparks'){ c.fillStyle=SKY[2]; star(c,0,0,z*2.4); c.fill(); stroke(c,[[-len*.5,0],[0,0]],z*.4,SKY[2]); }
    else { c.strokeStyle=SKY[2]; c.lineWidth=z*.5; c.beginPath(); c.arc(0,0,z*2.2,0,TAU); c.stroke(); }
    c.restore(); }
  c.restore(); c.globalAlpha=1;
  const manga=SKY[0]==='#f4f1ea';
  lines(c,LAY,t,W/2,H*(.5+POSY),FONT,(w,on)=>on>.3?(manga?'#e0202f':SKY[2]):SKY[3],{from:5,spark:SKY[2],edge:manga?'#ffffff':'rgba(0,0,0,.6)',plain:manga,back:(c,q,on)=>{ if(on<=0) return; c.fillStyle=manga?'rgba(20,18,26,.25)':'rgba(255,255,255,.22)'; for(let i=0;i<5;i++) c.fillRect(-q.wd/2-(80+170*R(i+q.w.i))*U*on,(i-2)*q.wd*.06,(70+150*R(i))*U*on,7*U); }});
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.5,W*.25,H*.5);
    [-1,0,1].forEach(o=>stroke(c,pts.map(q=>[q[0]+o*22*U,q[1]+o*22*U]),(o?5:16)*U,SKY[2]));
    if(pts.length>3){ const h=pts[pts.length-1], p=pts[pts.length-4]; c.translate(...h); c.rotate(Math.atan2(h[1]-p[1],h[0]-p[0])); c.fillStyle=manga?'#e0202f':'#ffffff'; c.beginPath(); c.moveTo(80*U,0); c.lineTo(-40*U,-55*U); c.lineTo(-10*U,0); c.lineTo(-40*U,55*U); c.fill(); } }
};
""")
