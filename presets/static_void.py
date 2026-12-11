PRESET = {
    "name": "static-void",
    "code": "static-void",
    "order": 220,
    "palettes": [
        {"bg1": "#000000", "bg2": "#0b0b0d", "text": "#f2f2f2", "accent": "#8d99a6"},
        {"bg1": "#000000", "bg2": "#0a0d0b", "text": "#e9f0ea", "accent": "#6f8f7a"},
    ],
    "keep_colors": True,
    "arr": lambda r: ["flicker", "glitch"],
    "paths": ["fly"],
    "bgs": ["solid-gradient"],
    "size": 1.1,
    "js": r"""
if(!MANUAL_FX){
  T.forEach(k=>{k.burstT=null; k.ring=false; k.underline=false; k.emph=false;});
  SE.forEach(s=>{s.fx.decor.shape='none'; s.fx.trans='none'; s.fx.cam.shake=0; s.fx.cam.tilt=0; s.fx.overlay='grain'; s.fx.exit='fade'; s.fx.text.skew=0; s.fx.text.stroke=0; s.fx.text.weight=700;});
}

HOOKS.background=(ctx,t,pal)=>{
  const f=Math.floor(t*24);
  ctx.save(); ctx.fillStyle=pal.accent;
  for(let i=0;i<500;i++){ctx.globalAlpha=.05+.2*rnd(i+f); ctx.fillRect(rnd(i*7+f*13)*W,rnd(i*11+f*7)*H,3,3);}
  if(rnd(Math.floor(t*9))>.8){ctx.globalAlpha=.12; ctx.fillRect(0,rnd(f)*H,W,4+30*rnd(f+1));}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const n=rnd(Math.floor(t*14)+k.seed), o=n>.88?9:2;
  st.col=SE[k.sec].pal.text; st.shadow=`${o}px 0 rgba(180,0,30,.8), ${-o}px 0 rgba(0,110,140,.8)`;
  if(n>.93) st.op*=.35;
};
""",
}
