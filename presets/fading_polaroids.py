from presets._stage import preset, FLOW

PRESET = preset("fading-polaroids", "fading-polaroids", "sad", 520, {
    "table": ("Table", ["walnut", "slate", "linen", "midnight"]),
    "memories": ("Photo scenes", ["mixed", "sea", "mountains", "city"]),
    "fade": ("Old photos fade to", ["sepia", "grey", "bleached"]),
}, FLOW + r"""
const TABLE={walnut:['#2b1a10','#4a2e1c'],slate:['#171c22','#2c343d'],linen:['#8b7f6d','#b3a892'],midnight:['#0b0d1f','#1d2147']};
const table=TABLE[opt('table',Object.keys(TABLE),1)], mem=opt('memories',['mixed','sea','mountains','city'],2), fadeTo=opt('fade',['sepia','grey','bleached'],3);
const FONT="'Segoe Script','Dancing Script','Comic Sans MS',cursive";
const PW=Math.min(W*.84,H*(TALL?.6:.56)), PH=PW*1.24, IW=PW*.88, IH=PW*.74;
const LAY=LINES.map(L=>layout(L,PW*.095,FONT,IW,3));
const SKY=[['#ff9a76','#5b3a78'],['#8ec5ff','#e8f4ff'],['#1c2250','#c86b85'],['#ffd27a','#e2625a']];
function scene(c,n,t){
  const kind=mem==='mixed'?['sea','mountains','city'][Math.floor(R(n+4)*3)]:mem, sky=SKY[Math.floor(R(n+9)*SKY.length)];
  c.save(); c.beginPath(); c.rect(-IW/2,-IH/2,IW,IH); c.clip();
  const g=c.createLinearGradient(0,-IH/2,0,IH/2); g.addColorStop(0,sky[0]); g.addColorStop(1,sky[1]); c.fillStyle=g; c.fillRect(-IW/2,-IH/2,IW,IH);
  const sx=(R(n+2)-.5)*IW*.6, sy=-IH*.12+Math.sin(t*.25+n)*IH*.04;
  glow(c,sx,sy,IH*.4,'255,240,200',.8); c.fillStyle='#fff3d0'; c.beginPath(); c.arc(sx,sy,IH*.09,0,TAU); c.fill();
  c.fillStyle='rgba(255,255,255,.45)';
  for(let i=0;i<4;i++){ const x=mod(R(n*5+i)*IW+t*(12+i*7)*U,IW*1.4)-IW*.7, y=-IH*.4+i*IH*.08; for(let j=0;j<4;j++){ c.beginPath(); c.ellipse(x+j*IW*.035,y+(j%2)*IH*.012,IW*.055,IH*.028,0,0,TAU); c.fill(); } }
  if(kind==='sea'){
    for(let l=0;l<6;l++){ c.fillStyle=`rgba(${20+l*6},${50+l*10},${90+l*12},.85)`; c.beginPath(); c.moveTo(-IW/2,IH/2);
      for(let x=-IW/2;x<=IW/2+10;x+=10) c.lineTo(x,IH*(.08+l*.07)+Math.sin(x*.03+t*(1.4+l*.3)+l)*IH*.018);
      c.lineTo(IW/2,IH/2); c.fill(); }
  } else if(kind==='mountains'){
    for(let l=0;l<3;l++){ c.fillStyle=['#5d4a72','#3d3456','#221f38'][l]; c.beginPath(); c.moveTo(-IW/2,IH/2);
      for(let i=0;i<=8;i++) c.lineTo(-IW/2+i*IW/8,IH*(-.02+l*.14)+(i%2?-1:1)*IH*.11*R(n*11+l*9+i));
      c.lineTo(IW/2,IH/2); c.fill(); }
  } else {
    for(let i=0;i<14;i++){ const bw=IW/13, h=IH*(.18+.45*R(n*3+i)), x=-IW/2+i*IW/14; c.fillStyle='#171331'; c.fillRect(x,IH/2-h,bw,h);
      for(let k=0;k<12;k++){ if(Math.sin(t*1.7+i*3+k*5+n)>.2){ c.fillStyle='#ffd98a'; c.fillRect(x+bw*(.2+.4*(k%2)),IH/2-h+8*U+Math.floor(k/2)*h/7,bw*.18,h/18); } } }
  }
  for(let i=0;i<7;i++){ const x=mod(R(n+i*3)*IW+t*40*U,IW)-IW/2, y=-IH*.3+R(n+i*5)*IH*.25+Math.sin(t*4+i)*4*U; c.strokeStyle='rgba(20,15,30,.6)'; c.lineWidth=2.5*U; const f=Math.sin(t*9+i*2)*6*U; c.beginPath(); c.moveTo(x-9*U,y-f); c.lineTo(x,y); c.lineTo(x+9*U,y-f); c.stroke(); }
  c.restore();
}
function photo(c,n,t,age){
  const lay=LAY[n], L=LINES[n];
  c.fillStyle='rgba(0,0,0,.35)'; c.fillRect(-PW/2+18*U,-PH/2+22*U,PW,PH);
  c.fillStyle='#f7f3ea'; c.fillRect(-PW/2,-PH/2,PW,PH);
  c.save(); c.translate(0,-PH/2+PW*.06+IH/2);
  scene(c,n,t);
  const dev=prog(t,L.s-.2,1.1); if(dev<1){ c.fillStyle=`rgba(247,243,234,${1-eOut(dev)})`; c.fillRect(-IW/2,-IH/2,IW,IH); }
  if(age>0){
    c.globalCompositeOperation=fadeTo==='bleached'?'source-over':'color';
    c.globalAlpha=clamp(age)*(fadeTo==='bleached'?.65:1); c.fillStyle=fadeTo==='sepia'?'#9a7446':fadeTo==='grey'?'#808080':'#f3ecdd'; c.fillRect(-IW/2,-IH/2,IW,IH);
    c.globalCompositeOperation='source-over'; c.globalAlpha=1;
  }
  c.restore();
  const cy=-PH/2+PW*.06+IH+(PH-PW*.06-IH)/2;
  lay.words.forEach(q=>{
    const w=q.w, p=prog(t,w.s,.32); if(p<=0) return;
    const h=hold(w,t);
    c.save(); c.globalAlpha=clamp(p*3)*(1-.45*clamp(age)); c.translate(q.x+h*3*U*Math.sin(t*50),cy+q.y+(1-eOut(p))*60*U);
    c.rotate((1-eOut(p))*(R(w.i)-.5)*.9); const s=eBack(p)*(1+.22*h); c.scale(s,s);
    if(t<w.e){ c.fillStyle='rgba(255,205,90,.55)'; box(c,-q.wd/2-8*U,-lay.size*.1,(q.wd+16*U)*prog(t,w.s,Math.max(.1,w.e-w.s)),lay.size*.55,8*U); c.fill(); }
    txt(c,w.w,0,0,lay.size,FONT,'#2a211c'); c.restore();
  });
  c.save(); c.translate(0,-PH/2); c.rotate(-.04); c.fillStyle='rgba(240,225,170,.75)'; c.fillRect(-PW*.13,-PW*.035,PW*.26,PW*.07); c.restore();
}
HOOKS.stage=(c,t,pal)=>{
  grad(c,table[0],table[1]);
  c.strokeStyle='rgba(0,0,0,.16)'; c.lineWidth=3*U;
  for(let i=0;i<22;i++){ const y=mod(i*H/22+t*9*U,H); c.beginPath(); c.moveTo(0,y); c.bezierCurveTo(W*.3,y+22*U,W*.6,y-22*U,W,y+8*U); c.stroke(); }
  for(let i=0;i<14;i++){ const s=(70+80*R(i))*U, y=mod(R(i+1)*H+t*(35+50*R(i+2))*U,H+2*s)-s; c.save(); c.translate(R(i+3)*W+30*U*Math.sin(t+i),y); c.rotate(t*(R(i+4)-.5)*.8+i); c.scale(Math.cos(t*(.6+R(i+5))+i),1); c.globalAlpha=.28; c.fillStyle='#f7f3ea'; c.fillRect(-s/2,-s*.6,s,s*1.2); c.fillStyle='#4a4f63'; c.fillRect(-s*.42,-s*.52,s*.84,s*.75); c.restore(); }
  const n=lineAt(t), b=beatAt(t);
  c.save(); c.translate(W/2,H/2); const z=1+.02*b+.025*Math.sin(t*.5); c.scale(z,z); c.rotate(.012*Math.sin(t*.37));
  for(let k=Math.max(0,n-3);k<=n;k++){
    const L=LINES[k], next=LINES[k+1];
    const inQ=prog(t,L.s-.25,.55), outQ=next?eio(prog(t,next.s-.25,.9)):0;
    if(inQ<=0&&k>0) continue;
    const side=R(k+30)<.5?-1:1, e=k===0?1:eOut(inQ);
    const rest=(R(k+31)-.5)*.28;
    c.save();
    c.translate((1-e)*side*W*1.1-outQ*side*W*(.22+.1*R(k+32)),(1-e)*-H*.25+outQ*H*(.2*(R(k+33)-.5))+6*U*Math.sin(t*1.1+k));
    c.rotate((1-e)*side*2.2+rest*.35+outQ*rest*1.4);
    const s=(1-.3*outQ)*(1+.25*(1-e)); c.scale(s,s);
    photo(c,k,t,next?prog(t,next.s,2.2):0);
    c.restore();
  }
  c.restore();
  for(let i=0;i<3;i++) glow(c,mod(R(i+90)*W+t*(40+25*i)*U,W*1.6)-W*.3,H*(.15+.35*i),W*.45,['255,150,80','255,90,120','255,210,130'][i],.13+.05*Math.sin(t+i*2));
  for(let i=0;i<110;i++){ const x=mod(R(i+100)*W+t*14*U*(R(i)-.3),W), y=mod(R(i+101)*H-t*(10+22*R(i+2))*U,H); c.fillStyle=`rgba(255,240,210,${.15+.35*Math.sin(t*2+i)**2})`; c.beginPath(); c.arc(x,y,(1+3*R(i+3))*U,0,TAU); c.fill(); }
};
""")
