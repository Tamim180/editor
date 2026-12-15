from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.1, .4), bg_l=(.88, .95), accent_s=(.6, .95), accent_l=(.4, .55),
                        text_l=(.08, .2), text_s=(0, .3), light=True)


PRESET = {
    "name": "doodle-pad", "code": "doodle-pad", "category": "artistic", "order": 440,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["wipe", "fade", "pop", "drop", "slide", "rise", "letters"], 3),
    "paths": ["curve", "loop", "wave", "zigzag", "spiral"],
    "bgs": ["solid-gradient", "subtle-grid"],
    "size": (1.0, 1.2),
    "fonts": ["'Comic Sans MS', 'Marker Felt', 'Segoe Print', cursive", "'Courier New', Courier, monospace",
              "'Trebuchet MS', sans-serif", "Georgia, 'Times New Roman', serif"],
    "js": RJS + r"""
const nDoodle=Math.floor(between(6,12,1)), gapT=between(2.2,4,2), lineK=between(.7,1.4,3), ruled=pick([0,1,1],4), margin=pick([0,1],5);
const KINDS=['star','heart','spiral','squiggle','flower','arrow','loop','zig'];
const doodlePts=(kind,cx,cy,s,seed)=>{
  const P=[],n=70;
  for(let i=0;i<=n;i++){const q=i/n; let x,y;
    if(kind==='star'){const k=Math.floor(q*5),f=q*5-k,a1=(k*2%5)*TAU/5-Math.PI/2,a2=(((k+1)*2)%5)*TAU/5-Math.PI/2; x=cx+s*(Math.cos(a1)*(1-f)+Math.cos(a2)*f); y=cy+s*(Math.sin(a1)*(1-f)+Math.sin(a2)*f);}
    else if(kind==='heart'){const a=q*TAU; x=cx+s*.06*16*Math.pow(Math.sin(a),3); y=cy-s*.06*(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a));}
    else if(kind==='spiral'){const a=q*TAU*3; x=cx+Math.cos(a)*s*q; y=cy+Math.sin(a)*s*q;}
    else if(kind==='squiggle'){x=cx-s+q*2*s; y=cy+Math.sin(q*TAU*3)*s*.3;}
    else if(kind==='flower'){const a=q*TAU, r=s*Math.abs(Math.cos(2.5*a))+s*.1; x=cx+Math.cos(a)*r; y=cy+Math.sin(a)*r;}
    else if(kind==='arrow'){ if(q<.75){const u=q/.75; x=cx-s+u*2*s; y=cy+Math.sin(u*Math.PI)*s*.5;} else {const tx=cx+s,ty=cy,b1=[tx-.35*s,ty-.3*s],b2=[tx-.35*s,ty+.3*s],u=(q-.75)/.25,seg=Math.min(2,Math.floor(u*3)),f=u*3-seg,A=[[tx,ty],b1,[tx,ty]][seg],B=[b1,[tx,ty],b2][seg]; x=A[0]+(B[0]-A[0])*f; y=A[1]+(B[1]-A[1])*f;} }
    else if(kind==='loop'){const a=q*TAU*2; x=cx-s+q*2*s+Math.cos(a)*s*.35; y=cy+Math.sin(a)*s*.35;}
    else{x=cx-s+q*2*s; y=cy+((Math.floor(q*8)%2)?1:-1)*s*.3;}
    P.push([x+(rnd(i*3+seed)-.5)*3,y+(rnd(i*5+seed)-.5)*3]);
  }
  return P;
};
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.strokeStyle=rgba(pal.accent,.18); ctx.lineWidth=2;
  if(ruled) for(let y=140;y<H;y+=64){ctx.beginPath(); ctx.moveTo(0,y); ctx.lineTo(W,y); ctx.stroke();}
  if(margin){ctx.strokeStyle=rgba('#d62828',.35); ctx.beginPath(); ctx.moveTo(110,0); ctx.lineTo(110,H); ctx.stroke();}
  const period=nDoodle*gapT; ctx.lineCap='round'; ctx.lineJoin='round'; ctx.lineWidth=4*lineK;
  for(let i=0;i<nDoodle;i++){
    const local=((t-i*gapT)%period+period)%period, cyc=Math.floor((t-i*gapT)/period); if(local>11) continue;
    const seed=i*7+cyc*31+D.seed%97, kind=KINDS[Math.floor(rnd(seed+1)*KINDS.length)];
    const cx=W*(.12+.76*rnd(seed+3)), cy=H*(.1+.8*rnd(seed+5)), s=W*(.06+.07*rnd(seed+7));
    const pts=doodlePts(kind,cx,cy,s,seed), prog=clamp(local/1.6), n=Math.floor(pts.length*prog), fade=local>10?1-(local-10):1;
    ctx.strokeStyle=(i%2)?pal.accent:pal.text; ctx.globalAlpha=.5*fade; ctx.beginPath();
    for(let j=0;j<=n&&j<pts.length;j++){ if(j===0) ctx.moveTo(pts[j][0],pts[j][1]); else ctx.lineTo(pts[j][0],pts[j][1]); }
    ctx.stroke();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow='none';};
""",
}
