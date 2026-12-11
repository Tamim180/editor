from presets._shared import ROMANTIC_FONTS

PRESET = {
    "name": "rainy-window",
    "code": "rainy-window",
    "order": 190,
    "palettes": [
        {"bg1": "#0a1018", "bg2": "#1c2b3a", "text": "#dce8f2", "accent": "#7fa7c9"},
        {"bg1": "#0d0f14", "bg2": "#252a38", "text": "#e6e8f0", "accent": "#8c9ac4"},
    ],
    "keep_colors": True,
    "arr": lambda r: ["blurin", "fade"],
    "paths": ["fly"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": 1.0,
    "fonts": ROMANTIC_FONTS,
    "js": r"""
if(!MANUAL_FX){
  T.forEach(k=>{k.burstT=null; k.ring=false; k.underline=false; k.emph=false;});
  SE.forEach(s=>{s.fx.decor.shape='none'; s.fx.trans='none'; s.fx.cam.shake=0; s.fx.cam.tilt=0; s.fx.overlay='grain'; s.fx.exit='fade'; s.fx.text.skew=0; s.fx.text.stroke=0; s.fx.text.weight=700;});
}

HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.strokeStyle=pal.accent; ctx.lineCap='round';
  for(let i=0;i<170;i++){
    const v=700+700*rnd(i), len=24+46*rnd(i+5), y=((t*v+rnd(i+9)*H*1.3)%(H*1.3))-H*.15, x=rnd(i+2)*(W+200)-y*.12;
    ctx.globalAlpha=.12+.25*rnd(i+3); ctx.lineWidth=1+2*rnd(i+4);
    ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x-len*.12,y+len); ctx.stroke();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const P=SE[k.sec].pal, late=Math.max(0,t-k.end);
  st.col=P.text; st.y+=late*late*40; st.blur+=Math.min(late*4,8); st.shadow=`0 0 18px ${P.accent}`;
};
""",
}
