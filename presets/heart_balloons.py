from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.9, 1.02), (.8, .95), (0.0, 1.0)])
    return make_palette(r, hues=hues, bg_s=(.3, .75), bg_l=(.06, .15), accent_s=(.65, .95), accent_l=(.6, .74),
                        accent_offsets=(0.0, .08, -.08, .17, -.17, .5))


PRESET = {
    "name": "heart-balloons", "code": "heart-balloons", "category": "romantic", "order": 450,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["pop", "rise", "fade", "slide", "drop", "blurin", "wipe"], 3),
    "paths": ["curve", "wave", "fly", "dotted", "loop"],
    "bgs": ["solid-gradient", "radial-glow", "soft-particles"],
    "size": (1.0, 1.2),
    "fonts": ["'Brush Script MT', 'Segoe Script', 'Lucida Handwriting', cursive", "'Trebuchet MS', sans-serif",
              "Georgia, 'Times New Roman', serif", "'Comic Sans MS', 'Chalkboard SE', cursive"],
    "js": RJS + r"""
const nB=Math.floor(between(8,18,1)), spdB=between(25,70,2), sizeB=between(.7,1.3,3), heartFrac=between(.2,.7,4), strings=pick([0,1,1],5);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save();
  for(let i=0;i<nB;i++){
    const r=(34+30*rnd(i+3))*sizeB, cyc=H+r*6, y=H+r*3-((t*spdB*(.6+.8*rnd(i+5))+rnd(i+7)*cyc)%cyc), x=rnd(i+9)*W+30*Math.sin(t*.6+i*2.1);
    const col=[pal.accent,pal.text,mixa(pal.accent,pal.text,.5,1)][i%3];
    if(strings){ctx.strokeStyle=rgba(pal.text,.35); ctx.lineWidth=2; ctx.globalAlpha=1; ctx.beginPath(); ctx.moveTo(x,y+r*1.1); ctx.quadraticCurveTo(x+14*Math.sin(t*1.5+i),y+r*2.6,x+8*Math.sin(t+i),y+r*4); ctx.stroke();}
    const g=ctx.createRadialGradient(x-r*.3,y-r*.3,r*.1,x,y,r*1.2); g.addColorStop(0,rgba('#ffffff',.5)); g.addColorStop(.4,rgba(col,.6)); g.addColorStop(1,rgba(col,.35));
    ctx.fillStyle=g; ctx.globalAlpha=.7;
    if(rnd(i+11)<heartFrac){heart(ctx,x,y,r*.9); ctx.fill();}
    else{ctx.beginPath(); ctx.ellipse(x,y,r*.85,r,0,0,TAU); ctx.fill(); ctx.beginPath(); ctx.moveTo(x,y+r); ctx.lineTo(x-6,y+r+9); ctx.lineTo(x+6,y+r+9); ctx.closePath(); ctx.fill();}
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 20px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
