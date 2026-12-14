from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.4, .9), bg_l=(.03, .09), accent_s=(.85, 1.0), accent_l=(.55, .68))


PRESET = {
    "name": "marquee-lights", "code": "marquee-lights", "category": "energetic", "order": 250,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["pop", "slam", "zoom", "drop", "spin", "slide"], 3),
    "paths": ["fly", "straight", "zigzag", "circuit"],
    "bgs": ["solid-gradient", "radial-glow", "subtle-grid"],
    "size": (1.05, 1.3),
    "fonts": ["Impact, 'Arial Narrow Bold', sans-serif", "'Arial Black', Arial, sans-serif",
              "Verdana, Geneva, sans-serif", "'Trebuchet MS', sans-serif"],
    "js": RJS + r"""
const bulbs=Math.floor(between(24,46,1)), inset=between(34,70,2), r0=between(8,14,3), patt=pick(['chase','blink','wave','fill'],4),
  spd=between(1.5,4,5), col2=pick(['accent','text','mix'],6), dbl=pick([0,1],7), ticker=pick([0,1,1],8), tspeed=between(60,200,9);
const bulbPos=(i,n,m)=>{
  const w=W-2*m, h=H-2*m, per=2*(w+h), d=i/n*per;
  if(d<w) return [m+d,m]; if(d<w+h) return [W-m,m+d-w]; if(d<2*w+h) return [W-m-(d-w-h),H-m]; return [m,H-m-(d-2*w-h)];
};
HOOKS.background=(ctx,t,pal)=>{
  const act=activity(t), hp=heldAt(t);
  ctx.save();
  for(let ring=0;ring<=dbl;ring++){
    const m=inset+ring*34, n=bulbs-ring*6;
    for(let i=0;i<n;i++){
      const p=bulbPos(i,n,m); let on;
      if(patt==='chase') on=((i+Math.floor(t*spd*3))%3)===0?1:.18;
      else if(patt==='blink') on=(Math.floor(t*spd)%2===(i%2))?1:.2;
      else if(patt==='wave') on=.2+.8*(.5+.5*Math.sin(t*spd*2-i*.6));
      else on=(i/n<((t*spd*.25)%1))?1:.15;
      on=Math.min(1,on+hp*.6+act*.1);
      const c=(col2==='mix')?(i%2?pal.accent:pal.text):(col2==='text'?pal.text:pal.accent);
      ctx.globalAlpha=.25+.75*on; ctx.shadowColor=c; ctx.shadowBlur=on>.5?22:0; ctx.fillStyle=c;
      ctx.beginPath(); ctx.arc(p[0],p[1],r0*(.8+.4*on),0,TAU); ctx.fill();
    }
  }
  ctx.shadowBlur=0;
  if(ticker){
    const words=[]; for(const k of T){ if(k.start>t) break; words.push(k.text); }
    const tail=words.slice(-14).join('  \u2022  ')+'  \u2022  ';
    if(words.length){
      const fs=34, wpx=tail.length*fs*.62, x=W-((t*tspeed)%(wpx+W));
      ctx.font='bold '+fs+'px monospace'; ctx.fillStyle=pal.text; ctx.globalAlpha=.28; ctx.textBaseline='middle'; ctx.textAlign='left';
      ctx.fillText(tail,x,H-inset-62);
    }
  }
  ctx.restore();
};
HOOKS.camera=(cam,t)=>{const c=curTok(t); if(c) cam.zoom*=1+.03*Math.exp(-(t-c.start)*8);};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 22px ${P.accent}, 0 4px 14px rgba(0,0,0,.7)`;};
""",
}
