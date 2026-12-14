from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(0.04, 0.13), (0.04, 0.13), (0.5, 0.6), (0.0, 1.0)])
    return make_palette(r, hues=hues, bg_s=(.2, .55), bg_l=(.05, .11), accent_s=(.55, .9),
                        accent_l=(.5, .66), text_s=(0, .2))


PRESET = {
    "name": "film-burn", "code": "film-burn", "category": "artistic", "order": 230,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "wipe", "rise", "flicker", "letters"], 3),
    "paths": ["fly", "curve", "dotted", "wave"],
    "bgs": ["solid-gradient", "radial-glow", "floating-orbs"],
    "size": (0.95, 1.15),
    "fonts": ["Georgia, 'Times New Roman', serif", "'Courier New', Courier, monospace",
              "'Palatino Linotype', Palatino, serif"],
    "js": RJS + r"""
const grain=between(.5,1.4,1), leakMode=pick(['text','accent','amber'],2), scratches=Math.floor(between(1,5,3)),
  dustN=Math.floor(between(20,70,4)), weave=between(0,6,5), bars=pick([0,0,1],6), flickAmt=between(.02,.1,7), leakSpd=between(.07,.2,8);
HOOKS.background=(ctx,t,pal)=>{
  const f=Math.floor(t*18);
  ctx.save();
  const lx=W*(.5+.6*Math.sin(t*leakSpd+V(9)*6)), ly=H*(.5+.5*Math.cos(t*leakSpd*.7+V(10)*6));
  const col=leakMode==='text'?pal.text:(leakMode==='accent'?pal.accent:'#ff9a3c');
  const g=ctx.createRadialGradient(lx,ly,0,lx,ly,W*.95);
  g.addColorStop(0,rgba(col,.22*(.6+.4*Math.sin(t*.7)))); g.addColorStop(1,rgba(col,0));
  ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  ctx.fillStyle=pal.text;
  for(let i=0;i<dustN;i++){ctx.globalAlpha=.15+.35*rnd(i+f); ctx.beginPath(); ctx.arc(rnd(i*5+f*3)*W,rnd(i*7+f*11)*H,.8+2.2*rnd(i+3),0,TAU); ctx.fill();}
  ctx.strokeStyle=pal.text; ctx.lineWidth=1.5;
  for(let i=0;i<scratches;i++){const n=Math.floor(t*2.5)+i*17, x=rnd(n+D.seed%97)*W; ctx.globalAlpha=.1+.25*rnd(n+3); ctx.beginPath(); ctx.moveTo(x,0); ctx.lineTo(x+8*(rnd(n+5)-.5),H); ctx.stroke();}
  if(bars){ctx.globalAlpha=1; ctx.fillStyle='#000'; ctx.fillRect(0,0,W,H*.07); ctx.fillRect(0,H*.93,W,H*.07);}
  ctx.restore();
};
HOOKS.top=(c,t,pal)=>{
  const f=Math.floor(t*24);
  c.save(); c.fillStyle='#000'; c.globalAlpha=flickAmt*rnd(f+D.seed%53); c.fillRect(0,0,W,H);
  c.fillStyle='#fff';
  for(let i=0;i<Math.floor(200*grain);i++){c.globalAlpha=.04+.09*rnd(i+f*7); c.fillRect(rnd(i*3+f)*W,rnd(i*5+f*2)*H,2,2);}
  const g=c.createRadialGradient(W/2,H/2,H*.3,W/2,H/2,H*.75); g.addColorStop(0,'rgba(0,0,0,0)'); g.addColorStop(1,'rgba(0,0,0,.55)');
  c.globalAlpha=1; c.fillStyle=g; c.fillRect(0,0,W,H);
  c.restore();
};
HOOKS.camera=(cam,t)=>{cam.x+=weave*Math.sin(t*9.1)*.4; cam.y+=weave*Math.sin(t*7.3)*.4;};
HOOKS.word=(st,k,t)=>{st.shadow='0 2px 14px rgba(0,0,0,.7)'; st.col=SE[k.sec].pal.text;};
""",
}
