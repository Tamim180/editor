from presets._stage import preset, FLOW

PRESET = preset("slow-tide", "slow-tide", "chill", 630, {
    "sky": ("Sky", ["sunset", "moonlit", "dawn", "tropical"]),
    "sun": ("Sun or moon", ["sun", "moon", "none"]),
    "reflection": ("Reflection", ["on", "off"]),
}, FLOW + r"""
const SKY={sunset:['#ff9a5c','#6a2d6e','255,200,140','#0b1f3a'],moonlit:['#0a1234','#243a78','220,230,255','#050c20'],dawn:['#ffd6e0','#8aa6e8','255,240,230','#1a3a5c'],tropical:['#5cd0ff','#1b6fb0','255,255,220','#0a5a7a']}[choose('sky',['sunset','moonlit','dawn','tropical'],51)];
const BODY=choose('sun',['sun','moon','none'],52), REFL=choose('reflection',['on','off'],53)==='on';
const FONT=fontOf("'Trebuchet MS',Verdana,sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?150:134)*U,FONT,W*.82,TALL?4:3)));
const HZ=H*(TALL?.5:.56), cy0=H*(TALL?.3:.34)+POSY*H*.4;
const wave=(x,t,l)=>Math.sin(x*.008/U+t*(.8+l*.15)+l*2)*(10+l*5)*U+Math.sin(x*.02/U-t*1.3)*4*U;
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t);
  grad(c,SKY[0],SKY[1]);
  for(let i=0;i<6;i++){ const x=mod(R(i)*W*1.4+t*(8+4*i)*U,W*1.5)-W*.25; c.fillStyle='rgba(255,255,255,.18)'; c.beginPath(); c.ellipse(x,H*(.06+.05*i),150*U,26*U,0,0,TAU); c.fill(); }
  const bx=W*(.3+.4*R(61)), by=HZ-H*.12+Math.sin(t*.2)*8*U;
  if(BODY!=='none'){ glow(c,bx,by,H*.3,SKY[2],.6); c.fillStyle=BODY==='moon'?'#f4f2e6':'#fff1c0'; c.beginPath(); c.arc(bx,by,H*.06,0,TAU); c.fill(); }
  c.fillStyle=SKY[3]; c.fillRect(0,HZ,W,H-HZ);
  for(let l=0;l<7;l++){ const y0=HZ+l*(H-HZ)/7+10*U; c.fillStyle=`rgba(${60+l*8},${120+l*10},${170+l*8},${.5+.07*l})`; c.beginPath(); c.moveTo(0,H); for(let x=0;x<=W+20;x+=20) c.lineTo(x,y0+wave(x,t,l)); c.lineTo(W,H); c.fill(); }
  if(BODY!=='none'){ c.fillStyle=`rgba(${SKY[2]},.45)`; for(let i=0;i<22;i++){ const y=HZ+i*(H-HZ)/24+8*U, wd=(240-i*7)*U*(.6+.4*Math.sin(t*2+i)); c.fillRect(bx-wd/2+Math.sin(t*1.5+i)*20*U,y,wd,5*U); } }
  const boat=mod(t*.012,1.3)*W-W*.15, bw=wave(boat,t,1); c.fillStyle='#10141f'; c.beginPath(); c.moveTo(boat-34*U,HZ-4*U+bw*.3); c.lineTo(boat+34*U,HZ-4*U+bw*.3); c.lineTo(boat+20*U,HZ+10*U+bw*.3); c.lineTo(boat-22*U,HZ+10*U+bw*.3); c.fill(); c.beginPath(); c.moveTo(boat,HZ-60*U); c.lineTo(boat+26*U,HZ-8*U); c.lineTo(boat,HZ-8*U); c.fill();
  if(REFL){ c.save(); c.translate(0,cy0*2+H*.44); c.scale(1,-1); c.globalAlpha=.18; lines(c,LAY,t,W/2,cy0+Math.sin(t*.9)*10*U,FONT,'#ffffff',{impact:false,plain:true,edge:null}); c.restore(); c.globalAlpha=1; }
  const bob=Math.sin(t*.9)*12*U;
  lines(c,LAY,t,W/2,cy0+bob,FONT,(w,on)=>on>.3?'#ffe8a8':'#ffffff',{glow:`rgb(${SKY[2]})`,spark:'#ffffff',from:2.4});
  for(let i=0;i<30;i++){ const life=mod(t*.08+R(i+70),1); c.globalAlpha=.6*Math.sin(Math.PI*life); c.strokeStyle='#fff'; c.lineWidth=2*U; c.beginPath(); c.arc(R(i+71)*W+Math.sin(t+i)*20*U,H-life*(H-HZ)*1.1,(4+9*R(i+72))*U,0,TAU); c.stroke(); } c.globalAlpha=1;
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,cy0,W*.25,cy0); for(let i=0;i<pts.length;i+=3){ const a=1-i/pts.length*.7; c.fillStyle=`rgba(255,255,255,${a})`; c.beginPath(); c.arc(pts[i][0],pts[i][1],(9+7*a)*U,0,TAU); c.fill(); }
    if(pts.length){ const [x,y]=pts[pts.length-1]; c.fillStyle='#fff'; c.beginPath(); c.moveTo(x,y-70*U); c.lineTo(x+46*U,y+4*U); c.lineTo(x,y+4*U); c.fill(); c.fillStyle='#ffd28a'; c.fillRect(x-30*U,y+8*U,64*U,12*U); } }
};
""")
