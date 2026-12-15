from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=r.choice([(.55, .8), (.7, .95), (0.0, 1.0)]), bg_s=(.4, .8), bg_l=(.03, .09),
                        accent_s=(.8, 1.0), accent_l=(.55, .68))


PRESET = {
    "name": "night-drive", "code": "night-drive", "category": "chill", "order": 430,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "slide", "pop", "wipe"], 3),
    "paths": ["curve", "wave", "fly", "straight", "dotted"],
    "bgs": ["solid-gradient", "radial-glow", "floating-orbs"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "Verdana, Geneva, sans-serif", "Georgia, 'Times New Roman', serif",
              "'Arial Black', Arial, sans-serif"],
    "js": RJS + r"""
const nB=Math.floor(between(18,40,1)), spdB=between(15,60,2), blurK=between(.6,1.4,3), hz=between(.45,.6,4), nStreak=Math.floor(between(0,5,5)), dirK=pick([-1,1],6), twoWay=pick([0,1],7);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.globalCompositeOperation='screen';
  for(let i=0;i<nB;i++){
    const lane=i%2, d=(twoWay&&lane)?-dirK:dirK, x=wrap(rnd(i)*W+d*t*spdB*(.4+rnd(i+2)),W), y=H*(hz+.28*rnd(i+4)*rnd(i+5)), r=(14+60*rnd(i+6))*blurK;
    const c=lane?(rnd(i+8)>.5?'#ff4d4d':pal.accent):(rnd(i+8)>.5?'#ffd27a':pal.text);
    const g=ctx.createRadialGradient(x,y,0,x,y,r); g.addColorStop(0,rgba(c,.38)); g.addColorStop(.75,rgba(c,.2)); g.addColorStop(1,rgba(c,0));
    ctx.fillStyle=g; ctx.fillRect(x-r,y-r,2*r,2*r);
    ctx.strokeStyle=rgba(c,.28); ctx.lineWidth=2; ctx.beginPath(); ctx.arc(x,y,r*.72,0,TAU); ctx.stroke();
  }
  for(let s=0;s<nStreak;s++){
    const y=H*(hz+.1+.25*rnd(s+41)), x=wrap(rnd(s+43)*W+dirK*t*400*(.5+rnd(s+45)),W*1.4)-W*.2, g=ctx.createLinearGradient(x-220,0,x,0);
    g.addColorStop(0,rgba(pal.text,0)); g.addColorStop(1,rgba(pal.text,.4)); ctx.fillStyle=g; ctx.fillRect(x-220,y,220,3);
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 18px ${P.accent}, 0 3px 14px rgba(0,0,0,.7)`;};
""",
}
