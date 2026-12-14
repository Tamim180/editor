from presets._color import make_palette
from presets._shared import ROMANTIC_FONTS


def _pal(r):
    return make_palette(r, **dict(hues=r.choice([(0.45, 0.78), (0.45, 0.78), (0.0, 1.0)]), bg_s=(.2, .55), bg_l=(.04, .1), accent_s=(.3, .55), accent_l=(.6, .75), text_s=(.05, .3), text_l=(.88, .95)))


PRESET = {
    "name": "rainy-window",
    "code": "rainy-window",
    "category": "sad",
    "order": 190,
    "palette_fn": _pal,
    "keep_colors": True,
    "arr": lambda r: r.sample(["blurin", "fade", "rise", "drop", "wipe", "letters", "pop", "slide"], 3),
    "paths": ["fly", "curve", "wave", "dotted", "loop", "spiral"],
    "bgs": ["solid-gradient", "radial-glow", "floating-orbs", "aurora", "soft-particles"],
    "size": (0.95, 1.15),
    "fonts": ROMANTIC_FONTS + ["'Courier New', Courier, monospace", "Verdana, Geneva, sans-serif"],
    "js": r"""
const V=i=>rnd((D.seed%9973)*1.37+i*17.31);
const pick=(a,i)=>a[Math.floor(V(i)*a.length)%a.length];
const between=(a,b,i)=>a+(b-a)*V(i);
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SV=(si,i)=>rnd((D.seed%9973)*1.37+SE[si].key*.77+i*31.7);

const slant=between(-.4,.4,1), speed=between(.55,1.35,2), count=Math.floor(between(70,260,3));
const extra=pick(['ripples','lightning','droplets','none'],4), sink=pick([1,1,-.5,0],5);
HOOKS.background=(ctx,t,pal)=>{
  const si=secAt(t), heavy=.6+.8*SV(si,9);
  ctx.save(); ctx.strokeStyle=pal.accent; ctx.fillStyle=pal.accent; ctx.lineCap='round';
  for(let i=0;i<count*heavy;i++){
    const v=(700+700*rnd(i))*speed, len=(24+46*rnd(i+5))*speed, y=((t*v+rnd(i+9)*H*1.3)%(H*1.3))-H*.15;
    const x=((rnd(i+2+D.seed%97)*W*1.5+y*slant)%(W*1.5)+W*1.5)%(W*1.5)-W*.25;
    ctx.globalAlpha=.12+.25*rnd(i+3); ctx.lineWidth=1+2*rnd(i+4);
    ctx.beginPath(); ctx.moveTo(x,y); ctx.lineTo(x+len*slant,y+len); ctx.stroke();
  }
  if(extra==='ripples') for(let i=0;i<14;i++){
    const p=(t*(.5+.5*rnd(i))+rnd(i+3))%1, n=Math.floor(t*(.5+.5*rnd(i))+rnd(i+3));
    ctx.globalAlpha=.35*(1-p); ctx.lineWidth=2; ctx.beginPath();
    ctx.ellipse(rnd(i*7+n)*W,H*(.72+.26*rnd(i*9+n)),90*p,22*p,0,0,TAU); ctx.stroke();
  }
  if(extra==='droplets') for(let i=0;i<60;i++){
    const slide=i%7===0?(t*(10+30*rnd(i)))%H:0;
    ctx.globalAlpha=.1+.2*rnd(i+8); ctx.beginPath(); ctx.arc(rnd(i+D.seed%89)*W,(rnd(i+50)*H+slide)%H,3+9*rnd(i+20),0,TAU); ctx.fill();
  }
  if(extra==='lightning'){
    const n=Math.floor(t/6), p=t%6;
    if(rnd(n+D.seed%83)>.5&&p<.25){ctx.globalAlpha=.22*(1-p*4); ctx.fillStyle='#fff'; ctx.fillRect(0,0,W,H);}
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const P=SE[k.sec].pal, late=Math.max(0,t-k.end);
  st.col=P.text; st.y+=late*late*40*sink; st.blur+=Math.min(late*4,8); st.shadow=`0 0 ${between(8,30,6)}px ${P.accent}`;
};
""",
}
