from presets._stage import preset, FLOW

PRESET = preset("rain-on-glass", "rain-on-glass", "sad", 510, {
    "city": ("City lights", ["blue-night", "amber", "neon", "teal"]),
    "rain": ("Rain", ["drizzle", "steady", "storm"]),
    "writing": ("Handwriting", ["script", "rounded", "serif"]),
}, FLOW + r"""
const CITY={'blue-night':['#050b1c','#14294a',['120,170,255','200,225,255','255,190,120']],amber:['#140a05','#3a2010',['255,180,80','255,220,160','255,90,60']],
  neon:['#0d0418','#2a0d45',['255,60,190','60,230,255','170,110,255']],teal:['#03121a','#0c3540',['80,230,220','180,255,240','255,200,110']]};
const city=CITY[opt('city',Object.keys(CITY),1)];
const rain=opt('rain',['drizzle','steady','storm'],2), RN={drizzle:120,steady:220,storm:380}[rain];
const FONT={script:"'Segoe Script','Dancing Script','Comic Sans MS',cursive",rounded:"'Trebuchet MS',Verdana,sans-serif",serif:"Georgia,'DejaVu Serif',serif"}[opt('writing',['script','rounded','serif'],3)];
const LAY=LINES.map(L=>layout(L,(TALL?168:150)*U,FONT,W*.82,TALL?5:3));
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
  const n=lineAt(t);
  const draw=(k,out)=>{
    const lay=LAY[k]; if(!lay) return;
    lay.words.forEach(q=>{
      const w=q.w, p=prog(t,w.s,.18); if(p<=0) return;
      if(!out) impact(c,W/2+q.x,H*.45+q.y,q.wd*.55,w,t,`rgba(${city[2][0]},.95)`);
      const h=hold(w,t), x=W/2+q.x+5*U*Math.sin(t*1.3+w.i)+h*3*U*Math.sin(t*47), y=H*.45+q.y+7*U*Math.sin(t*.9+w.i*.7)+out*out*H*.45;
      c.save(); c.globalAlpha=1-out;
      const s=punch(w,t,2.6), on=live(w,t); c.translate(x,y-on*18*U); c.scale(s,s*(1+out*.8));
      c.save();
      c.shadowColor=`rgba(${city[2][0]},1)`; c.shadowBlur=(22+30*h+34*on)*U;
      fxText(c,w,t,lay.size,FONT,on>.3?pal.accent:'#ffffff','rgba(0,0,0,.45)'); c.restore();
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
  if(n>0){ const q=prog(t,LINES[n].s-.3,.6); if(q>0&&q<1){ const x=-W*.4+W*1.8*eio(q); c.save(); c.translate(x,H*.45); c.rotate(.25); const g=c.createLinearGradient(-W*.25,0,W*.25,0); g.addColorStop(0,'rgba(255,255,255,0)'); g.addColorStop(.5,'rgba(255,255,255,.16)'); g.addColorStop(1,'rgba(255,255,255,0)'); c.fillStyle=g; c.fillRect(-W*.25,-H,W*.5,H*2); c.restore(); } }
  const fl=Math.floor(t/4.7), ft=t-fl*4.7;
  if(rain==='storm'&&ft<.35){ c.fillStyle=`rgba(220,235,255,${.35*(1-ft/.35)*(Math.sin(ft*60)>0?1:.3)})`; c.fillRect(0,0,W,H); }
  const gp=gapAt(t);
  if(gp){
    const pts=gapPath(t,gp,W/2,H*.45,W*.2,H*.45);
    c.globalAlpha=gp.k; c.shadowColor=`rgba(${city[2][0]},1)`; c.shadowBlur=30*U;
    stroke(c,pts,24*U,'rgba(235,245,255,.35)'); stroke(c,pts,9*U,'#ffffff'); c.shadowBlur=0;
    for(let i=6;i<pts.length;i+=14){ const len=Math.min(90,(pts.length-i)*2)*U*R(i); stroke(c,[pts[i],[pts[i][0],pts[i][1]+len]],4*U,'rgba(235,245,255,.6)'); c.fillStyle='#fff'; c.beginPath(); c.arc(pts[i][0],pts[i][1]+len,5*U,0,TAU); c.fill(); }
    if(pts.length) glow(c,...pts[pts.length-1],70*U,'255,255,255',.9);
  }
};
""")
