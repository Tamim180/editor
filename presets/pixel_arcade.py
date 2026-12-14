from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=(0, 1), bg_s=(.5, .9), bg_l=(.04, .1), accent_s=(.85, 1.0), accent_l=(.5, .62),
                        text_s=(0, .1))


PRESET = {
    "name": "pixel-arcade", "code": "pixel-arcade", "category": "energetic", "order": 320,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["drop", "pop", "slam", "flicker", "zoom", "glitch"], 3),
    "paths": ["circuit", "straight", "zigzag", "fly"],
    "bgs": ["solid-gradient", "subtle-grid"],
    "size": (1.0, 1.2),
    "fonts": ["'Courier New', Courier, monospace", "Impact, 'Arial Narrow Bold', sans-serif",
              "'Arial Black', Arial, sans-serif"],
    "js": RJS + r"""
const px=Math.floor(between(6,12,1)), scroll=pick(['left','right','down','up'],2), starsN=Math.floor(between(30,80,3)),
  frameOn=pick([0,1],4), crt=pick([0,1,1],5);
HOOKS.background=(ctx,t,pal)=>{
  ctx.save();
  for(let L=0;L<2;L++){
    const size=px*(L+1);
    for(let i=0;i<starsN;i++){
      const id=i+L*300, sp=(20+60*(L+1))*(.5+rnd(id));
      let x=rnd(id+1)*W, y=rnd(id+2)*H;
      if(scroll==='left') x=wrap(x-t*sp,W); else if(scroll==='right') x=wrap(x+t*sp,W); else if(scroll==='down') y=wrap(y+t*sp,H); else y=wrap(y-t*sp,H);
      ctx.globalAlpha=.2+.4*rnd(id+3); ctx.fillStyle=(i%3)?pal.text:pal.accent;
      ctx.fillRect(Math.floor(x/size)*size,Math.floor(y/size)*size,size,size);
    }
  }
  if(frameOn){
    ctx.globalAlpha=.8; ctx.fillStyle=pal.accent;
    for(let x=0;x<W;x+=px*3){ctx.fillRect(x,0,px*2,px); ctx.fillRect(x,H-px,px*2,px);}
    for(let y=0;y<H;y+=px*3){ctx.fillRect(0,y,px,px*2); ctx.fillRect(W-px,y,px,px*2);}
  }
  ctx.restore();
};
HOOKS.top=(c,t,pal)=>{
  if(!crt) return;
  c.save(); c.globalAlpha=.1; c.fillStyle='#000';
  for(let y=0;y<H;y+=px) c.fillRect(0,y,W,Math.max(1,px/3));
  c.restore();
};
HOOKS.overWord=(ctx,k,t,pal)=>{
  const u=t-k.start; if(u<0||u>.5) return;
  const r=u/.5; ctx.save(); ctx.fillStyle=pal.accent; ctx.globalAlpha=1-r;
  for(let i=0;i<10;i++){
    const a=i/10*TAU, d=(40+120*rnd(k.seed+i))*r, s=px*(1+Math.floor(2*rnd(i+3)));
    ctx.fillRect(Math.round((k.x+Math.cos(a)*d)/px)*px,Math.round((k.y+Math.sin(a)*d)/px)*px,s,s);
  }
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`${px*.4}px ${px*.4}px 0 ${P.accent}`;};
""",
}
