from presets._stage import preset, FLOW

PRESET = preset("candlelight", "candlelight", "romantic", 540, {
    "wax": ("Candle wax", ["ivory", "rose", "burgundy", "lavender"]),
    "room": ("Room", ["warm-dark", "plum", "midnight"]),
    "arrangement": ("Candles", ["row", "cluster", "two-sides"]),
    "light": ("Light source", ["pillars", "tapers", "floating", "lanterns"]),
    "backdrop": ("Backdrop", ["plain", "window-moon", "curtains", "stars", "fairy-lights"]),
}, FLOW + r"""
const wax={ivory:['#efe0bd','#a8946c'],rose:['#e8a0a8','#93515f'],burgundy:['#8e2f3f','#4c1420'],lavender:['#b9a4d9','#67548c']}[opt('wax',['ivory','rose','burgundy','lavender'],1)];
const room={'warm-dark':['#0d0604','#2a1208'],plum:['#0e0412','#2c0f34'],midnight:['#030512','#101a3a']}[opt('room',['warm-dark','plum','midnight'],2)];
const arr=opt('arrangement',['row','cluster','two-sides'],3);
const FONT=fontOf("Georgia,'Palatino Linotype','DejaVu Serif',serif");
const KIND=choose('light',['pillars','tapers','floating','lanterns'],26), BACK=choose('backdrop',['plain','window-moon','curtains','stars','fairy-lights'],27);
const LAY=LINES.map(L=>arrange(layout(L,(TALL?170:150)*U,FONT,W*.82,TALL?5:3)));
const NC=TALL?9:13;
const CAN=[...Array(NC)].map((_,i)=>{
  const f=i/(NC-1);
  let x=W*(.05+.9*f), h=(70+150*R(i+2))*U;
  if(arr==='cluster'){ x=W*(.5+(f-.5)*.78); h=(60+220*(1-Math.abs(f-.5)*1.8)+60*R(i))*U; }
  if(arr==='two-sides'){ x=f<.5?W*(.04+f*.55):W*(.96-(1-f)*.55); h=(80+200*Math.abs(f-.5)*1.6)*U; }
  return {x,h,w:(44+34*R(i+5))*U,base:H-(12+60*R(i+8))*U};
});
function flame(c,x,y,s,t,i){
  const sway=Math.sin(t*7+i*3)*s*.14+Math.sin(t*13+i)*s*.07, hh=s*(1+.14*Math.sin(t*11+i*5));
  glow(c,x,y-hh*.5,s*4.2,'255,150,50',.2+.05*Math.sin(t*9+i));
  const shape=(k,col)=>{ c.fillStyle=col; c.beginPath(); c.moveTo(x,y); c.bezierCurveTo(x+s*.45*k,y-hh*.1*k,x+s*.3*k+sway,y-hh*.7*k,x+sway*1.6,y-hh*1.5*k); c.bezierCurveTo(x-s*.3*k+sway,y-hh*.7*k,x-s*.45*k,y-hh*.1*k,x,y); c.fill(); };
  shape(1,'rgba(255,120,30,.9)'); shape(.68,'#ffc34d'); shape(.36,'#fff6d8');
}
HOOKS.stage=(c,t,pal)=>{
  grad(c,room[0],room[1]);
  const b=beatAt(t), n=lineAt(t);
  if(BACK==='window-moon'){ const wx=W*.5, wy=H*.3, ww=W*.64, wh=H*.4; c.fillStyle='rgba(60,90,160,.28)'; box(c,wx-ww/2,wy-wh/2,ww,wh,ww/2); c.fill(); glow(c,wx+ww*.2,wy-wh*.2,200*U,'220,230,255',.45); c.strokeStyle='rgba(0,0,0,.6)'; c.lineWidth=18*U; c.stroke(); c.beginPath(); c.moveTo(wx,wy-wh/2); c.lineTo(wx,wy+wh/2); c.moveTo(wx-ww/2,wy); c.lineTo(wx+ww/2,wy); c.stroke(); }
  else if(BACK==='curtains'){ for(const s of [0,1]) for(let i=0;i<5;i++){ const x=s?W-i*W*.05:i*W*.05, sw=Math.sin(t*.8+i)*18*U; c.strokeStyle=i%2?'rgba(120,20,40,.55)':'rgba(70,10,28,.7)'; c.lineWidth=W*.055; c.beginPath(); c.moveTo(x,-20); c.quadraticCurveTo(x+sw,H*.5,x-sw,H+20); c.stroke(); } }
  else if(BACK==='stars'){ for(let i=0;i<90;i++) glow(c,R(i+200)*W,R(i+201)*H*.7,(5+9*R(i+202))*U,'255,250,230',.4+.5*Math.sin(t*2+i)**2); }
  else if(BACK==='fairy-lights'){ for(let l=0;l<3;l++){ const y0=H*(.06+.07*l), f=x=>y0+Math.sin(x/W*Math.PI*(2+l))*50*U+Math.sin(t+l)*8*U; c.strokeStyle='rgba(0,0,0,.6)'; c.lineWidth=3*U; c.beginPath(); for(let x=0;x<=W;x+=20) c.lineTo(x,f(x)); c.stroke(); for(let x=30*U;x<W;x+=90*U) glow(c,x,f(x)+14*U,28*U,['255,200,120','255,140,160','150,210,255'][Math.floor(x/(90*U))%3],.6+.4*Math.sin(t*3+x)); } }
  if(KIND==='floating'){ c.fillStyle='rgba(10,30,60,.55)'; c.fillRect(0,H*.74,W,H*.26); c.strokeStyle='rgba(255,190,110,.22)'; c.lineWidth=3*U; for(let i=0;i<22;i++){ const y=H*.75+i*H*.012; c.beginPath(); for(let x=0;x<=W;x+=30) c.lineTo(x,y+Math.sin(x*.02+t*2+i)*5*U); c.stroke(); } }
  for(let i=0;i<14;i++){ const x=mod(R(i+40)*W+t*(R(i)-.5)*34*U,W), y=mod(R(i+41)*H-t*(12+25*R(i+1))*U,H); glow(c,x,y,(20+60*R(i+2))*U*1,'255,170,80',.07); }
  c.save(); c.translate(W/2,H/2); const z=1.01+.008*Math.sin(t*.45); c.scale(z,z); c.translate(-W/2,-H/2);
  glow(c,W/2,H*.9,H*.75,'255,140,50',.2+.05*Math.sin(t*8)+.06*b);
  CAN.forEach((k,i)=>{
    if(KIND==='floating'){ const x=k.x+Math.sin(t*.5+i)*30*U, y=H*(.77+.18*R(i+210))+Math.sin(t*1.6+i*2)*9*U; glow(c,x,y,110*U,'255,160,60',.3); c.fillStyle=wax[1]; c.beginPath(); c.ellipse(x,y+14*U,52*U,20*U,0,0,TAU); c.fill(); c.fillStyle=wax[0]; c.beginPath(); c.ellipse(x,y,48*U,17*U,0,0,TAU); c.fill(); flame(c,x,y-4*U,28*U,t,i); return; }
    if(KIND==='lanterns'){ const u=mod(t*(.025+.02*R(i))+R(i+211),1), x=k.x+Math.sin(t*.7+i)*40*U, y=H*1.1-u*H*1.25, s=(48+40*R(i+212))*U; glow(c,x,y,s*3,'255,150,60',.35); c.fillStyle=wax[0]; c.globalAlpha=.85; c.beginPath(); c.moveTo(x-s*.55,y-s*.8); c.quadraticCurveTo(x,y-s*1.25,x+s*.55,y-s*.8); c.lineTo(x+s*.38,y+s*.6); c.lineTo(x-s*.38,y+s*.6); c.fill(); c.globalAlpha=1; flame(c,x,y+s*.55,s*.3,t,i); return; }
    const top=k.base-k.h;
    if(KIND==='tapers'){ const tw=k.w*.34; c.fillStyle=wax[0]; box(c,k.x-tw/2,top,tw,k.h,8*U); c.fill(); c.fillStyle='#b8913f'; c.fillRect(k.x-tw*.9,top+k.h*.72,tw*1.8,20*U); c.fillRect(k.x-tw*.3,top+k.h*.72,tw*.6,H); c.strokeStyle='#21140c'; c.lineWidth=4*U; c.beginPath(); c.moveTo(k.x,top); c.lineTo(k.x,top-14*U); c.stroke(); flame(c,k.x,top-10*U,30*U,t,i); return; }
    const g=c.createLinearGradient(k.x-k.w/2,0,k.x+k.w/2,0); g.addColorStop(0,wax[1]); g.addColorStop(.45,wax[0]); g.addColorStop(1,wax[1]);
    c.fillStyle=g; box(c,k.x-k.w/2,top,k.w,H-top+40,12*U); c.fill();
    c.fillStyle=wax[0]; c.beginPath(); c.ellipse(k.x,top,k.w/2,k.w*.16,0,0,TAU); c.fill();
    for(let d=0;d<3;d++){ const u=mod(t*(.1+.07*R(i*3+d))+R(i+d*5),1), dx=(R(i*7+d)-.5)*k.w*.85; c.beginPath(); c.ellipse(k.x+dx,top+u*u*k.h*.8,5*U,(7+9*u)*U,0,0,TAU); c.fill(); }
    c.strokeStyle='#21140c'; c.lineWidth=4*U; c.beginPath(); c.moveTo(k.x,top); c.lineTo(k.x,top-14*U); c.stroke();
    flame(c,k.x,top-10*U,(26+12*R(i+9))*U*1,t,i);
  });
  dim(c,.3);
  const draw=(k,out)=>{
    const lay=LAY[k];
    lay.words.forEach(q=>{
      const w=q.w, h=hold(w,t), x=W/2+q.x, y=H*((TALL?.4:.38)+POSY)+q.y;
      const can=CAN[Math.floor(R(w.i+60)*NC)], fx=can.x, fy=can.base-can.h-30*U;
      const q0=prog(t,w.s-.45,.45);
      if(q0>0&&q0<1&&!out){ for(let j=0;j<9;j++){ const e=eio(clamp(q0-j*.035)); const px=fx+(x-fx)*e+Math.sin(e*9+w.i+j)*50*U*(1-e), py=fy+(y-fy)*e-Math.sin(Math.PI*e)*120*U; glow(c,px,py,(30-j*2.6)*U,'255,190,90',.9-j*.09); } }
      const p=prog(t,w.s,.4); if(p<=0) return;
      const age=t-w.s, on=live(w,t);
      if(!out){ impact(c,x,y,q.wd*.55,w,t,'#ffcf7a'); if(on>0) glow(c,x,y,q.wd*.9+120*U,'255,170,70',.4*on); }
      if(age<.8){ for(let j=0;j<22;j++){ const a=R(w.i*31+j)*TAU, sp=(90+320*R(w.i+j*3))*U, d=sp*age*(1-age*.45); glow(c,x+Math.cos(a)*d,y+Math.sin(a)*d+140*U*age*age,11*U,'255,200,100',1-age/.8); } }
      const fl=1+.02*Math.sin(t*14+w.i*2);
      c.save(); c.translate(x+h*4*U*Math.sin(t*44),y+6*U*Math.sin(t*1.6+w.i*.8)-eOut(out)*(330+260*R(w.i))*U+(1-eOut(p))*36*U);
      c.rotate(out*(R(w.i+1)-.5)*.7); const s=punch(w,t,2.8)*fl; c.translate(0,-on*22*U); c.scale(s,s); c.globalAlpha=clamp(p*2.5)*(1-out)**2;
      glow(c,0,0,q.wd*.75+70*U,'255,150,60',(t<w.e?.42:.16)+.2*h);
      c.shadowColor='#ff9a3c'; c.shadowBlur=((t<w.e?34:14)+30*h)*U;
      fxText(c,w,t,lay.size,FONT,t<w.e?'#ffffff':'#f2c987'); c.restore();
      const up=h>0?16:(t<w.e?5:2);
      for(let j=0;j<up;j++){ const u=mod(t*(.7+R(j+w.i))+R(j*3+w.i),1); c.globalAlpha=(1-u)*(1-out)*clamp(p*2); glow(c,x+(R(j+w.i*5)-.5)*q.wd+Math.sin(t*5+j)*12*U,y-lay.size*.35-u*(90+120*h)*U,10*U,'255,190,90',.95); c.globalAlpha=1; }
      if(out>0){ for(let j=0;j<5;j++) glow(c,x+(R(j+w.i)-.5)*q.wd+Math.sin(out*5+j)*40*U,y-out*(150+90*j)*U,(30+70*out)*U,'190,180,190',.3*(1-out)); }
    });
  };
  if(n>0){ const out=prog(t,LINES[n].s-.45,.55); if(out<1) draw(n-1,out); }
  draw(n,0);
  if(n+1<LINES.length&&t>LINES[n+1].s-.5) draw(n+1,0);
  c.restore();
  const gp=gapAt(t);
  if(gp){
    const pts=gapPath(t,gp,W/2,H*.36,W*.2,H*.36);
    pts.forEach((q,i)=>{ const age=(pts.length-i)/pts.length, j=Math.sin(t*5+i)*9*U*age; c.globalAlpha=gp.k*(1-age*.6); glow(c,q[0]+j,q[1]+j,(14+12*(1-age)+6*R(i))*U,'255,190,90',.95); });
    c.globalAlpha=gp.k; if(pts.length){ const h2=pts[pts.length-1]; glow(c,...h2,110*U,'255,220,150',.9); flame(c,h2[0],h2[1]+20*U,34*U,t,3); }
  }
};
""")
