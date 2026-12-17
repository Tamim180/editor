from presets._stage import preset, FLOW

PRESET = preset("rain-on-glass", "rain-on-glass", "sad", 510, {
    "city": ("City lights", ["blue-night", "amber", "neon", "teal"]),
    "rain": ("Rain", ["drizzle", "steady", "storm"]),
    "writing": ("Handwriting", ["script", "rounded", "serif"]),
    "view": ("Outside view", ["bokeh", "skyline", "forest", "moon-lake"]),
    "window": ("Window", ["open", "panes", "porthole", "windshield", "blinds"]),
}, FLOW + r"""
const CITY={'blue-night':['#050b1c','#14294a',['120,170,255','200,225,255','255,190,120']],amber:['#140a05','#3a2010',['255,180,80','255,220,160','255,90,60']],
  neon:['#0d0418','#2a0d45',['255,60,190','60,230,255','170,110,255']],teal:['#03121a','#0c3540',['80,230,220','180,255,240','255,200,110']]};
const city=CITY[opt('city',Object.keys(CITY),1)];
const rain=opt('rain',['drizzle','steady','storm'],2), RN={drizzle:120,steady:220,storm:380}[rain];
const FONT={script:"'Segoe Script','Dancing Script','Comic Sans MS',cursive",rounded:"'Trebuchet MS',Verdana,sans-serif",serif:"Georgia,'DejaVu Serif',serif"}[opt('writing',['script','rounded','serif'],3)];
const FACE=fontOf(FONT), VIEW=choose('view',['bokeh','skyline','forest','moon-lake'],26), GLASS=choose('window',['open','panes','porthole','windshield','blinds'],27);
const LAY=LINES.map(L=>arrange(layout(L,(TALL?168:150)*U,FACE,W*.82,TALL?5:3)));
HOOKS.stage=(c,t,pal)=>{
  grad(c,city[0],city[1]);
  const b=beatAt(t);
  for(let i=0;i<26;i++){
    const car=i<4, sp=car?(90+200*R(i))*(i%2?1:-1):8*(R(i)-.5);
    const x=mod(R(i+1)*W+t*sp*.35*U,W+300*U)-150*U, y=car?H*(.72+.16*R(i+2)):H*(.12+.68*R(i+2))+14*U*Math.sin(t*.6+i);
    const r=(30+90*R(i+3))*U;
    glow(c,x,y,r,city[2][i%3],.16+.08*Math.sin(t*.5+i)**2);
    c.fillStyle=`rgba(${city[2][i%3]},.16)`; c.beginPath(); c.arc(x,y,r*.42,0,TAU); c.fill();
  }
  if(VIEW==='skyline'){ for(let i=0;i<13;i++){ const bw=W/11, h=H*(.12+.3*R(i+300)), x=i*W/12; c.fillStyle='rgba(4,6,16,.82)'; c.fillRect(x,H-h,bw,h); for(let k=0;k<14;k++) if(R(i*20+k)>.55){ c.fillStyle=`rgba(${city[2][2]},${.5+.3*Math.sin(t+k+i)})`; c.fillRect(x+bw*(.2+.45*(k%2)),H-h+20*U+Math.floor(k/2)*h/8,bw*.18,h/22); } } }
  else if(VIEW==='forest'){ for(let l=0;l<3;l++){ c.fillStyle=`rgba(3,${14+l*4},14,${.45+l*.2})`; for(let i=0;i<9;i++){ const x=mod(i*W/8+R(l*9+i)*90*U+t*(4+l*5)*U,W*1.2)-W*.1, h=H*(.2+.12*R(l*30+i))-l*H*.03, sw=Math.sin(t*.8+i+l)*14*U; c.beginPath(); c.moveTo(x-W*.09,H); c.lineTo(x+sw,H-h); c.lineTo(x+W*.09,H); c.fill(); } } }
  else if(VIEW==='moon-lake'){ const mx=W*(.2+.6*R(301)); glow(c,mx,H*.16,330*U,'230,240,255',.5); c.fillStyle='#eef4ff'; c.beginPath(); c.arc(mx,H*.16,85*U,0,TAU); c.fill(); c.fillStyle='rgba(2,8,20,.65)'; c.fillRect(0,H*.72,W,H*.28); c.fillStyle='rgba(230,240,255,.5)'; for(let i=0;i<34;i++){ const y=H*.73+i*H*.008, wd=(30+200*R(i+310))*U*(.6+.4*Math.sin(t*2+i)); c.fillRect(mx-wd/2+Math.sin(t*1.3+i*2)*40*U,y,wd,4*U); } }
  c.strokeStyle='rgba(200,225,255,.13)'; c.lineWidth=2*U;
  const lean=rain==='storm'?.28:.1;
  c.beginPath();
  for(let i=0;i<RN;i++){
    const len=(40+80*R(i+50))*U, y=mod(R(i+60)*H+t*(800+500*R(i))*U,H+len)-len, x=mod(R(i+70)*W*1.3-y*lean,W);
    c.moveTo(x,y); c.lineTo(x-len*lean,y+len);
  }
  c.stroke();
  c.fillStyle='rgba(190,210,235,.09)'; c.fillRect(0,0,W,H);
  for(let i=0;i<60;i++){
    const slide=i%5===0, r=(3+9*R(i+80)**2)*U*(slide?1.5:1);
    const u=mod(t*(.03+.06*R(i+81))+R(i+82),1);
    const x=R(i+83)*W+(slide?7*U*Math.sin(u*25+i):0), y=slide?u*u*H*1.15:R(i+84)*H;
    if(slide){ const g=c.createLinearGradient(0,y-160*U,0,y); g.addColorStop(0,'rgba(220,235,255,0)'); g.addColorStop(1,'rgba(220,235,255,.3)'); c.strokeStyle=g; c.lineWidth=r*.9; c.beginPath(); c.moveTo(x,y-160*U); c.lineTo(x,y); c.stroke(); }
    c.fillStyle='rgba(210,230,255,.25)'; c.beginPath(); c.ellipse(x,y,r*.85,r,0,0,TAU); c.fill();
    c.fillStyle='rgba(255,255,255,.7)'; c.beginPath(); c.arc(x-r*.3,y-r*.35,r*.22,0,TAU); c.fill();
  }
  dim(c,.3);
  c.fillStyle='#0b0d12'; c.strokeStyle='#0b0d12';
  if(GLASS==='panes'){ c.lineWidth=26*U; c.strokeRect(0,0,W,H); c.lineWidth=16*U; c.beginPath(); c.moveTo(W/2,0); c.lineTo(W/2,H); c.moveTo(0,H*.2); c.lineTo(W,H*.2); c.moveTo(0,H*.8); c.lineTo(W,H*.8); c.stroke(); }
  else if(GLASS==='porthole'){ c.beginPath(); c.rect(-40,-40,W+80,H+80); c.ellipse(W/2,H/2,W*.56,H*.45,0,0,TAU,true); c.fill('evenodd'); c.strokeStyle='#8a7a55'; c.lineWidth=28*U; c.beginPath(); c.ellipse(W/2,H/2,W*.56,H*.45,0,0,TAU); c.stroke(); }
  else if(GLASS==='windshield'){ c.beginPath(); c.moveTo(0,H); c.lineTo(0,H*.88); c.quadraticCurveTo(W/2,H*.78,W,H*.88); c.lineTo(W,H); c.fill(); c.lineWidth=16*U; c.lineCap='round'; for(const px of [.2,.62]){ const a=-Math.PI/2+Math.sin(t*2.1)*.85; c.beginPath(); c.moveTo(W*px,H*.95); c.lineTo(W*px+Math.cos(a)*H*.28,H*.95+Math.sin(a)*H*.28); c.stroke(); } }
  else if(GLASS==='blinds'){ c.fillStyle='rgba(8,8,12,.55)'; for(let y=0;y<H;y+=150*U) c.fillRect(0,y+Math.sin(t*.7)*6*U,W,46*U); }
  const n=lineAt(t);
  const draw=(k,out)=>{
    const lay=LAY[k]; if(!lay) return;
    lay.words.forEach(q=>{
      const w=q.w, p=prog(t,w.s,.18); if(p<=0) return;
      if(!out) impact(c,W/2+q.x,H*(.47+POSY)+q.y,q.wd*.55,w,t,`rgba(${city[2][0]},.95)`);
      const h=hold(w,t), x=W/2+q.x+5*U*Math.sin(t*1.3+w.i)+h*3*U*Math.sin(t*47), y=H*(.47+POSY)+q.y+7*U*Math.sin(t*.9+w.i*.7)+out*out*H*(.47+POSY);
      c.save(); c.globalAlpha=1-out;
      const s=punch(w,t,2.6), on=live(w,t); c.translate(x,y-on*18*U); c.scale(s,s*(1+out*.8));
      c.save();
      c.shadowColor=`rgba(${city[2][0]},1)`; c.shadowBlur=(22+30*h+34*on)*U;
      fxText(c,w,t,lay.size,FACE,on>.3?pal.accent:'#ffffff','rgba(0,0,0,.45)'); c.restore();
      if(p<1){ glow(c,-q.wd/2+q.wd*p,0,55*U,'255,255,255',.7); }
      for(let d=0;d<3;d++){
        const id=w.i*9+d, age=t-w.s-.25-R(id)*.7; if(age<=0) continue;
        const len=Math.min(age*(40+70*R(id+1)),60+130*R(id+2))*U*(1+h)*(1+out*3), dx=(R(id+3)-.5)*q.wd;
        c.strokeStyle='rgba(235,245,255,.5)'; c.lineWidth=(3+3*R(id+4))*U; c.lineCap='round';
        c.beginPath(); c.moveTo(dx,lay.size*.32); c.lineTo(dx+3*U*Math.sin(len*.05),lay.size*.32+len); c.stroke();
        c.fillStyle='rgba(235,245,255,.75)'; c.beginPath(); c.arc(dx+3*U*Math.sin(len*.05),lay.size*.32+len,5*U,0,TAU); c.fill();
      }
      c.restore();
    });
  };
  if(n>0){ const out=prog(t,LINES[n].s-.25,.55); if(out<1) draw(n-1,out); }
  draw(n,0);
  if(n>0){ const q=prog(t,LINES[n].s-.3,.6); if(q>0&&q<1){ const x=-W*.4+W*1.8*eio(q); c.save(); c.translate(x,H*(.47+POSY)); c.rotate(.25); const g=c.createLinearGradient(-W*.25,0,W*.25,0); g.addColorStop(0,'rgba(255,255,255,0)'); g.addColorStop(.5,'rgba(255,255,255,.16)'); g.addColorStop(1,'rgba(255,255,255,0)'); c.fillStyle=g; c.fillRect(-W*.25,-H,W*.5,H*2); c.restore(); } }
  const fl=Math.floor(t/4.7), ft=t-fl*4.7;
  if(rain==='storm'&&ft<.35){ c.fillStyle=`rgba(220,235,255,${.35*(1-ft/.35)*(Math.sin(ft*60)>0?1:.3)})`; c.fillRect(0,0,W,H); }
  const gp=gapAt(t);
  if(gp){
    const pts=gapPath(t,gp,W/2,H*(.47+POSY),W*.2,H*(.47+POSY));
    c.globalAlpha=gp.k; c.shadowColor=`rgba(${city[2][0]},1)`; c.shadowBlur=30*U;
    stroke(c,pts,24*U,'rgba(235,245,255,.35)'); stroke(c,pts,9*U,'#ffffff'); c.shadowBlur=0;
    for(let i=6;i<pts.length;i+=14){ const len=Math.min(90,(pts.length-i)*2)*U*R(i); stroke(c,[pts[i],[pts[i][0],pts[i][1]+len]],4*U,'rgba(235,245,255,.6)'); c.fillStyle='#fff'; c.beginPath(); c.arc(pts[i][0],pts[i][1]+len,5*U,0,TAU); c.fill(); }
    if(pts.length) glow(c,...pts[pts.length-1],70*U,'255,255,255',.9);
  }
};
""")
