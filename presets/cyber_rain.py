from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.5, .9), bg_l=(.03, .09), accent_s=(.9, 1.0), accent_l=(.5, .64),
                        accent_offsets=(0.0, .5, .33, -.33, .17, -.17))


PRESET = {
    "name": "cyber-rain", "code": "cyber-rain", "category": "energetic", "order": 380,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["glitch", "flicker", "zoom", "pop", "slam", "drop", "wipe"], 3),
    "paths": ["circuit", "zigzag", "straight", "fly", "lightning"],
    "bgs": ["solid-gradient", "radial-glow", "subtle-grid"],
    "size": (1.0, 1.25),
    "fonts": ["'Courier New', Courier, monospace", "Impact, 'Arial Narrow Bold', sans-serif",
              "Verdana, Geneva, sans-serif", "'Arial Black', Arial, sans-serif"],
    "js": RJS + r"""
const nLay=Math.floor(between(2,4,1)), bW=between(60,140,2), maxH=between(.22,.42,3), winOn=between(.25,.6,4),
  nSign=Math.floor(between(2,6,5)), nRain=Math.floor(between(80,200,6)), haze=between(.15,.35,7);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save();
  const g=ctx.createLinearGradient(0,H*.5,0,H); g.addColorStop(0,rgba(pal.accent,0)); g.addColorStop(1,rgba(pal.accent,haze));
  ctx.fillStyle=g; ctx.fillRect(0,H*.5,W,H*.5);
  for(let L=0;L<nLay;L++){
    const depth=(L+1)/nLay, base=H*(1-.015*(nLay-L));
    for(let n=0;n*bW*.9<W;n++){
      const id=n+L*40, h=H*maxH*(.35+.65*rnd(id+3))*(.45+.55*depth), x=n*bW*.9, w=bW*(.7+.4*rnd(id+5));
      ctx.globalAlpha=1; ctx.fillStyle=rgba(pal.bg1,.55+.4*depth); ctx.fillRect(x,base-h,w,h);
      const cols=Math.max(2,Math.floor(w/22)), rows=Math.max(2,Math.floor(h/30));
      for(let r=0;r<rows;r++)for(let c=0;c<cols;c++){
        const q=rnd(id*13+r*7+c*3); if(q>winOn) continue;
        const lit=rnd(id*5+r+c+Math.floor(t*.25+q*9))>.25; if(!lit) continue;
        ctx.globalAlpha=.35+.35*depth; ctx.fillStyle=((c+r)%3)?pal.text:pal.accent; ctx.fillRect(x+6+c*(w-12)/cols,base-h+8+r*(h-14)/rows,6,9);
      }
      if(L===nLay-1&&n%Math.max(2,Math.floor(12/nSign))===0){
        const fl=(rnd(Math.floor(t*6)+n)>.12)?1:.25;
        ctx.globalAlpha=.9*fl; ctx.strokeStyle=(n%2)?pal.accent:pal.text; ctx.shadowColor=ctx.strokeStyle; ctx.shadowBlur=16; ctx.lineWidth=3;
        ctx.strokeRect(x+w*.15,base-h*.8,w*.7,h*.16); ctx.shadowBlur=0;
      }
    }
  }
  ctx.strokeStyle=pal.text; ctx.lineWidth=1.3;
  for(let i=0;i<nRain;i++){
    const sp=900*(.6+.8*rnd(i+3)), yy=((t*sp+rnd(i+7)*H*1.4)%(H*1.4))-H*.2, xx=rnd(i+9)*W, len=26+40*rnd(i+5);
    ctx.globalAlpha=.1+.2*rnd(i+11); ctx.beginPath(); ctx.moveTo(xx,yy); ctx.lineTo(xx-len*.12,yy+len); ctx.stroke();
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 20px ${P.accent}, 0 3px 14px rgba(0,0,0,.7)`;};
""",
}
