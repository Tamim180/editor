from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.4, .85), bg_l=(.05, .12), accent_s=(.7, 1.0), accent_l=(.5, .66))


PRESET = {
    "name": "lava-lamp", "code": "lava-lamp", "category": "chill", "order": 290,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "pop", "slide", "zoom"], 3),
    "paths": ["curve", "wave", "fly", "loop", "spiral"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.25),
    "fonts": ["'Trebuchet MS', sans-serif", "Verdana, Geneva, sans-serif", "'Arial Black', Arial, sans-serif",
              "Georgia, 'Times New Roman', serif"],
    "js": RJS + r"""
const nB=Math.floor(between(5,10,1)), sizeB=between(.2,.36,2), speed=between(.04,.14,3), alphaB=between(.28,.5,4), mixB=between(0,.6,5);
const mixa=(a,b,f,al)=>{const A=hx(a),B=hx(b);return `rgba(${Math.round(A[0]+(B[0]-A[0])*f)},${Math.round(A[1]+(B[1]-A[1])*f)},${Math.round(A[2]+(B[2]-A[2])*f)},${al})`;};
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.globalCompositeOperation='screen';
  for(let i=0;i<nB;i++){
    const x=W*(.5+.38*Math.sin(t*speed*(1+rnd(i))*3+i*2.1)), y=H*(.5+.46*Math.sin(t*speed*(.7+rnd(i+3))*2+i*1.3+V(9)*6));
    const r=W*sizeB*(.6+.8*rnd(i+5))*(1+.1*Math.sin(t*.7+i)), f=i%3===0?0:(i%3===1?mixB:1);
    const g=ctx.createRadialGradient(x,y,0,x,y,r);
    g.addColorStop(0,mixa(pal.accent,pal.text,f*.6,alphaB)); g.addColorStop(.6,mixa(pal.accent,pal.text,f*.6,alphaB*.35)); g.addColorStop(1,mixa(pal.accent,pal.text,f*.6,0));
    ctx.fillStyle=g; ctx.fillRect(x-r,y-r,2*r,2*r);
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{st.col='#ffffff'; st.shadow='0 3px 18px rgba(0,0,0,.75), 0 0 8px rgba(0,0,0,.5)';};
""",
}
