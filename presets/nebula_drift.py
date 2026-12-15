from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.5, .9), bg_l=(.02, .07), accent_s=(.7, 1.0), accent_l=(.5, .68),
                        accent_offsets=(0.0, .12, -.12, .25, -.25, .5))


PRESET = {
    "name": "nebula-drift", "code": "nebula-drift", "category": "artistic", "order": 370,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "rise", "zoom", "pop", "wipe", "slide"], 3),
    "paths": ["curve", "wave", "fly", "loop", "spiral", "dotted"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "Verdana, Geneva, sans-serif", "Georgia, 'Times New Roman', serif",
              "'Palatino Linotype', Palatino, serif"],
    "js": RJS + r"""
const nCloud=Math.floor(between(6,11,1)), cloudR=between(.25,.5,2), rotS=between(.01,.04,3)*pick([1,-1],4), planetOn=pick([0,1],5),
  px=between(.15,.85,6), py=between(.12,.4,7), pr=between(.06,.13,8), ringOn=pick([0,1],9), shootEvery=between(5,12,10);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.globalCompositeOperation='screen';
  for(let i=0;i<nCloud;i++){
    const a=rnd(i+1)*TAU+t*rotS, d=W*(.15+.45*rnd(i+3)), x=W/2+Math.cos(a)*d, y=H/2+Math.sin(a)*d*1.3, r=W*cloudR*(.6+.8*rnd(i+5));
    const g=ctx.createRadialGradient(x,y,0,x,y,r), f=(i%3===0)?.6:(i%3===1?0:.3);
    g.addColorStop(0,mixa(pal.accent,pal.text,f,.3)); g.addColorStop(1,mixa(pal.accent,pal.text,f,0)); ctx.fillStyle=g; ctx.fillRect(x-r,y-r,2*r,2*r);
  }
  ctx.globalCompositeOperation='source-over'; ctx.fillStyle=pal.text;
  for(let i=0;i<90;i++){ctx.globalAlpha=.2+.7*rnd(i)*(.5+.5*Math.sin(t*(1+rnd(i+3))+i)); ctx.fillRect(rnd(i+1+D.seed%79)*W,rnd(i+7)*H,1.6,1.6);}
  if(planetOn){
    const x=W*px, y=H*py, r=W*pr, g=ctx.createRadialGradient(x-r*.4,y-r*.4,r*.1,x,y,r);
    g.addColorStop(0,mixa(pal.accent,pal.text,.5,1)); g.addColorStop(1,rgba(pal.bg1,1));
    ctx.globalAlpha=.9; ctx.fillStyle=g; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill();
    if(ringOn){ctx.strokeStyle=pal.text; ctx.globalAlpha=.4; ctx.lineWidth=5; ctx.beginPath(); ctx.ellipse(x,y,r*1.7,r*.45,-.4,0,TAU); ctx.stroke();}
  }
  const p=(t%shootEvery)/shootEvery;
  if(p<.05){const q=p/.05, sx=W*(.2+.6*rnd(Math.floor(t/shootEvery)+3)), sy=H*.1;
    ctx.strokeStyle='#fff'; ctx.lineWidth=3; ctx.globalAlpha=1-q; ctx.beginPath(); ctx.moveTo(sx-400*Math.max(0,q-.25),sy+240*Math.max(0,q-.25)); ctx.lineTo(sx-400*q,sy+240*q); ctx.stroke();}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 20px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
