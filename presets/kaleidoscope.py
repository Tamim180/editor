from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.5, .9), bg_l=(.03, .09), accent_s=(.8, 1.0), accent_l=(.5, .66),
                        accent_offsets=(0.0, .17, -.17, .33, -.33, .5))


PRESET = {
    "name": "kaleidoscope", "code": "kaleidoscope", "category": "artistic", "order": 420,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "pop", "zoom", "spin", "rise", "wipe"], 3),
    "paths": ["curve", "wave", "fly", "loop", "spiral"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "'Arial Black', Arial, sans-serif", "Verdana, Geneva, sans-serif",
              "Georgia, 'Times New Roman', serif"],
    "js": RJS + r"""
const seg=pick([6,8,10,12],1), rotS=between(.04,.16,2)*pick([1,-1],3), nShp=Math.floor(between(5,9,4)), kind=pick(['mix','circles','tri','lines'],5), radK=between(.55,.85,6);
HOOKS.background=(ctx,t,pal)=>{
  const R=Math.hypot(W,H)*.5*radK; ctx.save(); ctx.translate(W/2,H*(.35+.3*V(7))); ctx.globalCompositeOperation='screen'; ctx.globalAlpha=.3;
  for(let k=0;k<seg;k++){
    ctx.save(); ctx.rotate(k*TAU/seg+t*rotS); if(k%2) ctx.scale(1,-1);
    ctx.beginPath(); ctx.moveTo(0,0); ctx.arc(0,0,R,0,TAU/seg); ctx.closePath(); ctx.clip();
    for(let s=0;s<nShp;s++){
      const a=(rnd(s+1)*.9+.05)*TAU/seg+.1*Math.sin(t*.6+s), d=R*(.15+.7*rnd(s+3))*(.9+.1*Math.sin(t*.4+s)), x=Math.cos(a)*d, y=Math.sin(a)*d, r=R*(.04+.1*rnd(s+5));
      ctx.fillStyle=(s%3===0)?pal.accent:(s%3===1?pal.text:mixa(pal.accent,pal.text,.5,1)); ctx.strokeStyle=ctx.fillStyle; ctx.lineWidth=4;
      const kk=kind==='mix'?['circles','tri','lines'][s%3]:kind;
      if(kk==='circles'){ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.fill();}
      else if(kk==='tri'){ctx.beginPath(); ctx.moveTo(x,y-r); ctx.lineTo(x+r,y+r*.8); ctx.lineTo(x-r,y+r*.8); ctx.closePath(); ctx.fill();}
      else{ctx.beginPath(); ctx.moveTo(x-r,y); ctx.lineTo(x+r,y+r*.6); ctx.stroke();}
    }
    ctx.restore();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col='#ffffff'; st.shadow=`0 0 22px ${P.bg1}, 0 3px 18px rgba(0,0,0,.8)`;};
""",
}
