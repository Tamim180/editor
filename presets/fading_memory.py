from presets._shared import ROMANTIC_FONTS

PRESET = {
    "name": "fading-memory",
    "code": "fading-memory",
    "order": 200,
    "palettes": [
        {"bg1": "#141210", "bg2": "#2b2723", "text": "#ece4d8", "accent": "#b8a48c"},
        {"bg1": "#101113", "bg2": "#2a2c30", "text": "#e8e8ea", "accent": "#a9adb5"},
    ],
    "keep_colors": True,
    "arr": lambda r: ["fade", "rise"],
    "paths": ["fly"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": 1.05,
    "fonts": ROMANTIC_FONTS,
    "js": r"""
if(!MANUAL_FX){
  T.forEach(k=>{k.burstT=null; k.ring=false; k.underline=false; k.emph=false;});
  SE.forEach(s=>{s.fx.decor.shape='none'; s.fx.trans='none'; s.fx.cam.shake=0; s.fx.cam.tilt=0; s.fx.overlay='grain'; s.fx.exit='fade'; s.fx.text.skew=0; s.fx.text.stroke=0; s.fx.text.weight=700;});
}

HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.fillStyle=pal.accent;
  for(let i=0;i<110;i++){
    const y=((t*(18+40*rnd(i))+rnd(i+7)*H)%(H+40))-20, x=(rnd(i+1)*W+30*Math.sin(t*.7+i))%W;
    ctx.globalAlpha=.12+.3*rnd(i+3); ctx.beginPath(); ctx.arc(x,y,1+3*rnd(i+4),0,TAU); ctx.fill();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const late=Math.max(0,t-k.end);
  st.col=SE[k.sec].pal.text; st.shadow='0 6px 30px rgba(0,0,0,.8)';
  st.op*=1-.6*clamp(late/1.2); st.blur+=Math.min(late*6,10); st.sc*=1+late*.04;
};
HOOKS.camera=(cam,t,word)=>{cam.x=14*Math.sin(t*.2); cam.y=8*Math.cos(t*.17);};
""",
}
