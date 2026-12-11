PRESET = {
    "name": "blood-moon",
    "code": "blood-moon",
    "category": "dark",
    "order": 210,
    "palettes": [
        {"bg1": "#050001", "bg2": "#1f0206", "text": "#f4e9e9", "accent": "#c1121f"},
        {"bg1": "#030000", "bg2": "#170308", "text": "#ffffff", "accent": "#a4161a"},
        {"bg1": "#070100", "bg2": "#240a02", "text": "#fff0e4", "accent": "#d9480f"},
        {"bg1": "#040006", "bg2": "#16031c", "text": "#f6eaff", "accent": "#9d174d"},
    ],
    "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "zoom", "slam", "pop", "drop", "letters"], 3),
    "paths": ["fly", "lightning", "spiral", "curve"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": 1.15,
    "js": r"""
const V=i=>rnd((D.seed%9973)*1.37+i*17.31);
const pick=(a,i)=>a[Math.floor(V(i)*a.length)%a.length];
const between=(a,b,i)=>a+(b-a)*V(i);
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SV=(si,i)=>rnd((D.seed%9973)*1.37+SE[si].key*.77+i*31.7);
if(!MANUAL_FX){
  T.forEach(k=>{k.emph=false; k.ring=k.ring&&k.seed%4===0; k.underline=k.underline&&k.seed%3===0; if(k.seed%3) k.burstT=null;});
  SE.forEach((s,si)=>{
    const q=(a,i)=>a[Math.floor(SV(si,i)*a.length)%a.length];
    s.fx.trans=q(['none','none','zoom'],1); s.fx.cam.shake=0; s.fx.cam.tilt=q([0,0,-2,2],2);
    s.fx.overlay=q(['none','grain','light','scan'],3); s.fx.exit=q(['fade','blur','slide-down','slide-up','zoom-out'],4);
    s.fx.decor.shape=q(['none','none','dot','line','ring'],5); s.fx.decor.n=Math.min(s.fx.decor.n,14); s.fx.decor.alpha=.25;
    s.fx.burst=q(['spark','ring','petal','circle'],6); s.fx.text.skew=0;
  });
}

const shape=pick(['eclipse','crescent','full','rings','rays'],1), flow=pick(['rise','fall','drift','swirl'],2);
const embers=Math.floor(between(30,130,3));
HOOKS.background=(ctx,t,pal)=>{
  const si=secAt(t);
  const x=W*(.15+.7*SV(si,11)), y=H*(.22+.5*SV(si,12)), R=H*(.13+.22*SV(si,13))*(1+.015*Math.sin(t*1.6));
  ctx.save();
  const g=ctx.createRadialGradient(x,y,R*.8,x,y,R*between(1.6,2.8,4));
  g.addColorStop(0,rgba(pal.accent,between(.3,.6,5))); g.addColorStop(1,rgba(pal.accent,0));
  ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  if(shape==='rays'){
    ctx.strokeStyle=pal.accent; ctx.lineWidth=3;
    for(let i=0;i<40;i++){const a=i/40*TAU+t*.06, r2=R*(1.25+.7*rnd(i+D.seed%97)+.1*Math.sin(t*2+i));
      ctx.globalAlpha=.35; ctx.beginPath(); ctx.moveTo(x+Math.cos(a)*R,y+Math.sin(a)*R); ctx.lineTo(x+Math.cos(a)*r2,y+Math.sin(a)*r2); ctx.stroke();}
    ctx.globalAlpha=1;
  }
  ctx.fillStyle=shape==='full'?pal.accent:pal.bg1; ctx.globalAlpha=shape==='full'?.55:1;
  ctx.beginPath(); ctx.arc(x,y,R,0,TAU); ctx.fill(); ctx.globalAlpha=1;
  ctx.strokeStyle=pal.accent; ctx.lineWidth=between(2,8,6); ctx.shadowColor=pal.accent; ctx.shadowBlur=40; ctx.stroke();
  ctx.shadowBlur=0;
  if(shape==='crescent'){ctx.save(); ctx.clip(); ctx.fillStyle=pal.accent; ctx.fillRect(x-R,y-R,2*R,2*R);
    ctx.fillStyle=pal.bg1; ctx.beginPath(); ctx.arc(x+R*(SV(si,14)>.5?.4:-.4),y-R*.2,R,0,TAU); ctx.fill(); ctx.restore();}
  if(shape==='full') for(let i=0;i<14;i++){const a=rnd(i+D.seed%89)*TAU, d=R*.75*Math.sqrt(rnd(i+31));
    ctx.fillStyle='rgba(0,0,0,.28)'; ctx.beginPath(); ctx.arc(x+Math.cos(a)*d,y+Math.sin(a)*d,R*(.04+.11*rnd(i+7)),0,TAU); ctx.fill();}
  if(shape==='rings'){ctx.lineWidth=2; for(let i=0;i<3;i++){const p=(t*.18+i/3)%1; ctx.globalAlpha=.6*(1-p); ctx.beginPath(); ctx.arc(x,y,R*(1+1.6*p),0,TAU); ctx.stroke();}}
  ctx.fillStyle=pal.accent;
  for(let i=0;i<embers;i++){
    const a=(t*(30+80*rnd(i))+rnd(i+7+D.seed%97)*H)%H;
    let px=rnd(i+1+D.seed%89)*W+20*Math.sin(t+i), py=H-a;
    if(flow==='fall') py=a; else if(flow==='drift'){px=(rnd(i+1)*W+t*(40+90*rnd(i)))%W; py=rnd(i+7+D.seed%97)*H+20*Math.sin(t+i);}
    else if(flow==='swirl'){const an=t*(.1+.3*rnd(i))+i, d=R*1.2+rnd(i+D.seed%97)*H*.55; px=x+Math.cos(an)*d; py=y+Math.sin(an)*d*.6;}
    ctx.globalAlpha=.2+.55*rnd(i+3); ctx.beginPath(); ctx.arc(px,py,1+2.5*rnd(i+4),0,TAU); ctx.fill();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 12px ${P.accent}, 0 0 ${between(24,60,7)}px ${P.accent}, 0 4px 18px #000`;
};
""",
}
