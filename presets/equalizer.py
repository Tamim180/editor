from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.4, .9), bg_l=(.03, .08), accent_s=(.9, 1.0), accent_l=(.52, .66))


PRESET = {
    "name": "equalizer", "code": "equalizer", "category": "energetic", "order": 300,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["pop", "slam", "zoom", "drop", "slide", "spin", "glitch"], 3),
    "paths": ["fly", "straight", "zigzag", "lightning", "circuit"],
    "bgs": ["solid-gradient", "radial-glow", "subtle-grid"],
    "size": (1.0, 1.3),
    "fonts": ["Impact, 'Arial Narrow Bold', sans-serif", "'Arial Black', Arial, sans-serif",
              "Verdana, Geneva, sans-serif", "'Trebuchet MS', sans-serif"],
    "js": RJS + r"""
const styleK=pick(['bars','mirror','radial','dots','wave'],1), nBars=Math.floor(between(24,56,2)), posK=pick(['bottom','bottom','top'],3),
  gapK=between(.2,.5,4), maxHk=between(.16,.3,5), colorMode=pick(['solid','grad','alt'],6), sens=between(.7,1.3,7);
const lvl=(i,t,act,hp)=>{
  const base=.14+.5*act+.36*hp, nz=.5+.5*Math.sin(t*(3+7*rnd(i+1))+i*1.7)*Math.sin(t*(1.3+2*rnd(i+9))+i), sh=.55+.45*Math.sin(i/nBars*Math.PI);
  return clamp(base*nz*sh*sens*1.7,.03,1);
};
const colAt=(pal,i)=>colorMode==='solid'?pal.accent:(colorMode==='alt'?(i%2?pal.text:pal.accent):mix(pal.accent,pal.text,i/nBars));
HOOKS.background=(ctx,t,pal)=>{
  const act=activity(t), hp=heldAt(t), bw=(W*.9)/nBars, baseY=posK==='top'?H*.08:H*.92, dirY=posK==='top'?1:-1;
  ctx.save(); ctx.globalAlpha=.55; ctx.lineCap='round';
  if(styleK==='bars'||styleK==='mirror'){
    for(let i=0;i<nBars;i++){
      const h=lvl(i,t,act,hp)*H*maxHk, x=W*.05+i*bw; ctx.fillStyle=colAt(pal,i);
      if(styleK==='bars') ctx.fillRect(x,posK==='top'?baseY:baseY-h,bw*(1-gapK),h); else ctx.fillRect(x,baseY-h/2,bw*(1-gapK),h);
    }
  } else if(styleK==='radial'){
    const R=W*.3, cx=W/2, cy=H*.5; ctx.lineWidth=Math.max(2,(TAU*R/nBars)*(1-gapK));
    for(let i=0;i<nBars;i++){
      const a=i/nBars*TAU+t*.1, h=lvl(i,t,act,hp)*W*.16; ctx.strokeStyle=colAt(pal,i);
      ctx.beginPath(); ctx.moveTo(cx+Math.cos(a)*R,cy+Math.sin(a)*R); ctx.lineTo(cx+Math.cos(a)*(R+h),cy+Math.sin(a)*(R+h)); ctx.stroke();
    }
  } else if(styleK==='dots'){
    for(let i=0;i<nBars;i++){
      const n=Math.floor(lvl(i,t,act,hp)*14), x=W*.05+i*bw+bw*.4; ctx.fillStyle=colAt(pal,i);
      for(let j=0;j<n;j++){ctx.beginPath(); ctx.arc(x,baseY+dirY*j*bw*.9,bw*.3,0,TAU); ctx.fill();}
    }
  } else {
    ctx.fillStyle=pal.accent; ctx.beginPath(); ctx.moveTo(W*.05,baseY);
    for(let i=0;i<=nBars;i++) ctx.lineTo(W*.05+i*bw,baseY+dirY*lvl(i,t,act,hp)*H*maxHk);
    ctx.lineTo(W*.95,baseY); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.sc*=1+.04*activity(t); st.shadow=`0 0 20px ${P.accent}, 0 4px 14px rgba(0,0,0,.7)`;};
""",
}
