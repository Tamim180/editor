from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.75, .95), (.8, .92), (.5, .62)])
    return make_palette(r, hues=hues, bg_s=(.5, .9), bg_l=(.1, .2), accent_s=(.8, 1.0), accent_l=(.62, .74),
                        accent_offsets=(.33, -.33, .5, .17, -.17))


PRESET = {
    "name": "vaporwave", "code": "vaporwave", "category": "artistic", "order": 410,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "pop", "rise", "slide", "zoom", "glitch", "wipe"], 3),
    "paths": ["curve", "straight", "fly", "wave", "circuit"],
    "bgs": ["solid-gradient", "radial-glow", "subtle-grid"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "'Arial Black', Arial, sans-serif", "Verdana, Geneva, sans-serif",
              "'Courier New', Courier, monospace"],
    "js": RJS + r"""
const nShape=Math.floor(between(2,5,1)), chk=between(60,110,3), horizon=between(.52,.64,4), moonOn=pick([0,1],5), spinS=between(.2,.7,6);
const MODELS=[
  {v:[[-1,-1,-1],[1,-1,-1],[1,1,-1],[-1,1,-1],[-1,-1,1],[1,-1,1],[1,1,1],[-1,1,1]],e:[[0,1],[1,2],[2,3],[3,0],[4,5],[5,6],[6,7],[7,4],[0,4],[1,5],[2,6],[3,7]]},
  {v:[[-1,1,-1],[1,1,-1],[1,1,1],[-1,1,1],[0,-1.2,0]],e:[[0,1],[1,2],[2,3],[3,0],[0,4],[1,4],[2,4],[3,4]]},
  {v:[[1,0,0],[-1,0,0],[0,1,0],[0,-1,0],[0,0,1],[0,0,-1]],e:[[0,2],[0,3],[0,4],[0,5],[1,2],[1,3],[1,4],[1,5],[2,4],[2,5],[3,4],[3,5]]}
];
const proj=(v,ax,ay,cx,cy,s)=>{let x=v[0],y=v[1],z=v[2],c=Math.cos(ay),sn=Math.sin(ay),x2=x*c+z*sn,z2=-x*sn+z*c; c=Math.cos(ax); sn=Math.sin(ax);
  const y2=y*c-z2*sn,z3=y*sn+z2*c,f=1/(1+z3*.25); return [cx+x2*s*f,cy+y2*s*f];};
HOOKS.background=(ctx,t,pal)=>{
  const hy=H*horizon; ctx.save();
  let g=ctx.createLinearGradient(0,0,0,hy); g.addColorStop(0,pal.bg1); g.addColorStop(1,mixa(pal.accent,pal.bg2,.5,1)); ctx.fillStyle=g; ctx.fillRect(0,0,W,hy);
  if(moonOn){const r=W*.16; g=ctx.createLinearGradient(0,hy*.25,0,hy*.25+2*r); g.addColorStop(0,pal.text); g.addColorStop(1,pal.accent);
    ctx.globalAlpha=.85; ctx.fillStyle=g; ctx.beginPath(); ctx.arc(W/2,hy*.5,r,0,TAU); ctx.fill();}
  ctx.globalAlpha=1;
  for(let i=0;i<nShape;i++){
    const m=MODELS[Math.floor(rnd(i+3)*3)], cx=W*(.15+.7*rnd(i+5))+30*Math.sin(t*.3+i), cy=hy*(.25+.5*rnd(i+7))+18*Math.sin(t*.4+i*2), s=W*(.05+.05*rnd(i+9));
    ctx.strokeStyle=(i%2)?pal.accent:pal.text; ctx.globalAlpha=.55; ctx.lineWidth=3;
    const pts=m.v.map(v=>proj(v,t*spinS*.7+i,t*spinS+i*2,cx,cy,s));
    ctx.beginPath(); for(const e of m.e){ctx.moveTo(pts[e[0]][0],pts[e[0]][1]); ctx.lineTo(pts[e[1]][0],pts[e[1]][1]);} ctx.stroke();
  }
  ctx.globalAlpha=1;
  g=ctx.createLinearGradient(0,hy,0,H); g.addColorStop(0,pal.bg2); g.addColorStop(1,pal.bg1); ctx.fillStyle=g; ctx.fillRect(0,hy,W,H-hy);
  const rows=12; for(let i=0;i<rows;i++){
    const p0=((i/rows)+t*.05)%1, p1=(((i+1)/rows)+t*.05)%1; if(p1<p0) continue;
    const y0=hy+(H-hy)*p0*p0, y1=hy+(H-hy)*p1*p1;
    for(let j=-8;j<8;j++){
      if(((i+j+Math.floor(t*.05*rows))&1)===0) continue;
      const w0=(y0-hy)*chk/60, w1=(y1-hy)*chk/60;
      ctx.fillStyle=rgba(pal.accent,.1); ctx.beginPath(); ctx.moveTo(W/2+j*w0,y0); ctx.lineTo(W/2+(j+1)*w0,y0); ctx.lineTo(W/2+(j+1)*w1,y1); ctx.lineTo(W/2+j*w1,y1); ctx.closePath(); ctx.fill();
    }
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 20px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
