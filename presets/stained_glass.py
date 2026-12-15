from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.5, .9), bg_l=(.06, .14), accent_s=(.7, 1.0), accent_l=(.45, .6),
                        accent_offsets=(0.0, .17, -.17, .33, -.33, .5))


PRESET = {
    "name": "stained-glass", "code": "stained-glass", "category": "artistic", "order": 400,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "rise", "zoom", "pop", "wipe", "letters"], 3),
    "paths": ["curve", "wave", "fly", "straight", "dotted"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.2),
    "fonts": ["Georgia, 'Times New Roman', serif", "'Palatino Linotype', Palatino, serif", "'Trebuchet MS', sans-serif",
              "Impact, 'Arial Narrow Bold', sans-serif"],
    "js": RJS + r"""
const cols=Math.floor(between(5,9,1)), jit=between(.25,.5,2), leadW=between(3,7,3), pulse=between(.15,.4,4), baseA=between(.35,.55,5);
HOOKS.background=(ctx,t,pal)=>{
  const s=W/cols, rows=Math.ceil(H/s)+1;
  const P=(i,j)=>[(i+(rnd(i*7+j*13+D.seed%61)-.5)*jit)*s,(j+(rnd(i*11+j*5+D.seed%67)-.5)*jit)*s];
  const tri=(a,b,c,id)=>{
    const h=rnd(id*3+D.seed%43), al=Math.max(.12,baseA+pulse*Math.sin(t*(.3+rnd(id))+id));
    ctx.fillStyle=h<.33?mixa(pal.accent,pal.text,.3,al):(h<.66?mixa(pal.accent,pal.bg2,.5,al):mixa(pal.bg2,pal.text,.25,al));
    ctx.beginPath(); ctx.moveTo(a[0],a[1]); ctx.lineTo(b[0],b[1]); ctx.lineTo(c[0],c[1]); ctx.closePath(); ctx.fill(); ctx.stroke();
  };
  ctx.save(); ctx.strokeStyle='rgba(0,0,0,.8)'; ctx.lineWidth=leadW; ctx.lineJoin='round';
  for(let j=0;j<rows;j++)for(let i=0;i<=cols;i++){
    const a=P(i,j),b=P(i+1,j),c=P(i,j+1),d=P(i+1,j+1), id=i*31+j*17;
    tri(a,b,c,id); tri(b,d,c,id+7);
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{st.col='#ffffff'; st.shadow='0 0 6px rgba(0,0,0,.9), 0 3px 18px rgba(0,0,0,.8)';};
""",
}
