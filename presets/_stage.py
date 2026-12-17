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

# Helpers for song-driven styles: line timing, wrapped word layout, held/pop progress, soft glows.
FLOW = r"""
const lineAt=t=>Math.max(0,lastAt(LINES,t+.25));
const mc=document.createElement('canvas').getContext('2d');
function layout(L,size,font,maxW,maxRows){
  for(;;){
    mc.font=`800 ${size}px ${font}`;
    const sp=mc.measureText(' ').width*1.15, rows=[{w:0,items:[]}];
    L.words.forEach(w=>{
      const wd=mc.measureText(w.w).width; let r=rows[rows.length-1];
      if(r.items.length&&r.w+sp+wd>maxW){ r={w:0,items:[]}; rows.push(r); }
      const x=r.items.length?r.w+sp:0; r.items.push({w,x,wd}); r.w=x+wd;
    });
    if((rows.length<=maxRows&&rows.every(r=>r.w<=maxW))||size<14){
      const lh=size*1.3, out=[];
      rows.forEach((r,i)=>r.items.forEach(q=>out.push({w:q.w,wd:q.wd,x:-r.w/2+q.x+q.wd/2,y:(i-(rows.length-1)/2)*lh})));
      return {size,words:out,rows:rows.length,h:rows.length*lh,wide:Math.max(...rows.map(r=>r.w))};
    }
    size*=.92;
  }
}
const hold=(w,t)=>(w.e-w.s>=.7&&t>=w.s&&t<w.e)?clamp((t-w.s)/(w.e-w.s)):0;
const beatAt=t=>{const n=lastAt(WORDS,t); return n<0?0:Math.exp(-(t-WORDS[n].s)*5);};
const glow=(c,x,y,r,col,a)=>{const g=c.createRadialGradient(x,y,0,x,y,Math.max(r,1)); g.addColorStop(0,`rgba(${col},${a})`); g.addColorStop(1,`rgba(${col},0)`); c.fillStyle=g; c.fillRect(x-r,y-r,2*r,2*r);};
const R=i=>rnd(i*7.13+D.seed%997);
const mod=(v,m)=>((v%m)+m)%m;
const dim=(c,a)=>{c.fillStyle=`rgba(0,0,0,${a})`; c.fillRect(0,0,W,H);};
const live=(w,t)=>prog(t,w.s,.08)*(1-prog(t,w.e,.18));
const punch=(w,t,from)=>{const p=prog(t,w.s,.3); return (p<1?from+(1-from)*eBack(p):1)+.16*live(w,t)+.14*hold(w,t);};
function impact(c,x,y,r,w,t,col){
  const q=prog(t,w.s,.45); if(q<=0||q>=1) return;
  c.save(); c.translate(x,y); c.globalAlpha*=1-q; c.strokeStyle=col; c.lineCap='round';
  c.lineWidth=12*U*(1-q); c.beginPath(); c.ellipse(0,0,r*(.6+1.1*eOut(q)),r*(.35+.6*eOut(q)),0,0,TAU); c.stroke();
  c.lineWidth=8*U; c.beginPath(); for(let i=0;i<14;i++){ const a=i/14*TAU+w.i, d=r*(.7+eOut(q)); c.moveTo(Math.cos(a)*d,Math.sin(a)*d*.6); c.lineTo(Math.cos(a)*(d+70*U*(1-q)),Math.sin(a)*(d+70*U*(1-q))*.6); } c.stroke();
  c.restore();
}
"""
