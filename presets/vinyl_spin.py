from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(0.02, 0.1), (0.55, 0.7), (0.75, 0.95), (0.28, 0.4)])
    return make_palette(r, hues=hues, bg_s=(.25, .6), bg_l=(.06, .14), accent_s=(.55, .9), accent_l=(.5, .68))


PRESET = {
    "name": "vinyl-spin", "code": "vinyl-spin", "category": "chill", "order": 240,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "pop", "slide", "wipe"], 3),
    "paths": ["curve", "wave", "fly", "loop", "dotted"],
    "bgs": ["solid-gradient", "radial-glow", "aurora"],
    "size": (1.0, 1.2),
    "fonts": ["Georgia, 'Times New Roman', serif", "'Trebuchet MS', sans-serif",
              "'Palatino Linotype', Palatino, serif", "'Brush Script MT', 'Segoe Script', cursive"],
    "js": RJS + r"""
const side=pick([-1,1],1), disc=between(.55,.95,2), spinSp=between(.2,.7,3)*pick([1,-1],4), grooveN=Math.floor(between(16,36,5)),
  armOn=pick([0,1,1],6), cyF=between(.3,.72,7), labelCol=pick(['accent','text'],8);
HOOKS.background=(ctx,t,pal)=>{
  const R=W*disc, cx=W*(side>0?.9:.1), cy=H*cyF, total=T.length?T[T.length-1].vanish:60, prog=clamp(t/Math.max(total,1));
  ctx.save();
  ctx.fillStyle='rgba(0,0,0,.55)'; ctx.beginPath(); ctx.arc(cx,cy,R,0,TAU); ctx.fill();
  ctx.strokeStyle=pal.text; ctx.lineWidth=1.5;
  for(let i=1;i<=grooveN;i++){ctx.globalAlpha=.05+.07*rnd(i+3); ctx.beginPath(); ctx.arc(cx,cy,R*(.32+.66*i/grooveN),0,TAU); ctx.stroke();}
  ctx.translate(cx,cy); ctx.rotate(t*spinSp);
  for(let j=0;j<2;j++){
    ctx.rotate(Math.PI*j);
    const g=ctx.createLinearGradient(0,0,R,0); g.addColorStop(0,'rgba(255,255,255,0)'); g.addColorStop(1,'rgba(255,255,255,.09)');
    ctx.globalAlpha=1; ctx.fillStyle=g; ctx.beginPath(); ctx.moveTo(0,0); ctx.arc(0,0,R,-.18,.18); ctx.closePath(); ctx.fill();
  }
  ctx.globalAlpha=.9; ctx.fillStyle=labelCol==='accent'?pal.accent:pal.text; ctx.beginPath(); ctx.arc(0,0,R*.28,0,TAU); ctx.fill();
  ctx.globalAlpha=1; ctx.strokeStyle=pal.bg1; ctx.lineWidth=4;
  for(let i=0;i<3;i++){ctx.beginPath(); ctx.moveTo(R*.08,0); ctx.lineTo(R*.22,0); ctx.stroke(); ctx.rotate(TAU/3);}
  ctx.fillStyle=pal.bg1; ctx.beginPath(); ctx.arc(0,0,R*.035,0,TAU); ctx.fill();
  ctx.restore();
  if(armOn){
    const px=side>0?W*.96:W*.04, py=H*.05, ex=cx+(side>0?-1:1)*R*(.92-.5*prog), ey=cy-R*.25*(1-prog);
    ctx.save(); ctx.strokeStyle=pal.text; ctx.globalAlpha=.5; ctx.lineWidth=7; ctx.lineCap='round';
    ctx.beginPath(); ctx.moveTo(px,py); ctx.lineTo(ex,ey); ctx.stroke();
    ctx.fillStyle=pal.accent; ctx.beginPath(); ctx.arc(px,py,16,0,TAU); ctx.fill(); ctx.restore();
  }
};
HOOKS.word=(st,k,t)=>{st.col=SE[k.sec].pal.text; st.shadow='0 3px 22px rgba(0,0,0,.65)';};
""",
}
