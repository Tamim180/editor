from presets._stage import preset, FLOW

PRESET = preset("sunrise", "sunrise", "chill", 660, {
    "land": ("Landscape", ["hills", "mountains", "ocean", "city"]),
    "palette": ("Sky colours", ["golden", "rose", "tropical", "cold-dawn"]),
    "life": ("In the sky", ["birds", "balloons", "kites", "lanterns"]),
}, FLOW + r"""
const SKY={golden:['#0b1030','#ff9a3d','#ffe29a'],rose:['#1a1040','#ff6f91','#ffd0d8'],tropical:['#102a4a','#ff7a4d','#fff0a0'],'cold-dawn':['#0a1630','#7aa6e8','#f2f8ff']}[choose('palette',['golden','rose','tropical','cold-dawn'],51)];
const LAND=choose('land',['hills','mountains','ocean','city'],52), LIFE=choose('life',['birds','balloons','kites','lanterns'],53);
const FONT=fontOf("'Trebuchet MS',Verdana,sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?150:134)*U,FONT,W*.82,TALL?4:3)));
const END=WORDS.length?WORDS[WORDS.length-1].e:1, HZ=H*(TALL?.7:.74);
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), p=eio(clamp(t/END)), sx=W*(.35+.3*R(61)), sy=HZ+H*.08-p*H*.36;
  const g=c.createLinearGradient(0,0,0,HZ); g.addColorStop(0,mix('#05081a',SKY[0],.4+.6*p)); g.addColorStop(.65,mix('#1b1a3a',SKY[1],.25+.75*p)); g.addColorStop(1,mix('#2a2040',SKY[2],.2+.8*p)); c.fillStyle=g; c.fillRect(0,0,W,H);
  for(let i=0;i<60;i++) glow(c,R(i+500)*W,R(i+501)*HZ*.7,5*U,'255,255,255',(1-p)*(.3+.4*Math.sin(t*2+i)**2));
  glow(c,sx,sy,H*.55,'255,200,120',.35+.3*p+.05*b); c.save(); c.translate(sx,sy); c.rotate(t*.05); c.fillStyle='rgba(255,230,170,.1)'; for(let i=0;i<14;i++){ c.rotate(TAU/14); c.beginPath(); c.moveTo(0,0); c.lineTo(H,-60*U); c.lineTo(H,60*U); c.fill(); } c.restore();
  c.fillStyle=SKY[2]; c.beginPath(); c.arc(sx,sy,H*.06,0,TAU); c.fill();
  for(let i=0;i<5;i++){ const x=mod(R(i)*W*1.4+t*(10+5*i)*U,W*1.5)-W*.25; c.fillStyle=`rgba(255,220,200,${.12+.18*p})`; c.beginPath(); c.ellipse(x,H*(.12+.08*i),170*U,28*U,0,0,TAU); c.fill(); }
  for(let i=0;i<7;i++){ const u=mod(t*(.03+.012*R(i))+R(i+1),1), x=u*W*1.2-W*.1, y=H*(.12+.4*R(i+2))+Math.sin(t*.8+i)*24*U; c.save(); c.translate(x,y);
    if(LIFE==='birds'){ const f=Math.sin(t*8+i)*12*U; stroke(c,[[-24*U,-f],[0,0],[24*U,-f]],5*U,'rgba(20,10,30,.8)'); }
    else if(LIFE==='balloons'){ c.fillStyle=['#ff5f7a','#ffd23f','#5fd4ff'][i%3]; c.beginPath(); c.ellipse(0,0,34*U,42*U,0,0,TAU); c.fill(); c.fillStyle='#4a2f22'; c.fillRect(-12*U,54*U,24*U,18*U); stroke(c,[[-20*U,40*U],[-10*U,54*U]],2*U,'#222'); }
    else if(LIFE==='kites'){ c.rotate(Math.sin(t+i)*.3); c.fillStyle=['#ff5f7a','#ffd23f','#5fd4ff'][i%3]; c.beginPath(); c.moveTo(0,-46*U); c.lineTo(30*U,0); c.lineTo(0,56*U); c.lineTo(-30*U,0); c.fill(); stroke(c,[[0,56*U],[Math.sin(t*3+i)*30*U,130*U],[-20*U,200*U]],3*U,'rgba(40,30,30,.7)'); }
    else { glow(c,0,0,80*U,'255,170,70',.6); c.fillStyle='#ffd9a0'; c.beginPath(); c.moveTo(-22*U,-30*U); c.lineTo(22*U,-30*U); c.lineTo(16*U,26*U); c.lineTo(-16*U,26*U); c.fill(); }
    c.restore(); }
  const land=(col,amp,ph,y0)=>{ c.fillStyle=col; c.beginPath(); c.moveTo(0,H); for(let x=0;x<=W+20;x+=20){ let y=y0+Math.sin(x*.004/U+ph)*amp*U; if(LAND==='mountains') y=y0-Math.abs(Math.sin(x*.006/U+ph))*amp*U*1.6; c.lineTo(x,y); } c.lineTo(W,H); c.fill(); };
  if(LAND==='ocean'){ c.fillStyle=mix('#0a1a3a',SKY[1],.5*p); c.fillRect(0,HZ,W,H-HZ); c.fillStyle=`rgba(255,220,160,${.2+.4*p})`; for(let i=0;i<24;i++) c.fillRect(sx-(150-i*4)*U*(.6+.4*Math.sin(t*2+i))/2,HZ+i*(H-HZ)/26,(150-i*4)*U*(.6+.4*Math.sin(t*2+i)),5*U); }
  else if(LAND==='city'){ c.fillStyle=mix('#05060f','#2a1a3a',p*.5); for(let i=0;i<16;i++){ const h=H*(.05+.14*R(i+90)); c.fillRect(i*W/15,HZ-h+H*.04,W/15-3,H); } }
  else { land(mix('#0b1020','#4a3050',p*.6),70,1,HZ-H*.02); land(mix('#050810','#2a1a3a',p*.5),50,3,HZ+H*.05); }
  lines(c,LAY,t,W/2,H*(.35+POSY*.8),FONT,(w,on)=>on>.3?SKY[2]:'#ffffff',{glow:'rgb(255,200,120)',spark:SKY[2],from:2.6});
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.35,W*.25,H*.35); stroke(c,pts,18*U,'rgba(255,220,150,.4)'); stroke(c,pts,6*U,SKY[2]); if(pts.length){ const [x,y]=pts[pts.length-1], f=Math.sin(t*10)*14*U; stroke(c,[[x-30*U,y-f],[x,y],[x+30*U,y-f]],7*U,'#fff'); } }
};
""")
