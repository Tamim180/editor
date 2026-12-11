JS = r"""
(()=>{
const SOFT=['romantic','sad','chill'].includes(D.category), DARK=D.category==='dark';
const R=(si,i)=>rnd((D.seed%9973)*2.11+SE[si].key*.53+i*23.7);
const V=i=>rnd((D.seed%9973)*3.07+i*41.9);
const pick=(a,v)=>a[Math.floor(v*a.length)%a.length];
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SCENES=SOFT?['bokeh','dust','ribbons','glow','arcs','none']
  :DARK?['dust','streaks','arcs','grid','glow','none']
  :['shapes','streaks','grid','arcs','ribbons','glow','frame','dust','none'];
const MOVES=SOFT?['rise','sink','swell','side','none']:['rise','sink','swell','side','twist','flip','drop','none'];
const CAMS=['none','drift','breathe','roll','slide'];
const scene=SE.map((s,i)=>pick(SCENES,R(i,1))), move=SE.map((s,i)=>pick(MOVES,R(i,2))), cams=SE.map((s,i)=>pick(CAMS,R(i,3)));
VAR.background=(ctx,t)=>{
  const si=secAt(t), P=SE[si].pal, kind=scene[si], n=Math.floor(10+40*R(si,4)), sp=.4+1.4*R(si,5), dir=R(si,6)>.5?1:-1;
  const col=R(si,7)>.5?P.accent:P.text, ox=D.seed%89;
  const wrap=(v,m)=>((v%m)+m)%m;
  ctx.save(); ctx.strokeStyle=col; ctx.fillStyle=col; ctx.lineCap='round';
  if(kind==='bokeh'||kind==='dust') for(let i=0;i<(kind==='dust'?n*3:n/2);i++){
    const r=kind==='dust'?1+3*rnd(i+4):18+70*rnd(i+4);
    ctx.globalAlpha=kind==='dust'?.2+.3*rnd(i):.06+.08*rnd(i);
    ctx.beginPath(); ctx.arc(wrap(rnd(i+ox)*W+30*Math.sin(t*.5+i),W),wrap(rnd(i+9+ox)*H-dir*t*sp*(10+30*rnd(i)),H),r,0,TAU); ctx.fill();}
  if(kind==='streaks'){ const a=(R(si,8)-.5)*1.4; ctx.translate(W/2,H/2); ctx.rotate(a);
    for(let i=0;i<n;i++){const x=wrap(rnd(i+ox)*W*1.6+dir*t*sp*(200+400*rnd(i)),W*1.6)-W*.8, y=(rnd(i+7+ox)-.5)*H*1.5;
      ctx.globalAlpha=.1+.18*rnd(i+3); ctx.lineWidth=1+3*rnd(i+5); ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+60+200*rnd(i+2),y); ctx.stroke();}}
  if(kind==='shapes'){ const sides=pick([3,4,5,6],R(si,9)); ctx.lineWidth=3;
    for(let i=0;i<n/2;i++){const x=rnd(i+ox)*W, y=wrap(rnd(i+5+ox)*H-dir*t*sp*25,H), r=14+50*rnd(i+2), a=t*(rnd(i)-.5)*1.5;
      ctx.globalAlpha=.14+.16*rnd(i+3); ctx.beginPath();
      for(let j=0;j<=sides;j++){const q=a+j/sides*TAU; ctx.lineTo(x+Math.cos(q)*r,y+Math.sin(q)*r);} ctx.stroke();}}
  if(kind==='grid'){ const gap=70+90*R(si,9), o=wrap(t*sp*30*dir,gap); ctx.lineWidth=1.5; ctx.globalAlpha=.12;
    ctx.beginPath(); for(let x=o;x<W;x+=gap){ctx.moveTo(x,0); ctx.lineTo(x,H);} for(let y=o;y<H;y+=gap){ctx.moveTo(0,y); ctx.lineTo(W,y);} ctx.stroke();}
  if(kind==='arcs'){ const x=W*R(si,9), y=H*R(si,10); ctx.lineWidth=2+3*R(si,11);
    for(let i=1;i<=7;i++){const a=t*sp*(i%2?.3:-.2)+i; ctx.globalAlpha=.2-.018*i; ctx.beginPath(); ctx.arc(x,y,i*90,a,a+TAU*(.25+.5*rnd(i+ox))); ctx.stroke();}}
  if(kind==='ribbons'){ const base=H*(.2+.6*R(si,9)); ctx.lineWidth=2;
    for(let j=0;j<5;j++){ctx.globalAlpha=.18-.025*j; ctx.beginPath();
      for(let x=0;x<=W;x+=24) ctx.lineTo(x,base+j*28+(40+90*R(si,10))*Math.sin(x*(.003+.004*R(si,11))+t*sp*dir+j*.5)); ctx.stroke();}}
  if(kind==='glow') for(let i=0;i<2;i++){const x=W*(i?R(si,9):R(si,10))+90*Math.sin(t*sp*.5+i), y=H*(i?R(si,11):R(si,12)), r=H*(.35+.3*rnd(i+ox));
    const g=ctx.createRadialGradient(x,y,0,x,y,r); g.addColorStop(0,rgba(P.accent,.22)); g.addColorStop(1,rgba(P.accent,0)); ctx.fillStyle=g; ctx.fillRect(0,0,W,H);}
  if(kind==='frame'){ const m=40+50*R(si,9), L=80+160*R(si,10)+20*Math.sin(t*2); ctx.lineWidth=5; ctx.globalAlpha=.5;
    [[m,m,1,1],[W-m,m,-1,1],[m,H-m,1,-1],[W-m,H-m,-1,-1]].forEach(c=>{ctx.beginPath(); ctx.moveTo(c[0]+L*c[2],c[1]); ctx.lineTo(c[0],c[1]); ctx.lineTo(c[0],c[1]+L*c[3]); ctx.stroke();});}
  ctx.restore();
};
VAR.word=(st,k,t)=>{
  const q=1-eOut(clamp((t-k.start)/.35)), side=k.seed%2?1:-1;
  switch(move[k.sec]){
    case 'rise': st.y+=q*90; break; case 'sink': st.y-=q*90; break; case 'side': st.x+=q*140*side; break;
    case 'swell': st.sc*=1-.45*q; break; case 'twist': st.rot+=q*28*side; break;
    case 'flip': st.scx=(st.scx||1)*(1-.9*q); break; case 'drop': st.y-=q*q*220; st.sc*=1+.3*q; break;
  }
};
VAR.camera=(cam,t)=>{
  const si=secAt(t), p=V(si)*6;
  switch(cams[si]){
    case 'drift': cam.x+=18*Math.sin(t*.23+p); cam.y+=12*Math.cos(t*.19+p); break;
    case 'breathe': cam.zoom*=1+.025*Math.sin(t*.9+p); break;
    case 'roll': cam.rotate+=1.4*Math.sin(t*.28+p); break;
    case 'slide': cam.x+=(V(si+5)>.5?1:-1)*Math.min(t-SE[si].start,8)*5; break;
  }
};
})();
"""
