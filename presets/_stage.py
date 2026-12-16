"""Shared base for presets that draw their own words (HOOKS.stage). The engine's word layout,
pen lines and effects are skipped, so each of these styles owns the whole frame."""
from presets._color import make_palette
from presets._rand import JS as RJS

JS = RJS + r"""
const U=Math.min(W,H)/1080, TALL=H>W;
const opt=(key,list,i)=>list.includes(D.opt[key])?D.opt[key]:pick(list,i);
const LINES=[];
T.forEach(k=>{
  let L=LINES[LINES.length-1];
  if(!L||L.li!==k.li){ L={li:k.li,sec:k.sec,words:[],s:k.start,e:k.end}; LINES.push(L); }
  const parts=k.text.trim().split(/\s+/), d=(k.end-k.start)/parts.length;
  parts.forEach((w,i)=>L.words.push({w,s:k.start+d*i,e:k.start+d*(i+1),sec:k.sec,li:k.li}));
  L.e=k.end;
});
const WORDS=LINES.flatMap(L=>L.words); WORDS.forEach((w,i)=>w.i=i);
const lastAt=(arr,t)=>{let n=-1; for(let i=0;i<arr.length;i++){ if(arr[i].s<=t) n=i; else break; } return n;};
const prog=(t,s,d)=>clamp((t-s)/d);
const box=(c,x,y,w,h,r)=>{c.beginPath(); c.roundRect(x,y,w,h,Math.max(0,Math.min(r,w/2,h/2)));};
const fill=(c,col)=>{c.fillStyle=col; c.fillRect(0,0,W,H);};
const grad=(c,a,b)=>{const g=c.createLinearGradient(0,0,0,H); g.addColorStop(0,a); g.addColorStop(1,b); fill(c,g);};
const txt=(c,s,x,y,size,font,col,align='center',max)=>{c.font=`800 ${size}px ${font}`; c.fillStyle=col; c.textAlign=align; c.textBaseline='middle';
  const w=c.measureText(s).width; if(max&&w>max){c.font=`800 ${size*max/w}px ${font}`;} c.fillText(s,x,y);};
"""


def preset(name, code, category, order, options, js, hues=(0.0, 1.0)):
    def pal(r):
        return make_palette(r, hues=hues, bg_s=(.25, .6), bg_l=(.07, .14), accent_s=(.7, 1.0), accent_l=(.55, .68))

    return {
        "name": name, "code": code, "category": category, "order": order, "own_words": True,
        "options": {k: {"label": label, "choices": choices} for k, (label, choices) in options.items()},
        "palette_fn": pal, "keep_colors": True, "size": 1.0,
        "arr": lambda r: ["fade"], "paths": ["straight"], "bgs": ["solid-gradient"],
        "js": JS + js,
    }
