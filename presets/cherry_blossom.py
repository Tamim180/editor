from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.9, 1.0), (.93, 1.03), (.78, .9), (.0, .05)])
    return make_palette(r, hues=hues, bg_s=(.3, .7), bg_l=(.06, .16), accent_s=(.55, .9), accent_l=(.72, .86),
                        text_l=(.93, .98), accent_offsets=(0.0, .03, -.03, .08))


PRESET = {
    "name": "cherry-blossom", "code": "cherry-blossom", "category": "romantic", "order": 360,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "slide", "wipe", "pop"], 3),
    "paths": ["curve", "wave", "fly", "dotted", "loop"],
    "bgs": ["solid-gradient", "radial-glow", "soft-particles"],
    "size": (1.0, 1.2),
    "fonts": ["'Brush Script MT', 'Segoe Script', 'Lucida Handwriting', cursive", "Georgia, 'Times New Roman', serif",
              "'Palatino Linotype', Palatino, serif", "'Trebuchet MS', sans-serif"],
    "js": RJS + r"""
const nPet=Math.floor(between(40,100,1)), wind=between(20,120,2), sizeP=between(.8,1.6,3), side=pick([-1,1],4), flut=between(1,3,5), branchOn=pick([0,1,1],6);
const petal=(ctx,x,y,s,rot,flip)=>{ctx.save(); ctx.translate(x,y); ctx.rotate(rot); ctx.scale(1,flip); ctx.beginPath(); ctx.moveTo(0,-s);
  ctx.bezierCurveTo(s*.9,-s*.7,s*.7,s*.5,0,s); ctx.bezierCurveTo(-s*.7,s*.5,-s*.9,-s*.7,0,-s); ctx.fill(); ctx.restore();};
HOOKS.background=(ctx,t,pal)=>{
  ctx.save();
  if(branchOn){
    const pts=[]; for(let j=0;j<=8;j++) pts.push([W*(side>0?1:0)-side*(j/8)*W*.55+4*Math.sin(t*.5+j), H*.06+(j/8)*H*.12+18*Math.sin(j*1.3+V(8)*6)+3*Math.sin(t*.6+j)]);
    ctx.strokeStyle='rgba(0,0,0,.6)'; ctx.lineCap='round';
    for(let j=0;j<8;j++){ctx.lineWidth=16-j*1.5; ctx.globalAlpha=1; ctx.beginPath(); ctx.moveTo(pts[j][0],pts[j][1]); ctx.lineTo(pts[j+1][0],pts[j+1][1]); ctx.stroke();}
    ctx.fillStyle=pal.accent;
    for(let j=1;j<=8;j++){
      const ex=pts[j][0]-side*30*rnd(j+2), ey=pts[j][1]+60*rnd(j+4)+10;
      ctx.strokeStyle='rgba(0,0,0,.55)'; ctx.lineWidth=5; ctx.beginPath(); ctx.moveTo(pts[j][0],pts[j][1]); ctx.lineTo(ex,ey); ctx.stroke();
      for(const q of [pts[j],[ex,ey]]) for(let p=0;p<5;p++){const a=p/5*TAU+t*.1; ctx.globalAlpha=.8; ctx.beginPath(); ctx.arc(q[0]+Math.cos(a)*9,q[1]+Math.sin(a)*9,7,0,TAU); ctx.fill();}
    }
  }
  for(let i=0;i<nPet;i++){
    const sp=40+70*rnd(i+3), y=((t*sp+rnd(i+5)*H*1.2)%(H*1.2))-H*.1, x=wrap(rnd(i+1)*W+wind*t*(.3+rnd(i+4))+40*Math.sin(t*.7+i),W);
    ctx.fillStyle=(i%3)?pal.accent:mixa(pal.accent,pal.text,.6,1); ctx.globalAlpha=.5+.4*rnd(i+8);
    petal(ctx,x,y,(6+10*rnd(i+11))*sizeP,t*(.5+rnd(i+7))*flut+i,Math.cos(t*(1+rnd(i+9))*flut+i));
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 20px ${P.accent}, 0 3px 14px rgba(0,0,0,.55)`;};
""",
}
