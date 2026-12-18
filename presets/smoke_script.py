from presets._stage import preset, FLOW

PRESET = preset("smoke-script", "smoke-script", "dark", 640, {
    "glow": ("Ember colour", ["red", "ice", "violet", "gold"]),
    "smoke": ("Smoke", ["thick", "wisps", "swirl"]),
    "ground": ("Floor", ["embers", "fog", "none"]),
}, FLOW + r"""
const EM={red:['255,70,50','#ff5a3c'],ice:['110,200,255','#7cd0ff'],violet:['190,110,255','#c48cff'],gold:['255,190,70','#ffc84a']}[choose('glow',['red','ice','violet','gold'],51)];
const SMK=choose('smoke',['thick','wisps','swirl'],52), FLR=choose('ground',['embers','fog','none'],53);
const FONT=fontOf("Georgia,'DejaVu Serif',serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?170:150)*U,FONT,W*.84,TALL?4:3)));
const puff=(c,x,y,r,a)=>glow(c,x,y,r,'150,150,160',a);
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t);
  fill(c,'#050507'); glow(c,W/2,H*1.05,H*.7,EM[0],.18+.08*b);
  const n=SMK==='thick'?26:16;
  for(let i=0;i<n;i++){ const u=mod(t*(.05+.05*R(i))+R(i+1),1), sw=SMK==='swirl'?Math.sin(u*7+i)*160*U:Math.sin(u*3+i)*70*U, x=R(i+2)*W+sw, y=H*1.1-u*H*1.25; puff(c,x,y,(120+220*u)*U*(SMK==='wisps'?.6:1),.14*Math.sin(Math.PI*u)+.04); }
  if(FLR==='fog'){ for(let i=0;i<8;i++) puff(c,mod(i*W/6+t*30*U,W*1.3)-W*.15,H*.95,260*U,.12); }
  if(FLR==='embers'||true){ for(let i=0;i<40;i++){ const u=mod(t*(.08+.1*R(i))+R(i+9),1); c.globalAlpha=Math.sin(Math.PI*u); glow(c,R(i+10)*W+Math.sin(t*2+i)*30*U,H-u*H*(FLR==='none'?.5:.9),(6+8*R(i+11))*U,EM[0],.9); } c.globalAlpha=1; }
  const k=Math.max(0,lastAt(WORDS,t)), age=WORDS[k]?t-WORDS[k].s:9;
  if(age>=0&&age<.7){ for(let j=0;j<6;j++) puff(c,W/2+(R(k*5+j)-.5)*W*.6+Math.sin(age*3+j)*30*U,H*(.5+POSY)-age*140*U*(1+R(j)),(160+100*age)*U,.2*(1-age/.7)); }
  lines(c,LAY,t,W/2,H*(.5+POSY),FONT,(w,on)=>on>.3?EM[1]:'#e8e8ee',{glow:`rgb(${EM[0]})`,spark:EM[1],from:1.9});
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.5,W*.25,H*.5); pts.forEach((q,i)=>{ const age2=(pts.length-i)/pts.length; puff(c,q[0]+Math.sin(t*3+i)*14*U,q[1]-age2*50*U,(40+50*age2)*U,.4); }); if(pts.length) glow(c,...pts[pts.length-1],70*U,EM[0],.95); }
};
""")
