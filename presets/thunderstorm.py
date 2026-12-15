from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    hues = r.choice([(.55, .72), (.6, .8), (0.0, 1.0)])
    return make_palette(r, hues=hues, bg_s=(.15, .5), bg_l=(.02, .07), accent_s=(.2, .7), accent_l=(.65, .85),
                        text_s=(0, .2))


PRESET = {
    "name": "thunderstorm", "code": "thunderstorm", "category": "dark", "order": 350,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["flicker", "fade", "slam", "zoom", "drop", "wipe", "letters"], 3),
    "paths": ["lightning", "fly", "zigzag", "curve", "dotted"],
    "bgs": ["solid-gradient", "radial-glow", "aurora"],
    "size": (1.0, 1.25),
    "fonts": ["Impact, 'Arial Narrow Bold', sans-serif", "Georgia, 'Times New Roman', serif",
              "'Arial Black', Arial, sans-serif", "'Trebuchet MS', sans-serif"],
    "js": RJS + r"""
const nRain=Math.floor(between(120,300,1)), ang=between(.08,.35,2)*pick([-1,1],3), rainSp=between(900,1600,4),
  boltRate=between(3.5,9,5), flashAmt=between(.35,.7,6), cloudOn=pick([0,1],7);
const boltAt=t=>{const n=Math.floor(t/boltRate); for(let j=n;j>=Math.max(0,n-1);j--){const bt=j*boltRate+boltRate*(.2+.6*rnd(j*7+D.seed%53)); if(t>=bt&&t-bt<.7) return {age:t-bt,id:j};} return null;};
HOOKS.background=(ctx,t,pal)=>{
  ctx.save();
  if(cloudOn) for(let i=0;i<6;i++){
    const x=W*(.1+.8*rnd(i))+30*Math.sin(t*.1+i), r=W*.38, g=ctx.createRadialGradient(x,H*.05,0,x,H*.05,r);
    g.addColorStop(0,'rgba(0,0,0,.55)'); g.addColorStop(1,'rgba(0,0,0,0)'); ctx.fillStyle=g; ctx.fillRect(x-r,0,2*r,r*1.2);
  }
  ctx.strokeStyle=pal.text; ctx.lineWidth=1.4;
  for(let i=0;i<nRain;i++){
    const sp=rainSp*(.6+.8*rnd(i+3)), len=30+50*rnd(i+5), yy=((t*sp+rnd(i+7)*H*1.4)%(H*1.4))-H*.2, xx=wrap(rnd(i+9)*W+Math.tan(ang)*yy,W);
    ctx.globalAlpha=.1+.22*rnd(i+11); ctx.beginPath(); ctx.moveTo(xx,yy); ctx.lineTo(xx+Math.sin(ang)*len,yy+Math.cos(ang)*len); ctx.stroke();
  }
  const b=boltAt(t);
  if(b&&b.age<.4){
    const fl=Math.max(0,1-b.age*5)*(b.age>.18?.6:1);
    ctx.globalAlpha=flashAmt*fl; ctx.fillStyle=pal.text; ctx.fillRect(0,0,W,H);
    ctx.strokeStyle='#fff'; ctx.shadowColor=pal.accent; ctx.shadowBlur=26; ctx.lineWidth=4; ctx.globalAlpha=Math.max(0,1-b.age*2.5);
    let x=W*(.2+.6*rnd(b.id+3)), y=0; const endY=H*(.5+.25*rnd(b.id+5)); ctx.beginPath(); ctx.moveTo(x,y);
    const pts=[]; let j=0;
    while(y<endY){x+=(rnd(b.id*13+j)-.5)*90; y+=H*.03+H*.05*rnd(b.id*17+j); ctx.lineTo(x,y); pts.push([x,y]); j++;}
    ctx.stroke(); ctx.lineWidth=2;
    pts.forEach((p,n)=>{ if(n%4===1&&rnd(b.id*19+n)>.4){ctx.beginPath(); ctx.moveTo(p[0],p[1]); let bx=p[0],by=p[1]; for(let s=0;s<4;s++){bx+=(rnd(b.id*23+n*5+s)-.3)*70; by+=H*.03; ctx.lineTo(bx,by);} ctx.stroke();}});
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal, b=boltAt(t); st.col=P.text; st.shadow=`0 0 18px ${P.accent}, 0 3px 14px rgba(0,0,0,.8)`; if(b&&b.age<.2) st.sc*=1.03;};
""",
}
