from presets._stage import preset, FLOW

PRESET = preset("storm-front", "storm-front", "dark", 620, {
    "sky": ("Sky", ["thunder", "purple", "green", "red-dusk"]),
    "rain": ("Rain", ["heavy", "light", "none", "wind"]),
    "bolt": ("Lightning", ["forked", "sheet", "chain"]),
}, FLOW + r"""
const SKY={thunder:['#05070e','#1a2236','200,220,255'],purple:['#0a0414','#2a1442','210,170,255'],green:['#030c08','#12331f','190,255,210'],'red-dusk':['#0e0305','#3b1218','255,190,170']}[choose('sky',['thunder','purple','green','red-dusk'],51)];
const RAIN=choose('rain',['heavy','light','none','wind'],52), BOLT=choose('bolt',['forked','sheet','chain'],53);
const FONT=fontOf("Impact,'Arial Black','DejaVu Sans Condensed',sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?176:158)*U,FONT,W*.84,TALL?4:3)));
function bolt(c,x0,y0,x1,y1,seed,w,col){
  const pts=[[x0,y0]], n=14; for(let i=1;i<n;i++){ const u=i/n; pts.push([x0+(x1-x0)*u+(R(seed+i)-.5)*160*U*(1-u*.4),y0+(y1-y0)*u]); } pts.push([x1,y1]);
  stroke(c,pts,w*3,`rgba(${SKY[2]},.3)`); stroke(c,pts,w,col);
  if(BOLT==='forked') for(let i=3;i<n;i+=4){ const p=pts[i]; stroke(c,[p,[p[0]+(R(seed+i*3)-.5)*340*U,p[1]+160*U],[p[0]+(R(seed+i*5)-.5)*420*U,p[1]+300*U]],w*.5,col); }
}
HOOKS.stage=(c,t,pal)=>{
  const k=Math.max(0,lastAt(WORDS,t)), w0=WORDS[k], age=w0?t-w0.s:9, fl=age>=0&&age<.4?Math.exp(-age*7)*(Math.sin(age*70)>-.4?1:.4):0;
  grad(c,SKY[0],SKY[1]);
  for(let i=0;i<9;i++){ const x=mod(R(i)*W*1.4+t*(14+10*R(i+1))*U,W*1.5)-W*.25, y=H*(.04+.13*R(i+2)); glow(c,x,y,(230+160*R(i+3))*U,SKY[2],.12+.2*fl); glow(c,x+80*U,y+40*U,(170)*U,'0,0,0',.35); }
  if(RAIN!=='none'){ c.strokeStyle=`rgba(${SKY[2]},.22)`; c.lineWidth=2*U; const n=RAIN==='heavy'?240:110, lean=RAIN==='wind'?.45:.12; c.beginPath(); for(let i=0;i<n;i++){ const len=(50+70*R(i))*U, y=mod(R(i+5)*H+t*1500*U,H+len)-len, x=mod(R(i+6)*W*1.4-y*lean,W); c.moveTo(x,y); c.lineTo(x-len*lean,y+len); } c.stroke(); }
  c.fillStyle='#02030a'; c.beginPath(); c.moveTo(0,H); for(let x=0;x<=W;x+=40) c.lineTo(x,H*.9-Math.abs(Math.sin(x*.01+2))*H*.05); c.lineTo(W,H); c.fill();
  if(fl>0){ c.fillStyle=`rgba(${SKY[2]},${.3*fl})`; c.fillRect(0,0,W,H); if(BOLT==='sheet') glow(c,W*(.2+.6*R((w0.i)+9)),0,Math.max(W,H)*.8,SKY[2],.6*fl);
    else { const n=BOLT==='chain'?3:1; for(let j=0;j<n;j++){ c.globalAlpha=fl; bolt(c,W*(.15+.7*R(w0.i*3+j))+j*60*U,-20,W*(.3+.4*R(w0.i+j*7)),H*(.46+POSY),w0.i*31+j*17,7*U,'#ffffff'); c.globalAlpha=1; } } }
  dim(c,.18);
  lines(c,LAY,t,W/2,H*(.5+POSY),FONT,(w,on)=>on>.3?'#fff3a8':'#ffffff',{from:4,glow:`rgb(${SKY[2]})`,spark:'#fff3a8'});
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.5,W*.25,H*.5).map((q,i)=>[q[0]+Math.sin(i*2.9+t*35)*14*U,q[1]+Math.cos(i*3.3+t*31)*14*U]); stroke(c,pts,26*U,`rgba(${SKY[2]},.35)`); stroke(c,pts,8*U,'#ffffff'); if(pts.length) glow(c,...pts[pts.length-1],130*U,SKY[2],.9); }
};
""")
