from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.5, .9), bg_l=(.03, .09), accent_s=(.85, 1.0), accent_l=(.55, .68),
                        accent_offsets=(0.0, .17, -.17, .33, -.33, .5))


PRESET = {
    "name": "disco-ball", "code": "disco-ball", "category": "energetic", "order": 460,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["pop", "slam", "zoom", "drop", "spin", "slide", "flicker"], 3),
    "paths": ["fly", "straight", "curve", "zigzag", "loop"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.25),
    "fonts": ["'Arial Black', Arial, sans-serif", "Impact, 'Arial Narrow Bold', sans-serif", "'Trebuchet MS', sans-serif",
              "Verdana, Geneva, sans-serif"],
    "js": RJS + r"""
const nBeam=Math.floor(between(4,9,1)), ballX=between(.3,.7,2), ballR=between(.07,.12,3), sweep=between(.15,.5,4), nSpark=Math.floor(between(30,80,5)), beamW=between(.05,.12,6);
HOOKS.background=(ctx,t,pal)=>{
  const cx=W*ballX, cy=H*.1, R=W*ballR, act=activity(t), hp=heldAt(t);
  ctx.save(); ctx.globalCompositeOperation='screen';
  for(let b=0;b<nBeam;b++){
    const ang=Math.PI/2+Math.sin(t*sweep+b*1.3)*1.1+(b-nBeam/2)*.18, len=H*1.3, w=beamW*(1+.5*hp);
    const c=(b%3===0)?pal.accent:(b%3===1?pal.text:mixa(pal.accent,pal.text,.5,1)), g=ctx.createLinearGradient(cx,cy,cx+Math.cos(ang)*len,cy+Math.sin(ang)*len);
    g.addColorStop(0,rgba(c,.26*(.6+.4*act))); g.addColorStop(1,rgba(c,0)); ctx.fillStyle=g;
    ctx.beginPath(); ctx.moveTo(cx,cy); ctx.lineTo(cx+Math.cos(ang-w)*len,cy+Math.sin(ang-w)*len); ctx.lineTo(cx+Math.cos(ang+w)*len,cy+Math.sin(ang+w)*len); ctx.closePath(); ctx.fill();
  }
  ctx.globalCompositeOperation='source-over';
  for(let i=0;i<nSpark;i++){
    const f=.5+.5*Math.sin(t*(2+3*rnd(i+1))+i*2); ctx.globalAlpha=.1+.6*f*(.5+.5*act); ctx.fillStyle=(i%2)?pal.text:pal.accent;
    star(ctx,rnd(i+3+D.seed%83)*W,H*(.25+.75*rnd(i+5)),3+6*rnd(i+7)*f); ctx.fill();
  }
  ctx.globalAlpha=.6; ctx.strokeStyle=pal.text; ctx.lineWidth=2; ctx.beginPath(); ctx.moveTo(cx,0); ctx.lineTo(cx,cy-R); ctx.stroke();
  const g2=ctx.createRadialGradient(cx-R*.3,cy-R*.3,R*.1,cx,cy,R); g2.addColorStop(0,mixa(pal.text,pal.bg1,.15,1)); g2.addColorStop(1,mixa(pal.text,pal.bg1,.75,1));
  ctx.globalAlpha=1; ctx.fillStyle=g2; ctx.beginPath(); ctx.arc(cx,cy,R,0,TAU); ctx.fill();
  ctx.strokeStyle=rgba('#000000',.35); ctx.lineWidth=1.5;
  for(let k=1;k<6;k++){ctx.beginPath(); ctx.ellipse(cx,cy,R,R*Math.abs(Math.cos(k/6*Math.PI/2)),0,0,TAU); ctx.stroke();}
  for(let k=0;k<8;k++){const lon=(k/8)*TAU+t*.7; ctx.beginPath(); ctx.ellipse(cx,cy,R*Math.abs(Math.sin(lon)),R,0,0,TAU); ctx.stroke();}
  ctx.fillStyle='#ffffff';
  for(let j=0;j<40;j++){const lon=(j*2.4+t*.7)%TAU, lat=(rnd(j+3)-.5)*2.6; if(Math.cos(lon)<=0) continue;
    ctx.globalAlpha=.3+.7*(rnd(Math.floor(t*6)+j)>.6?1:.2); ctx.fillRect(cx+R*Math.sin(lon)*Math.cos(lat)-3,cy+R*Math.sin(lat)-3,6,6);}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 22px ${P.accent}, 0 3px 14px rgba(0,0,0,.7)`;};
""",
}
