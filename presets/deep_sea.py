from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.5, .62), (.5, .62), (.42, .75), (0.0, 1.0)])
    return make_palette(r, hues=hues, bg_s=(.5, .9), bg_l=(.04, .12), accent_s=(.6, 1.0), accent_l=(.55, .7))


PRESET = {
    "name": "deep-sea", "code": "deep-sea", "category": "chill", "order": 340,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["fade", "blurin", "rise", "drop", "slide", "pop"], 3),
    "paths": ["curve", "wave", "fly", "loop", "dotted"],
    "bgs": ["solid-gradient", "radial-glow", "aurora"],
    "size": (1.0, 1.2),
    "fonts": ["'Trebuchet MS', sans-serif", "Verdana, Geneva, sans-serif", "Georgia, 'Times New Roman', serif"],
    "js": RJS + r"""
const nRay=Math.floor(between(3,7,1)), rayW=between(.08,.2,2), nBub=Math.floor(between(25,60,3)), nPlank=Math.floor(between(30,80,4)),
  rayAng=between(-.35,.35,5), jelly=pick([0,1],6);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save(); ctx.globalCompositeOperation='screen';
  for(let i=0;i<nRay;i++){
    const x0=W*(.15+.7*rnd(i+1))+60*Math.sin(t*.15+i), len=H*(.6+.3*rnd(i+4)), w=W*rayW*(.6+.8*rnd(i+7)), dx=Math.tan(rayAng)*len;
    const g=ctx.createLinearGradient(x0,0,x0+dx,len); g.addColorStop(0,rgba(pal.text,.16*(.6+.4*Math.sin(t*.4+i)))); g.addColorStop(1,rgba(pal.text,0));
    ctx.fillStyle=g; ctx.beginPath(); ctx.moveTo(x0-w*.2,0); ctx.lineTo(x0+w*.2,0); ctx.lineTo(x0+dx+w,len); ctx.lineTo(x0+dx-w,len); ctx.closePath(); ctx.fill();
  }
  ctx.globalCompositeOperation='source-over'; ctx.fillStyle=pal.text;
  for(let i=0;i<nPlank;i++){
    const x=wrap(rnd(i)*W+30*Math.sin(t*.4+i)+t*8*(rnd(i+3)-.5),W), y=wrap(rnd(i+5)*H-t*(6+10*rnd(i+7)),H);
    ctx.globalAlpha=.1+.3*rnd(i+9); ctx.beginPath(); ctx.arc(x,y,1+1.5*rnd(i+11),0,TAU); ctx.fill();
  }
  ctx.strokeStyle=pal.text; ctx.lineWidth=2;
  for(let i=0;i<nBub;i++){
    const r=3+14*rnd(i+11)*rnd(i+13)+3, sp=30+80*rnd(i+17)*(r/12);
    const y=H+30-((t*sp+rnd(i+19)*(H+60))%(H+60)), x=rnd(i+23)*W+r*1.5*Math.sin(t*1.2+i);
    ctx.globalAlpha=.22; ctx.beginPath(); ctx.arc(x,y,r,0,TAU); ctx.stroke();
    ctx.globalAlpha=.3; ctx.beginPath(); ctx.arc(x-r*.3,y-r*.3,r*.25,0,TAU); ctx.stroke();
  }
  if(jelly) for(let j=0;j<2;j++){
    const x=W*(.25+.5*rnd(j+31))+40*Math.sin(t*.3+j*3), y=H*(.3+.4*rnd(j+33))+60*Math.sin(t*.25+j), r=W*(.06+.03*rnd(j+35));
    ctx.fillStyle=rgba(pal.accent,.18); ctx.globalAlpha=1; ctx.beginPath(); ctx.arc(x,y,r,Math.PI,0); ctx.quadraticCurveTo(x,y+r*.35,x-r,y); ctx.fill();
    ctx.strokeStyle=rgba(pal.accent,.3); ctx.lineWidth=2;
    for(let k=-3;k<=3;k++){ctx.beginPath(); ctx.moveTo(x+k*r*.28,y+4); for(let s=1;s<=8;s++) ctx.lineTo(x+k*r*.28+8*Math.sin(t*2+s+k),y+4+s*r*.22); ctx.stroke();}
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 18px ${P.accent}, 0 3px 14px rgba(0,0,0,.6)`;};
""",
}
