from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.5, .75), (.5, .75), (.55, .7), (0.0, 1.0)])
    return make_palette(r, hues=hues, bg_s=(.2, .6), bg_l=(.07, .16), accent_s=(.3, .6), accent_l=(.65, .8),
                        text_s=(0, .3))


PRESET = {
    "name": "snowfall", "code": "snowfall", "category": "sad", "order": 270,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "rise", "drop", "wipe", "letters", "slide"], 3),
    "paths": ["fly", "curve", "wave", "dotted", "loop"],
    "bgs": ["solid-gradient", "radial-glow", "aurora", "floating-orbs"],
    "size": (0.95, 1.15),
    "fonts": ["Georgia, 'Times New Roman', serif", "'Trebuchet MS', sans-serif", "Verdana, Geneva, sans-serif",
              "'Palatino Linotype', Palatino, serif"],
    "js": RJS + r"""
const layers=Math.floor(between(2,5,1)), density=Math.floor(between(50,130,2)), wind=between(-60,60,3), gust=between(0,80,4),
  shape=pick(['dot','dot','star','crystal'],5), bokeh=pick([0,1],6), fall=between(.6,1.5,7);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.fillStyle=pal.text; ctx.strokeStyle=pal.text; ctx.lineCap='round';
  if(bokeh) for(let i=0;i<8;i++){
    const x=W*(.5+.45*Math.sin(t*.07+i*2.1)), y=H*(.5+.4*Math.cos(t*.05+i*1.7)), r=60+80*rnd(i+4);
    const g=ctx.createRadialGradient(x,y,0,x,y,r); g.addColorStop(0,rgba(pal.accent,.14)); g.addColorStop(1,rgba(pal.accent,0));
    ctx.globalAlpha=1; ctx.fillStyle=g; ctx.fillRect(x-r,y-r,2*r,2*r);
  }
  ctx.fillStyle=pal.text;
  for(let L=0;L<layers;L++){
    const depth=(L+1)/layers, n=Math.floor(density*(.5+depth*.8));
    for(let i=0;i<n;i++){
      const id=i+L*500, sz=(1.2+4.5*rnd(id+3))*(.5+depth), sp=(60+120*rnd(id+5))*fall*(.4+depth);
      const sway=Math.sin(t*(.4+rnd(id+7))+id)*(20+30*depth);
      const y=((t*sp+rnd(id+9)*H*1.2)%(H*1.2))-H*.1;
      const x=wrap(rnd(id+1+D.seed%89)*W+wind*t*(.4+depth)+gust*Math.sin(t*.35+L)*depth*8+sway,W);
      ctx.globalAlpha=.25+.6*depth*rnd(id+11);
      if(shape==='star'){star(ctx,x,y,sz*2); ctx.fill();}
      else if(shape==='crystal'){ctx.lineWidth=1.2; for(let a=0;a<3;a++){const an=a*Math.PI/3+t*.2*(rnd(id)-.5); ctx.beginPath(); ctx.moveTo(x-Math.cos(an)*sz*2.2,y-Math.sin(an)*sz*2.2); ctx.lineTo(x+Math.cos(an)*sz*2.2,y+Math.sin(an)*sz*2.2); ctx.stroke();}}
      else{ctx.beginPath(); ctx.arc(x,y,sz,0,TAU); ctx.fill();}
    }
  }
  const g2=ctx.createLinearGradient(0,H*.7,0,H); g2.addColorStop(0,rgba(pal.accent,0)); g2.addColorStop(1,rgba(pal.accent,.14));
  ctx.globalAlpha=1; ctx.fillStyle=g2; ctx.fillRect(0,H*.7,W,H*.3);
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 20px ${P.accent}, 0 3px 14px rgba(0,0,0,.55)`;};
""",
}
