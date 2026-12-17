from presets._stage import preset, FLOW

PRESET = preset("fading-polaroids", "fading-polaroids", "sad", 520, {
    "table": ("Table", ["walnut", "slate", "linen", "midnight"]),
    "memories": ("Photo scenes", ["mixed", "sea", "mountains", "city"]),
    "fade": ("Old photos fade to", ["sepia", "grey", "bleached"]),
    "frame": ("Photo frame", ["polaroid", "film", "postcard", "stamp", "wooden"]),
    "stacking": ("Old photos", ["side-pile", "grid", "fan", "fall-away"]),
    "card": ("Word cards", ["paper", "tape-label", "ticket", "bare"]),
}, FLOW + r"""
const TABLE={walnut:['#2b1a10','#4a2e1c'],slate:['#171c22','#2c343d'],linen:['#8b7f6d','#b3a892'],midnight:['#0b0d1f','#1d2147']};
const table=TABLE[opt('table',Object.keys(TABLE),1)], mem=opt('memories',['mixed','sea','mountains','city'],2), fadeTo=opt('fade',['sepia','grey','bleached'],3);
const FONT=fontOf("'Segoe Script','Dancing Script','Comic Sans MS',cursive");
const FRAME=choose('frame',['polaroid','film','postcard','stamp','wooden'],26), STACK=choose('stacking',['side-pile','grid','fan','fall-away'],27), CARD=choose('card',['paper','tape-label','ticket','bare'],28);
const PW=Math.min(W*(TALL?.66:.5),H*(TALL?.4:.46)), PH=PW*.94, IW=PW*.88, IH=PW*.74;
const PY=TALL?H*.24:H*.3, LY=TALL?H*.65:H*.74;
const LAY=LINES.map(L=>arrange(layout(L,(TALL?150:122)*U,FONT,W*.84,TALL?4:2)));
const SKY=[['#ff9a76','#5b3a78'],['#8ec5ff','#e8f4ff'],['#1c2250','#c86b85'],['#ffd27a','#e2625a']];
function scene(c,n,t){
  const kind=mem==='mixed'?['sea','mountains','city','desert','forest','flowers'][Math.floor(R(n+4)*6)]:mem, sky=SKY[Math.floor(R(n+9)*SKY.length)];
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
  } else if(kind==='desert'){
    for(let l=0;l<3;l++){ c.fillStyle=['#d89a5b','#b97840','#8c552c'][l]; c.beginPath(); c.moveTo(-IW/2,IH/2); for(let x=-IW/2;x<=IW/2+10;x+=10) c.lineTo(x,IH*(.08+l*.13)+Math.sin(x*.012+l*2+n)*IH*.07); c.lineTo(IW/2,IH/2); c.fill(); }
  } else if(kind==='forest'){
    for(let i=0;i<26;i++){ const x=-IW/2+R(n*7+i)*IW, h=IH*(.18+.35*R(i+n)), sw=Math.sin(t*1.5+i)*5*U; c.fillStyle=i%2?'#14352c':'#1f4a38'; c.beginPath(); c.moveTo(x-h*.28,IH/2); c.lineTo(x+sw,IH/2-h); c.lineTo(x+h*.28,IH/2); c.fill(); }
  } else if(kind==='flowers'){
    c.fillStyle='#3d6b3a'; c.fillRect(-IW/2,IH*.12,IW,IH); for(let i=0;i<70;i++){ const x=-IW/2+R(n*3+i)*IW+Math.sin(t*2+i)*4*U, y=IH*.14+R(i+n*5)*IH*.34; c.fillStyle=['#ffd0e0','#fff1a8','#ff8fa3','#cdb4ff'][i%4]; c.beginPath(); c.arc(x,y,(5+9*(y/IH))*U,0,TAU); c.fill(); }
  } else {
    for(let i=0;i<14;i++){ const bw=IW/13, h=IH*(.18+.45*R(n*3+i)), x=-IW/2+i*IW/14; c.fillStyle='#171331'; c.fillRect(x,IH/2-h,bw,h);
      for(let k=0;k<12;k++){ if(Math.sin(t*1.7+i*3+k*5+n)>.2){ c.fillStyle='#ffd98a'; c.fillRect(x+bw*(.2+.4*(k%2)),IH/2-h+8*U+Math.floor(k/2)*h/7,bw*.18,h/18); } } }
  }
  for(let i=0;i<7;i++){ const x=mod(R(n+i*3)*IW+t*40*U,IW)-IW/2, y=-IH*.3+R(n+i*5)*IH*.25+Math.sin(t*4+i)*4*U; c.strokeStyle='rgba(20,15,30,.6)'; c.lineWidth=2.5*U; const f=Math.sin(t*9+i*2)*6*U; c.beginPath(); c.moveTo(x-9*U,y-f); c.lineTo(x,y); c.lineTo(x+9*U,y-f); c.stroke(); }
  c.restore();
}
function words(c,n,t,out){
  const lay=LAY[n];
  lay.words.forEach(q=>{
    const w=q.w; if(t<w.s) return;
    const on=live(w,t), h=hold(w,t), x=W/2+q.x, y=LY+POSY*H*.3+q.y, tilt=(R(w.i)-.5)*.14;
    if(!out) impact(c,x,y,q.wd*.55,w,t,'#fff3d0');
    c.save(); c.translate(x+h*4*U*Math.sin(t*50)+out*(R(w.i+2)-.5)*W*.9, y-on*22*U+out*out*H*.5);
    c.rotate(tilt+(1-eOut(prog(t,w.s,.28)))*(R(w.i+1)-.5)*1.4+out*(R(w.i+3)-.5)*3);
    const s=punch(w,t,3); c.scale(s,s); c.globalAlpha=prog(t,w.s,.08)*(1-out);
    if(CARD==='bare'){ fxText(c,w,t,lay.size,FONT,on>.3?'#ffd45c':'#ffffff','rgba(0,0,0,.6)'); c.restore(); return; }
    c.fillStyle='rgba(0,0,0,.4)'; c.fillRect(-q.wd/2-18*U+10*U,-lay.size*.6+14*U,q.wd+36*U,lay.size*1.16);
    c.fillStyle=on>.3?tintOf(w,'#ffd45c'):CARD==='tape-label'?'#efd9a0':CARD==='ticket'?'#ffd9d0':'#f7f3ea'; c.fillRect(-q.wd/2-18*U,-lay.size*.6,q.wd+36*U,lay.size*1.16);
    if(CARD==='ticket'){ c.strokeStyle='#8c3b2e'; c.lineWidth=4*U; c.setLineDash([10*U,8*U]); c.strokeRect(-q.wd/2-10*U,-lay.size*.5,q.wd+20*U,lay.size*.96); c.setLineDash([]); }
    fxText(c,w,t,lay.size,FONT,'#1d1410',null,true); c.restore();
  });
}
function photo(c,n,t,age){
  const L=LINES[n];
  c.fillStyle='rgba(0,0,0,.35)'; c.fillRect(-PW/2+18*U,-PH/2+22*U,PW,PH);
  c.fillStyle={polaroid:'#f7f3ea',film:'#141316',postcard:'#efe3c8',stamp:'#fbf7ee',wooden:'#6b4326'}[FRAME]; c.fillRect(-PW/2,-PH/2,PW,PH);
  if(FRAME==='film'){ c.fillStyle='#e9e4d8'; for(let i=0;i<10;i++){ c.fillRect(-PW/2+PW*(.04+i*.096),PH/2-PW*.09,PW*.045,PW*.05); } }
  else if(FRAME==='postcard'){ c.strokeStyle='#b0563f'; c.lineWidth=5*U; c.strokeRect(PW*.22,PH/2-PW*.14,PW*.16,PW*.1); c.beginPath(); for(let i=0;i<3;i++){ c.moveTo(-PW*.4,PH/2-PW*(.12-i*.04)); c.lineTo(PW*.05,PH/2-PW*(.12-i*.04)); } c.stroke(); }
  else if(FRAME==='stamp'){ c.fillStyle='rgba(0,0,0,.55)'; for(let i=0;i<=16;i++) for(const y of [-PH/2,PH/2]){ c.beginPath(); c.arc(-PW/2+i*PW/16,y,PW*.018,0,TAU); c.fill(); } }
  else if(FRAME==='wooden'){ c.strokeStyle='#d8b06a'; c.lineWidth=10*U; c.strokeRect(-PW*.47,-PH*.47,PW*.94,PH*.94); }
  c.save(); c.translate(0,-PH/2+PW*.06+IH/2);
  scene(c,n,t);
  const dev=prog(t,L.s-.2,1.1); if(dev<1){ c.fillStyle=`rgba(247,243,234,${1-eOut(dev)})`; c.fillRect(-IW/2,-IH/2,IW,IH); }
  if(age>0){
    c.globalCompositeOperation=fadeTo==='bleached'?'source-over':'color';
    c.globalAlpha=clamp(age)*(fadeTo==='bleached'?.65:1); c.fillStyle=fadeTo==='sepia'?'#9a7446':fadeTo==='grey'?'#808080':'#f3ecdd'; c.fillRect(-IW/2,-IH/2,IW,IH);
    c.globalCompositeOperation='source-over'; c.globalAlpha=1;
  }
  c.restore();
  c.save(); c.translate(0,-PH/2); c.rotate(-.04); c.fillStyle='rgba(240,225,170,.75)'; c.fillRect(-PW*.13,-PW*.035,PW*.26,PW*.07); c.restore();
}
HOOKS.stage=(c,t,pal)=>{
  grad(c,table[0],table[1]);
  c.strokeStyle='rgba(0,0,0,.16)'; c.lineWidth=3*U;
  for(let i=0;i<22;i++){ const y=mod(i*H/22+t*9*U,H); c.beginPath(); c.moveTo(0,y); c.bezierCurveTo(W*.3,y+22*U,W*.6,y-22*U,W,y+8*U); c.stroke(); }
  for(let i=0;i<6;i++){ const s=(70+80*R(i))*U, y=mod(R(i+1)*H+t*(14+18*R(i+2))*U,H+2*s)-s; c.save(); c.translate(R(i+3)*W+30*U*Math.sin(t+i),y); c.rotate(t*(R(i+4)-.5)*.8+i); c.scale(Math.cos(t*(.6+R(i+5))+i),1); c.globalAlpha=.16; c.fillStyle='#f7f3ea'; c.fillRect(-s/2,-s*.6,s,s*1.2); c.fillStyle='#4a4f63'; c.fillRect(-s*.42,-s*.52,s*.84,s*.75); c.restore(); }
  const n=lineAt(t), b=beatAt(t);
  c.save(); c.translate(W/2,PY); const z=1+.012*Math.sin(t*.5); c.scale(z,z);
  for(let k=Math.max(0,n-2);k<=n;k++){
    const L=LINES[k], next=LINES[k+1];
    const inQ=prog(t,L.s-.25,.55), outQ=next?eio(prog(t,next.s-.25,.9)):0;
    if(inQ<=0&&k>0) continue;
    const side=R(k+30)<.5?-1:1, e=k===0?1:eOut(inQ);
    const rest=(R(k+31)-.5)*.28;
    c.save();
    let ox=-side*W*(.22+.1*R(k+32)), oy=H*.2*(R(k+33)-.5), or=rest*1.4, os=.3;
    if(STACK==='grid'){ ox=((k%2)*2-1)*W*.27; oy=((Math.floor(k/2)%2)-.3)*H*.14; or=rest*.3; os=.5; }
    else if(STACK==='fan'){ ox=((k%5)-2)*W*.14; oy=Math.abs((k%5)-2)*H*.025; or=((k%5)-2)*.25; os=.35; }
    else if(STACK==='fall-away'){ ox=side*W*.2; oy=H*1.1; or=side*2.5; os=.2; }
    c.translate((1-e)*side*W*1.1+outQ*ox,(1-e)*-H*.25+outQ*oy+6*U*Math.sin(t*1.1+k));
    c.rotate((1-e)*side*2.2+rest*.35+outQ*or);
    const s=(1-os*outQ)*(1+.25*(1-e)); c.scale(s,s);
    photo(c,k,t,next?prog(t,next.s,2.2):0);
    c.restore();
  }
  c.restore();
  dim(c,.22);
  if(n>0){ const out=prog(t,LINES[n].s-.3,.45); if(out<1) words(c,n-1,t,out); }
  words(c,n,t,0);
  for(let i=0;i<3;i++) glow(c,mod(R(i+90)*W+t*(40+25*i)*U,W*1.6)-W*.3,H*(.15+.35*i),W*.45,['255,150,80','255,90,120','255,210,130'][i],.06);
  for(let i=0;i<40;i++){ const x=mod(R(i+100)*W+t*14*U*(R(i)-.3),W), y=mod(R(i+101)*H-t*(10+22*R(i+2))*U,H); c.fillStyle=`rgba(255,240,210,${.15+.35*Math.sin(t*2+i)**2})`; c.beginPath(); c.arc(x,y,(1+3*R(i+3))*U,0,TAU); c.fill(); }
  const gp=gapAt(t);
  if(gp){
    const pts=gapPath(t,gp,W/2,LY,W*.2,LY);
    c.globalAlpha=gp.k; c.setLineDash([22*U,18*U]); c.lineDashOffset=-t*60*U; stroke(c,pts,7*U,'#fff3d0'); c.setLineDash([]);
    if(pts.length>3){ const a=pts[pts.length-1], b=pts[pts.length-4]; c.translate(...a); c.rotate(Math.atan2(a[1]-b[1],a[0]-b[0])); const z=(70+8*Math.sin(t*6))*U;
      c.fillStyle='#ffffff'; c.beginPath(); c.moveTo(z,0); c.lineTo(-z,-z*.7); c.lineTo(-z*.5,0); c.fill();
      c.fillStyle='#d9d2c0'; c.beginPath(); c.moveTo(z,0); c.lineTo(-z,z*.7); c.lineTo(-z*.5,0); c.fill(); }
  }
};
""")
