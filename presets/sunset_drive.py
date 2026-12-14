from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.75, .95), (0.0, .08), (.55, .7), (.85, 1.05)])
    return make_palette(r, hues=hues, bg_s=(.5, .9), bg_l=(.07, .16), accent_s=(.8, 1.0), accent_l=(.55, .68),
                        accent_offsets=(0.0, .08, -.08, .17, -.17, .5))


PRESET = {
    "name": "sunset-drive", "code": "sunset-drive", "category": "chill", "order": 260,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "rise", "pop", "slide", "zoom", "blurin"], 3),
    "paths": ["curve", "wave", "fly", "straight"],
    "bgs": ["solid-gradient", "radial-glow"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "Verdana, Geneva, sans-serif", "'Arial Black', Arial, sans-serif",
              "Georgia, 'Times New Roman', serif"],
    "js": RJS + r"""
const sunYf=between(.2,.38,1), sunRf=between(.16,.26,2), nStripes=Math.floor(between(5,9,3)), gridSp=between(.25,.8,4),
  horizonF=between(.5,.62,5), hillsOn=pick([0,1,1],6), starsOn=pick([0,1],7), sunMix=between(.2,.7,8);
HOOKS.background=(ctx,t,pal)=>{
  const hy=H*horizonF, sx=W/2, sy=H*sunYf, R=W*sunRf;
  ctx.save();
  if(starsOn){ctx.fillStyle=pal.text; for(let i=0;i<70;i++){ctx.globalAlpha=.2+.6*rnd(i)*(.5+.5*Math.sin(t*2+i)); ctx.fillRect(rnd(i+1+D.seed%89)*W,rnd(i+7)*hy*.85,2,2);}}
  let g=ctx.createRadialGradient(sx,sy,R*.6,sx,sy,R*2.4); g.addColorStop(0,rgba(pal.accent,.35)); g.addColorStop(1,rgba(pal.accent,0));
  ctx.fillStyle=g; ctx.globalAlpha=1; ctx.fillRect(0,0,W,hy);
  g=ctx.createLinearGradient(0,sy-R,0,sy+R); g.addColorStop(0,pal.accent); g.addColorStop(1,mix(pal.accent,pal.text,sunMix));
  ctx.fillStyle=g; ctx.globalAlpha=.92; ctx.beginPath(); ctx.arc(sx,sy,R,0,TAU); ctx.fill();
  ctx.fillStyle=pal.bg1; ctx.globalAlpha=1;
  for(let i=0;i<nStripes;i++){const y=sy+R*(.05+.9*i/nStripes), h=R*(.03+.05*i/nStripes); ctx.fillRect(sx-R-2,y,2*R+4,h);}
  if(hillsOn){ctx.beginPath(); ctx.moveTo(0,hy); for(let x=0;x<=W;x+=20) ctx.lineTo(x,hy-(30+70*Math.abs(Math.sin(x*.004+V(11)*6)*Math.sin(x*.011+V(12)*6)))); ctx.lineTo(W,hy); ctx.closePath(); ctx.fill();}
  g=ctx.createLinearGradient(0,hy,0,H); g.addColorStop(0,pal.bg2); g.addColorStop(1,pal.bg1); ctx.fillStyle=g; ctx.fillRect(0,hy,W,H-hy);
  ctx.strokeStyle=pal.accent; ctx.lineWidth=2;
  for(let i=0;i<14;i++){const p=((i/14)+t*gridSp*.2)%1, y=hy+(H-hy)*p*p; ctx.globalAlpha=.06+.3*p; ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke();}
  for(let j=-12;j<=12;j++){ctx.globalAlpha=.14; ctx.beginPath(); ctx.moveTo(W/2+j*16,hy); ctx.lineTo(W/2+j*W*.13,H); ctx.stroke();}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 18px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
