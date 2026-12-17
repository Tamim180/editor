from presets._stage import preset, FLOW

PRESET = preset("two-voices", "two-voices", "romantic", 560, {
    "split": ("Split", ["diagonal", "vertical", "wave", "circles"]),
    "duo": ("Colour pair", ["pink-blue", "gold-violet", "coral-teal", "red-white"]),
    "air": ("In the air", ["hearts", "notes", "stars", "bubbles"]),
}, FLOW + r"""
const DUO={'pink-blue':['#ff5c9a','#4aa8ff','#2a0a24','#06173a'],'gold-violet':['#ffc54d','#a070ff','#2a1a04','#190a35'],'coral-teal':['#ff7a5c','#2fd8c4','#2c0d08','#032a28'],'red-white':['#ff3b4e','#f2f4ff','#2b0208','#14161f']}[choose('duo',['pink-blue','gold-violet','coral-teal','red-white'],51)];
const SPLIT=choose('split',['diagonal','vertical','wave','circles'],52), AIR=choose('air',['hearts','notes','stars','bubbles'],53);
const FONT=fontOf("'Trebuchet MS',Verdana,sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?150:134)*U,FONT,W*.82,TALL?4:3)));
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), n=lineAt(t);
  fill(c,DUO[2]); c.fillStyle=DUO[3];
  if(SPLIT==='circles'){ fill(c,'#0a0a12'); for(let i=0;i<2;i++){ const x=W*(.5+(i?.22:-.22)*Math.cos(t*.5)), y=H*(.5+(i?.2:-.2)); glow(c,x,y,Math.max(W,H)*.55,i?'120,150,255':'255,110,150',.35+.1*b); c.strokeStyle=DUO[i]; c.lineWidth=6*U; for(let k=1;k<6;k++){ c.globalAlpha=.35-k*.05; c.beginPath(); c.arc(x,y,(k*110+mod(t*70,110))*U,0,TAU); c.stroke(); } c.globalAlpha=1; } }
  else { c.beginPath(); const N=40; c.moveTo(W+20,-20);
    for(let i=0;i<=N;i++){ const u=i/N, y=u*H, x=W/2+(SPLIT==='diagonal'?(u-.5)*-W*.6+Math.sin(t*.8)*40*U:SPLIT==='wave'?Math.sin(u*9+t*2)*90*U:Math.sin(t*.9)*60*U); c.lineTo(x,y); }
    c.lineTo(W+20,H+20); c.fill(); c.strokeStyle='rgba(255,255,255,.5)'; c.lineWidth=(5+8*b)*U; c.stroke(); }
  for(let i=0;i<22;i++){ const side=i%2, life=mod(t*(.06+.06*R(i))+R(i+1),1), x=(side?W*.55:0)+R(i+2)*W*.45+Math.sin(t+i)*30*U, y=side?life*H*1.2-H*.1:H*1.1-life*H*1.2, z=(18+26*R(i+3))*U;
    c.globalAlpha=.55*Math.sin(Math.PI*life); c.fillStyle=DUO[side];
    if(AIR==='hearts'){ heart(c,x,y,z); c.fill(); } else if(AIR==='stars'){ star(c,x,y,z*1.5); c.fill(); } else if(AIR==='notes') txt(c,['♪','♫'][i%4>1?1:0],x,y,z*3,'sans-serif',DUO[side]); else { c.strokeStyle=DUO[side]; c.lineWidth=4*U; c.beginPath(); c.arc(x,y,z,0,TAU); c.stroke(); }
    c.globalAlpha=1; }
  const draw=(k,out)=>{
    const lay=LAY[k], side=k%2?1:-1, cy=H*(.5+POSY+(k%2?.07:-.07));
    const inn=eBack(prog(t,LINES[k].s-.3,.55));
    c.save(); c.translate(side*(1-inn)*W,0);
    drawLine(c,lay,t,W/2,cy,FONT,(w,on)=>on>.3?'#ffffff':DUO[k%2],out,{glow:DUO[k%2],spark:DUO[k%2],plain:true});
    c.restore();
  };
  if(n>0){ const out=prog(t,LINES[n].s-.3,.5); if(out<1) draw(n-1,out); }
  draw(n,0);
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const a=gapPath(t,gp,W/2,H*.5,W*.3,H*.5), m=a.map(q=>[W-q[0],H-q[1]]);
    [a,m].forEach((pts,i)=>{ stroke(c,pts,30*U,DUO[i]+'55'); stroke(c,pts,11*U,DUO[i]); if(pts.length){ c.fillStyle=DUO[i]; heart(c,...pts[pts.length-1],30*U*(1+.3*Math.sin(t*9+i*3))); c.fill(); } }); }
};
""")
