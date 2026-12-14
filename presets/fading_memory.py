from presets._color import make_palette
from presets._shared import ROMANTIC_FONTS


def _pal(r):
    return make_palette(r, **dict(hues=r.choice([(0.05, 0.12), (0.55, 0.62), (0.0, 1.0)]), bg_s=(.05, .3), bg_l=(.05, .1), accent_s=(.15, .45), accent_l=(.6, .75), text_s=(0, .2), text_l=(.88, .95)))


PRESET = {
    "name": "fading-memory",
    "code": "fading-memory",
    "category": "sad",
    "order": 200,
    "palette_fn": _pal,
    "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "letters", "wipe", "drop", "pop", "slide"], 3),
    "paths": ["fly", "curve", "loop", "dotted", "wave", "spiral"],
    "bgs": ["solid-gradient", "radial-glow", "floating-orbs", "soft-particles", "aurora"],
    "size": (1.0, 1.2),
    "fonts": ROMANTIC_FONTS + ["'Courier New', Courier, monospace", "Verdana, Geneva, sans-serif"],
    "js": r"""
const V=i=>rnd((D.seed%9973)*1.37+i*17.31);
const pick=(a,i)=>a[Math.floor(V(i)*a.length)%a.length];
const between=(a,b,i)=>a+(b-a)*V(i);
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SV=(si,i)=>rnd((D.seed%9973)*1.37+SE[si].key*.77+i*31.7);

const kind=pick(['dust','bokeh','streaks','ash'],1), dir=pick([1,-1],2), count=Math.floor(between(50,160,3));
const leave=pick(['grow','drift','rise','shrink'],4), sway=between(4,30,5);
HOOKS.background=(ctx,t,pal)=>{
  const si=secAt(t), n=kind==='bokeh'?Math.floor(count/4):count;
  ctx.save(); ctx.fillStyle=pal.accent; ctx.strokeStyle=pal.accent;
  for(let i=0;i<n;i++){
    let y=((t*(18+40*rnd(i))+rnd(i+7+D.seed%97)*H)%(H+40))-20; if(dir<0) y=H-y;
    const x=(rnd(i+1+D.seed%89)*W+30*Math.sin(t*.7+i)+(SV(si,8)-.5)*t*20+W*100)%W;
    ctx.globalAlpha=.12+.3*rnd(i+3);
    if(kind==='streaks'){ctx.lineWidth=1.5; ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+2,y+20+50*rnd(i+4)); ctx.stroke();}
    else if(kind==='ash'){ctx.save(); ctx.translate(x,y); ctx.rotate(t*(rnd(i)-.5)*3+i); ctx.fillRect(-5,-2,6+8*rnd(i+4),3+3*rnd(i+5)); ctx.restore();}
    else{if(kind==='bokeh') ctx.globalAlpha*=.35; ctx.beginPath(); ctx.arc(x,y,kind==='bokeh'?20+60*rnd(i+4):1+3*rnd(i+4),0,TAU); ctx.fill();}
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const late=Math.max(0,t-k.end);
  st.col=SE[k.sec].pal.text; st.shadow='0 6px 30px rgba(0,0,0,.8)';
  st.op*=1-.6*clamp(late/1.2); st.blur+=Math.min(late*6,10);
  if(leave==='grow') st.sc*=1+late*.06; else if(leave==='shrink') st.sc*=Math.max(.7,1-late*.12);
  else if(leave==='drift') st.x+=late*35*(k.seed%2?1:-1); else st.y-=late*30;
};
HOOKS.camera=(cam,t,word)=>{cam.x+=sway*Math.sin(t*.2+V(7)*6); cam.y+=sway*.6*Math.cos(t*.17+V(8)*6);};
""",
}
