from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.28, .45), (.55, .75), (.75, .9), (.1, .2)])
    return make_palette(r, hues=hues, bg_s=(.3, .7), bg_l=(.03, .09), accent_s=(.7, 1.0), accent_l=(.6, .76),
                        accent_offsets=(0.0, .1, -.1, .17, .5))


PRESET = {
    "name": "fireflies", "code": "fireflies", "category": "romantic", "order": 280,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "pop", "slide", "wipe"], 3),
    "paths": ["curve", "wave", "fly", "dotted", "loop", "spiral"],
    "bgs": ["solid-gradient", "radial-glow", "aurora", "floating-orbs"],
    "size": (1.0, 1.2),
    "fonts": ["'Brush Script MT', 'Segoe Script', 'Lucida Handwriting', cursive", "Georgia, 'Times New Roman', serif",
              "'Palatino Linotype', Palatino, serif", "'Trebuchet MS', sans-serif"],
    "js": RJS + r"""
const count=Math.floor(between(24,70,1)), pull=between(.15,.6,4), swarm=pick(['orbit','cluster','free'],6),
  glowR=between(14,30,5), trailOn=pick([0,1],3), warm=pick([0,1,2],2), grass=pick([0,1],7);
const ffPos=(i,t,tx,ty,act)=>{
  const bx=W*(.5+.45*Math.sin(t*(.1+.07*rnd(i))+i*1.7)), by=H*(.5+.42*Math.cos(t*(.08+.06*rnd(i+5))+i*2.3));
  const a=pull*act; let x=bx+(tx-bx)*a, y=by+(ty-by)*a;
  if(swarm==='orbit'&&act>.05){
    const an=t*(.8+rnd(i))+i*2.4, ox=tx+Math.cos(an)*(110+130*rnd(i+4)), oy=ty+Math.sin(an)*(70+90*rnd(i+6)), m=clamp(act*.8);
    x+=(ox-x)*m; y+=(oy-y)*m;
  }
  return [x,y];
};
HOOKS.background=(ctx,t,pal)=>{
  const c=curTok(t), tx=c?c.x:W/2, ty=c?c.y:H*.5, act=activity(t), hp=heldAt(t);
  const col=warm===0?pal.accent:(warm===1?pal.text:'#ffe066');
  ctx.save();
  for(let i=0;i<count;i++){
    const p=ffPos(i,t,tx,ty,act), pulse=.5+.5*Math.sin(t*(1.5+2*rnd(i+2))+i), r=glowR*(.6+.8*pulse)*(1+.6*hp);
    if(trailOn) for(let j=1;j<=4;j++){const q=ffPos(i,t-j*.07,tx,ty,act); ctx.globalAlpha=.12*(1-j/5)*pulse; ctx.fillStyle=col; ctx.beginPath(); ctx.arc(q[0],q[1],2.2,0,TAU); ctx.fill();}
    const g=ctx.createRadialGradient(p[0],p[1],0,p[0],p[1],r); g.addColorStop(0,rgba(col,.55*(.4+.6*pulse))); g.addColorStop(1,rgba(col,0));
    ctx.fillStyle=g; ctx.globalAlpha=1; ctx.fillRect(p[0]-r,p[1]-r,2*r,2*r);
    ctx.fillStyle='#fff'; ctx.globalAlpha=.5+.5*pulse; ctx.beginPath(); ctx.arc(p[0],p[1],1.8,0,TAU); ctx.fill();
  }
  if(grass){
    ctx.fillStyle=pal.bg1; ctx.globalAlpha=.9; ctx.beginPath(); ctx.moveTo(0,H);
    for(let x=0;x<=W;x+=14) ctx.lineTo(x,H-40-30*Math.abs(Math.sin(x*.05+V(11)*6))*(.4+.6*rnd(Math.floor(x/14)+D.seed%97))-6*Math.sin(t*.8+x*.03));
    ctx.lineTo(W,H); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 22px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
