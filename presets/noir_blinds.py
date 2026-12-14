from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(0, .14), bg_l=(.02, .06), accent_s=(.7, 1.0), accent_l=(.42, .58),
                        text_s=(0, .08), text_l=(.88, .96))


PRESET = {
    "name": "noir-blinds", "code": "noir-blinds", "category": "dark", "order": 310,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "letters", "wipe", "flicker", "rise", "drop"], 3),
    "paths": ["fly", "curve", "lightning", "straight", "dotted"],
    "bgs": ["solid-gradient", "radial-glow", "subtle-grid"],
    "size": (1.0, 1.2),
    "fonts": ["Georgia, 'Times New Roman', serif", "'Courier New', Courier, monospace",
              "'Palatino Linotype', Palatino, serif", "Impact, 'Arial Narrow Bold', sans-serif"],
    "js": RJS + r"""
const nStripe=Math.floor(between(7,14,1)), tilt=between(-.5,.5,2), sway=between(0,.25,3), smokeOn=pick([0,1,1],4),
  drift=between(.03,.1,6), dim=between(.1,.28,7), redWord=pick([0,1],8);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.translate(W/2,H/2); ctx.rotate(tilt+sway*Math.sin(t*.2));
  const bandH=(H*1.6)/nStripe;
  ctx.fillStyle=pal.text;
  for(let i=0;i<nStripe;i++){
    const y=-H*.8+i*bandH+((t*drift*bandH)%bandH); ctx.globalAlpha=dim*(.6+.4*rnd(i+1)); ctx.fillRect(-W,y,W*2,bandH*.42);
  }
  ctx.restore(); ctx.save();
  if(smokeOn){
    ctx.strokeStyle=pal.text; ctx.lineWidth=26; ctx.lineCap='round';
    for(let k=0;k<4;k++){
      ctx.globalAlpha=.05+.03*rnd(k+3); ctx.beginPath();
      for(let j=0;j<=20;j++){const f=j/20, x=W*(.2+.6*rnd(k+9))+60*Math.sin(f*5+t*.5+k)+30*Math.sin(f*11+t*.8), y=H-f*H*.9; if(j===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);}
      ctx.stroke();
    }
  }
  const g=ctx.createRadialGradient(W/2,H/2,H*.18,W/2,H/2,H*.8); g.addColorStop(0,'rgba(0,0,0,0)'); g.addColorStop(1,'rgba(0,0,0,.75)');
  ctx.globalAlpha=1; ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const P=SE[k.sec].pal; st.col=P.text; st.shadow='0 0 26px rgba(0,0,0,.95)';
  if(rnd(Math.floor(t*14)+k.seed)>.97) st.op*=.5;
  if(redWord&&k.held&&t<=k.end) st.col=P.accent;
};
""",
}
