from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=r.choice([(0.0, .1), (0.02, .12), (.95, 1.04)]), bg_s=(.4, .8), bg_l=(.02, .07),
                        accent_s=(.85, 1.0), accent_l=(.5, .62), text_l=(.9, .97), accent_offsets=(0.0, .03, -.03, .06))


PRESET = {
    "name": "campfire", "code": "campfire", "category": "romantic", "order": 390,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "blurin", "pop", "slide", "letters", "wipe"], 3),
    "paths": ["curve", "wave", "fly", "dotted", "loop"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.2),
    "fonts": ["Georgia, 'Times New Roman', serif", "'Palatino Linotype', Palatino, serif", "'Trebuchet MS', sans-serif",
              "'Brush Script MT', 'Segoe Script', cursive"],
    "js": RJS + r"""
const nEmb=Math.floor(between(30,80,1)), fxp=between(.3,.7,2), flameH=between(.12,.26,3), flick=between(3,7,4), smoke=pick([0,1],5), windK=between(-40,40,6);
HOOKS.background=(ctx,t,pal)=>{
  const cx=W*fxp, cy=H*.96, f=.85+.15*Math.sin(t*flick)+.1*Math.sin(t*flick*2.3+1);
  ctx.save(); ctx.globalCompositeOperation='screen';
  let g=ctx.createRadialGradient(cx,cy,0,cx,cy,H*.7*f); g.addColorStop(0,rgba(pal.accent,.35)); g.addColorStop(1,rgba(pal.accent,0));
  ctx.fillStyle=g; ctx.fillRect(0,0,W,H);
  for(let i=0;i<7;i++){
    const w=W*(.05+.04*rnd(i+1)), h=H*flameH*(.6+.5*rnd(i+3))*f*(1+.15*Math.sin(t*(4+3*rnd(i))+i)), dx=(rnd(i+5)-.5)*W*.12+8*Math.sin(t*3+i);
    ctx.beginPath(); ctx.moveTo(cx+dx-w,cy); ctx.bezierCurveTo(cx+dx-w,cy-h*.5,cx+dx-w*.2,cy-h*.7,cx+dx,cy-h);
    ctx.bezierCurveTo(cx+dx+w*.2,cy-h*.7,cx+dx+w,cy-h*.5,cx+dx+w,cy); ctx.closePath();
    g=ctx.createLinearGradient(0,cy-h,0,cy); g.addColorStop(0,rgba(pal.text,.0)); g.addColorStop(.45,rgba(pal.accent,.55)); g.addColorStop(1,rgba(pal.text,.7));
    ctx.fillStyle=g; ctx.fill();
  }
  ctx.globalCompositeOperation='source-over';
  for(let i=0;i<nEmb;i++){
    const life=(t*(30+60*rnd(i))+rnd(i+3)*H)%(H*.9), y=cy-life, x=cx+(rnd(i+5)-.5)*W*.4+windK*life/H+20*Math.sin(t+i);
    ctx.globalAlpha=(1-life/(H*.9))*.8; ctx.fillStyle=(i%3)?pal.accent:pal.text; ctx.beginPath(); ctx.arc(x,y,1+2.5*rnd(i+7),0,TAU); ctx.fill();
  }
  if(smoke){
    ctx.strokeStyle=pal.text; ctx.lineWidth=22; ctx.lineCap='round';
    for(let k=0;k<3;k++){ctx.globalAlpha=.04; ctx.beginPath(); for(let j=0;j<=16;j++){const q=j/16; const x=cx+60*Math.sin(q*5+t*.6+k*2)+windK*q*3, y=cy-q*H*.85; if(j===0) ctx.moveTo(x,y); else ctx.lineTo(x,y);} ctx.stroke();}
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 22px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
