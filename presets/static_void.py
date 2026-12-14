from presets._color import make_palette
from presets._shared import ROMANTIC_FONTS


def _pal(r):
    return make_palette(r, **dict(hues=(0, 1), bg_s=(0, .3), bg_l=(0, .04), accent_s=(.1, .35), accent_l=(.5, .65), text_s=(0, .1), text_l=(.9, .97)))


PRESET = {
    "name": "static-void",
    "code": "static-void",
    "category": "dark",
    "order": 220,
    "palette_fn": _pal,
    "keep_colors": True,
    "arr": lambda r: r.sample(["flicker", "glitch", "wipe", "zoom", "letters", "fade", "slam", "drop"], 3),
    "paths": ["fly", "circuit", "zigzag", "straight", "lightning", "dotted"],
    "bgs": ["solid-gradient", "subtle-grid", "radial-glow", "aurora"],
    "size": (1.0, 1.25),
    "fonts": ["Impact, 'Arial Narrow Bold', sans-serif", "'Courier New', Courier, monospace", "Verdana, Geneva, sans-serif", "'Arial Black', Arial, sans-serif"],
    "js": r"""
const V=i=>rnd((D.seed%9973)*1.37+i*17.31);
const pick=(a,i)=>a[Math.floor(V(i)*a.length)%a.length];
const between=(a,b,i)=>a+(b-a)*V(i);
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SV=(si,i)=>rnd((D.seed%9973)*1.37+SE[si].key*.77+i*31.7);

const noise=pick(['grain','bars','lines','blocks'],1), amount=between(.5,1.4,2), rate=between(5,13,3);
const split=pick([['rgba(180,0,30,.8)','rgba(0,110,140,.8)'],['rgba(120,0,160,.8)','rgba(0,130,60,.8)'],['rgba(170,90,0,.8)','rgba(20,40,170,.8)'],['rgba(140,140,140,.6)','rgba(150,0,0,.7)']],4);
const flick=between(.86,.97,5);
HOOKS.background=(ctx,t,pal)=>{
  const f=Math.floor(t*24), si=secAt(t), a=amount*(.6+.8*SV(si,9));
  ctx.save(); ctx.fillStyle=pal.accent;
  for(let i=0;i<(noise==='grain'?800:220)*a;i++){ctx.globalAlpha=.05+.2*rnd(i+f); ctx.fillRect(rnd(i*7+f*13)*W,rnd(i*11+f*7)*H,3,3);}
  if(noise==='bars'&&rnd(Math.floor(t*rate)+D.seed%97)>.65){ctx.globalAlpha=.14; ctx.fillRect(0,rnd(f)*H,W,4+60*a*rnd(f+1));}
  if(noise==='lines') for(let i=0;i<7*a;i++){const n=Math.floor(t*rate+i); ctx.globalAlpha=.1+.25*rnd(n+i); ctx.fillRect(rnd(n*3+i+D.seed%89)*W,0,1+3*rnd(n+7),H);}
  if(noise==='blocks'&&rnd(Math.floor(t*rate)+D.seed%97)>.5) for(let i=0;i<8*a;i++){const n=Math.floor(t*rate)*9+i;
    ctx.globalAlpha=.06+.14*rnd(n); ctx.fillRect(rnd(n+1)*W,rnd(n+2)*H,40+260*rnd(n+3),10+50*rnd(n+4));}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const n=rnd(Math.floor(t*rate)+k.seed), o=n>.88?9:2;
  st.col=SE[k.sec].pal.text; st.shadow=`${o}px 0 ${split[0]}, ${-o}px 0 ${split[1]}`;
  if(n>flick) st.op*=.35;
};
""",
}
