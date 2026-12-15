from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.3, .5), (.45, .7), (.7, .9), (0.0, 1.0)])
    return make_palette(r, hues=hues, bg_s=(.4, .8), bg_l=(.02, .07), accent_s=(.7, 1.0), accent_l=(.5, .66),
                        accent_offsets=(0.0, .12, -.12, .25, -.25))


PRESET = {
    "name": "aurora", "code": "aurora", "category": "chill", "order": 330,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "rise", "slide", "wipe", "pop"], 3),
    "paths": ["curve", "wave", "fly", "loop", "spiral"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "Georgia, 'Times New Roman', serif", "Verdana, Geneva, sans-serif",
              "'Palatino Linotype', Palatino, serif"],
    "js": RJS + r"""
const nBand=Math.floor(between(3,6,1)), spd=between(.05,.16,2), amp=between(.05,.13,3), baseY=between(.18,.42,4),
  curtain=between(.22,.4,5), starsOn=pick([0,1,1],6), rip=between(.004,.012,7);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save();
  if(starsOn){ctx.fillStyle=pal.text; for(let i=0;i<80;i++){ctx.globalAlpha=.2+.6*rnd(i)*(.5+.5*Math.sin(t*1.5+i)); ctx.fillRect(rnd(i+1+D.seed%71)*W,rnd(i+9)*H*.7,2,2);}}
  ctx.globalCompositeOperation='screen';
  for(let b=0;b<nBand;b++){
    const top=x=>H*(baseY+.04*b)+H*amp*Math.sin(x*rip+t*spd*3+b*1.7)+H*amp*.4*Math.sin(x*rip*2.3-t*spd*2+b);
    const hgt=x=>H*curtain*(.6+.4*Math.sin(x*.004+t*.3+b));
    const g=ctx.createLinearGradient(0,H*(baseY-amp),0,H*(baseY+amp+curtain+.2));
    const c0=b%2?0:.55;
    g.addColorStop(0,mixa(pal.accent,pal.text,c0,.5)); g.addColorStop(1,mixa(pal.accent,pal.text,c0,0));
    ctx.fillStyle=g; ctx.beginPath(); ctx.moveTo(0,top(0));
    for(let x=0;x<=W;x+=16) ctx.lineTo(x,top(x));
    for(let x=W;x>=0;x-=16) ctx.lineTo(x,top(x)+hgt(x));
    ctx.closePath(); ctx.fill();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 22px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
