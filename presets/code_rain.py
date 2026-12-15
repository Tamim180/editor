from presets._color import make_palette
from presets._rand import JS as RJS


def _pal(r):
    return make_palette(r, hues=r.choice([(.28, .42), (.45, .55), (0.0, 1.0)]), bg_s=(.3, .8), bg_l=(.01, .05),
                        accent_s=(.85, 1.0), accent_l=(.5, .66), accent_offsets=(0.0, .05, -.05, .17, .5))


PRESET = {
    "name": "code-rain", "code": "code-rain", "category": "dark", "order": 470,
    "palette_fn": _pal, "keep_colors": True,
    "arr": lambda r: r.sample(["glitch", "flicker", "letters", "wipe", "fade", "zoom", "drop"], 3),
    "paths": ["circuit", "straight", "zigzag", "fly", "dotted"],
    "bgs": ["solid-gradient", "subtle-grid", "radial-glow"],
    "size": (1.0, 1.25),
    "fonts": ["'Courier New', Courier, monospace", "Impact, 'Arial Narrow Bold', sans-serif", "Verdana, Geneva, sans-serif"],
    "js": RJS + r"""
const fs=Math.floor(between(18,30,1)), trail=Math.floor(between(8,18,2)), spdC=between(.8,2.4,3), setK=pick(['kana','binary','hex','lyrics','symbols'],4), alphaC=between(.3,.5,5);
const SETS={kana:[...'\uff66\uff67\uff68\uff69\uff6a\uff6b\uff6c\uff6d\uff6e\uff6f\uff71\uff72\uff73\uff74\uff75\uff76\uff77\uff78\uff79\uff7a\uff7b\uff7c\uff7d\uff7e\uff7f\uff80\uff81\uff82\uff83\uff84\uff85\uff86\uff87\uff88\uff89'],
  binary:['0','1'], hex:[...'0123456789ABCDEF'], symbols:[...'+-*/=<>#$%&@?!~^'], lyrics:[]};
const lyr=[...new Set(T.map(k=>k.text).join('').replace(/\s/g,'').toUpperCase())]; SETS.lyrics=lyr.length?lyr:[...'ABCDEFGHIJKLMNOPQRSTUVWXYZ'];
HOOKS.background=(ctx,t,pal)=>{
  const set=SETS[setK], nC=Math.floor(W/fs), c0=curTok(t), hp=heldAt(t);
  ctx.save(); ctx.font='bold '+fs+'px monospace'; ctx.textAlign='center'; ctx.textBaseline='middle';
  for(let c=0;c<nC;c++){
    const sp=(160+240*rnd(c+3))*spdC*(1+hp), head=((t*sp+rnd(c+5)*H*1.5)%(H*1.5))-H*.2, x=c*fs+fs/2;
    for(let r=0;r<trail;r++){
      const y=head-r*fs*1.1; if(y<-fs||y>H+fs) continue;
      const ch=set[Math.floor(rnd(c*31+r*7+Math.floor(t*(r===0?9:3)))*set.length)%set.length];
      ctx.globalAlpha=alphaC*(1-r/trail)*(r===0?1.6:1); ctx.fillStyle=r===0?pal.text:pal.accent; ctx.fillText(ch,x,y);
    }
  }
  if(c0){ctx.globalAlpha=.1; ctx.fillStyle=pal.accent; ctx.fillRect(0,c0.y-c0.size*.8,W,c0.size*1.6);}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{const P=SE[k.sec].pal; st.col=P.text; st.shadow=`0 0 18px ${P.accent}, 0 0 8px rgba(0,0,0,.9), 0 3px 14px rgba(0,0,0,.8)`;};
""",
}
