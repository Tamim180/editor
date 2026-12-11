PRESET = {
    "name": "blood-moon",
    "code": "blood-moon",
    "order": 210,
    "palettes": [
        {"bg1": "#050001", "bg2": "#1f0206", "text": "#f4e9e9", "accent": "#c1121f"},
        {"bg1": "#030000", "bg2": "#170308", "text": "#ffffff", "accent": "#a4161a"},
    ],
    "keep_colors": True,
    "arr": lambda r: ["fade", "zoom", "slam"],
    "paths": ["fly"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": 1.15,
    "js": r"""
if(!MANUAL_FX){
  T.forEach(k=>{k.burstT=null; k.ring=false; k.underline=false; k.emph=false;});
  SE.forEach(s=>{s.fx.decor.shape='none'; s.fx.trans='none'; s.fx.cam.shake=0; s.fx.cam.tilt=0; s.fx.overlay='grain'; s.fx.exit='fade'; s.fx.text.skew=0; s.fx.text.stroke=0; s.fx.text.weight=700;});
}

HOOKS.background=(ctx,t,pal)=>{
  const x=W/2, y=H*.46, R=H*.3*(1+.015*Math.sin(t*1.6));
  ctx.save();
  const g=ctx.createRadialGradient(x,y,R*.8,x,y,R*2);
  g.addColorStop(0,rgba(pal.accent,.55)); g.addColorStop(1,rgba(pal.accent,0));
  ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  ctx.fillStyle=pal.bg1; ctx.beginPath(); ctx.arc(x,y,R,0,TAU); ctx.fill();
  ctx.strokeStyle=pal.accent; ctx.lineWidth=5; ctx.shadowColor=pal.accent; ctx.shadowBlur=40; ctx.stroke();
  ctx.fillStyle=pal.accent; ctx.shadowBlur=10;
  for(let i=0;i<70;i++){
    const py=H-((t*(30+80*rnd(i))+rnd(i+7)*H)%H), px=rnd(i+1)*W+20*Math.sin(t+i);
    ctx.globalAlpha=(.25+.6*rnd(i+3))*(py/H); ctx.beginPath(); ctx.arc(px,py,1+2.5*rnd(i+4),0,TAU); ctx.fill();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 12px ${P.accent}, 0 0 40px ${P.accent}, 0 4px 18px #000`;
};
""",
}
