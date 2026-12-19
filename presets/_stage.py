"""Shared base for presets that draw their own words (HOOKS.stage). The engine's word layout,
pen lines and effects are skipped, so each of these styles owns the whole frame."""
from presets._color import make_palette
from presets._rand import JS as RJS

JS = RJS + r"""
const U=Math.min(W,H)/1080, TALL=H>W;
window.__res={};
const opt=(key,list,i)=>{const v=list.includes(D.opt[key])?D.opt[key]:pick(list,i); window.__res[key]=v; return v;};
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


TEXT_OPTIONS = {
    "exit": ("Line exit", ["fall", "zoom", "slide", "rise", "spin"]),
    "layout": ("Word layout", ["centered", "left", "right", "stairs", "arc", "zigzag", "scattered"]),
    "position": ("Lyric position", ["high", "middle", "low"]),
    "colour": ("Word colour", ["classic", "gold", "sky", "rose", "mint", "rainbow"]),
    "font": ("Font", ["style", "serif", "script", "heavy", "mono", "rounded"]),
    "camera": ("Camera", ["still", "slow-zoom", "sway", "drift", "pulse"]),
    "entrance": ("Word entrance", ["drop", "flip", "spin", "stretch", "gather", "pop", "slide", "cascade", "swell"]),
    "burst": ("Word burst", ["ring", "sparks", "ink", "confetti", "shock", "slash", "none"]),
    "arrive": ("Word arrival", ["burst", "left", "right", "top", "bottom", "spin", "grow"]),
    "overlay": ("Overlay", ["none", "grain", "vignette", "light-leaks", "scanlines", "bokeh", "snow", "petals", "dust"]),
    "shift": ("Scene tint", ["none", "warm", "cool", "pink", "green", "violet"]),
    "held": ("Held word effect", ["wave", "shake", "bulge", "echo"]),
    "caps": ("Letter case", ["as-written", "all-caps"]),
    "gap": ("Instrumental shape", ["heart", "spiral", "infinity", "star", "loops", "waves"]),
}


def preset(name, code, category, order, options, js, hues=(0.0, 1.0)):
    def pal(r):
        return make_palette(r, hues=hues, bg_s=(.25, .6), bg_l=(.07, .14), accent_s=(.7, 1.0), accent_l=(.55, .68))

    return {
        "name": name, "code": code, "category": category, "order": order, "own_words": True,
        "options": {k: {"label": label, "choices": choices} for k, (label, choices) in {**options, **TEXT_OPTIONS}.items()},
        "palette_fn": pal, "keep_colors": True, "size": 1.0,
        "arr": lambda r: ["fade"], "paths": ["straight"], "bgs": ["solid-gradient"],
        "js": JS + js + "\nconst inner=HOOKS.stage; HOOKS.stage=(c,t,pal,si)=>{ if(typeof camera==='function') camera(c,t); inner(c,t,pal,si); overlay(c,t); };",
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
const ENTR=['drop','flip','spin','stretch','gather','pop','slide','cascade','swell'], HELD=['wave','shake','bulge','echo'], SHAPES=['heart','spiral','infinity','star','loops','waves'];
const SEG=(()=>{const g=new Intl.Segmenter(); return s=>[...g.segment(s)].map(x=>x.segment);})();
const GAPS=[]; { let prev=0; WORDS.forEach((w,i)=>{ if(w.s-prev>1.6) GAPS.push({s:prev+(i?.15:0),e:w.s,id:i}); prev=Math.max(prev,w.e); }); }
const gapAt=t=>{const g=GAPS.find(g=>t>=g.s&&t<g.e); return g?{...g,p:clamp((t-g.s)/(g.e-g.s)),k:prog(t,g.s,.4)*(1-prog(t,g.e-.3,.3))}:null;};
const entranceOf=w=>ENTR.includes(D.opt.entrance)?D.opt.entrance:ENTR[Math.floor(R(w.li*3.7+2)*ENTR.length)];
const heldOf=w=>HELD.includes(D.opt.held)?D.opt.held:HELD[Math.floor(R(w.i*5.3+4)*HELD.length)];
const capsOf=w=>D.opt.caps==='all-caps'||(D.opt.caps!=='as-written'&&R(w.li*2.9+8)<.35);
function fxText(c,w,t,size,font,col,edge,plain){
  if(!plain&&t>=w.s) col=tintOf(w,col);
  const g=gapAt(t), fade=g?1-.8*g.k:1;
  c.font=`800 ${size}px ${font}`;
  const text=capsOf(w)?w.w.toUpperCase():w.w, k=Math.min(1,c.measureText(w.w).width/c.measureText(text).width);
  size*=k; c.font=`800 ${size}px ${font}`; c.textAlign='center'; c.textBaseline='middle'; c.lineJoin='round';
  const L=SEG(text), total=c.measureText(text).width, mode=entranceOf(w), hm=heldOf(w), h=hold(w,t);
  c.save(); c.globalAlpha*=fade;
  if(h>0&&hm==='echo') for(let j=0;j<3;j++){ const q=mod(t*1.4+j/3,1); c.save(); c.scale(1+q*.8,1+q*.8); c.globalAlpha*=(1-q)*.6; c.strokeStyle=col; c.lineWidth=4*U; c.strokeText(text,0,0); c.restore(); }
  let before='';
  L.forEach((ch,i)=>{
    const x0=c.measureText(before).width; before+=ch;
    const cx=x0+(c.measureText(before).width-x0)/2-total/2;
    const p=t<w.s?1:prog(t,w.s+i*Math.min(.045,(w.e-w.s)/L.length),.32), e=eOut(p), back=eBack(p), r=R(w.i*13+i)-.5;
    let x=cx, y=0, rot=0, sx=1, sy=1;
    if(mode==='drop'){ y=-(1-eBounce(p))*size*2.4; }
    else if(mode==='flip'){ sy=back; y=(1-e)*size*.8; }
    else if(mode==='spin'){ rot=(1-e)*(i%2?4:-4); sx=sy=back; }
    else if(mode==='stretch'){ sx=1+(1-back)*1.6; sy=Math.max(.05,back); }
    else if(mode==='slide'){ x+=(1-e)*size*7; }
    else if(mode==='cascade'){ y=-(1-e)*size*1.6; x+=(i%2?1:-1)*(1-e)*size*.9; rot=(1-e)*(i%2?.5:-.5); }
    else if(mode==='swell'){ sx=sy=1+(1-e)*2.2; }
    else if(mode==='gather'){ x+=(1-e)*r*size*9; y=(1-e)*(R(w.i*7+i)-.5)*size*9; rot=(1-e)*r*8; }
    else { sx=sy=back; }
    if(h>0){
      if(hm==='wave'){ y+=Math.sin(t*10-i*.9)*size*.2*h; }
      else if(hm==='shake'){ x+=Math.sin(t*61+i*7)*size*.07*h; y+=Math.sin(t*47+i*3)*size*.07*h; rot+=Math.sin(t*53+i)*.12*h; }
      else if(hm==='bulge'){ const s=1+.45*h*Math.max(0,Math.sin(t*8-i*.8)); sx*=s; sy*=s; }
      x*=1+.14*h;
    }
    c.save(); c.translate(x,y); c.rotate(rot); c.scale(sx,sy); c.globalAlpha*=p<=0?0:Math.min(1,p*3);
    if(edge){ const sb=c.shadowBlur; c.shadowBlur=0; c.strokeStyle=edge; c.lineWidth=10*U; c.strokeText(ch,0,0); c.shadowBlur=sb; }
    c.fillStyle=col; c.fillText(ch,0,0); c.restore();
  });
  c.restore();
}
function gapPath(t,g,cx,cy,tx,ty){
  const shape=SHAPES.includes(D.opt.gap)?D.opt.gap:SHAPES[Math.floor(R(g.id+17)*SHAPES.length)];
  const rad=Math.min(W,H)*(.27+.09*R(g.id+3)), turn=(R(g.id+5)-.5)*.6+Math.sin(t*.7)*.12, dirx=R(g.id+9)<.5?-1:1;
  const at=u=>{
    const a=u*TAU; let x,y;
    if(shape==='heart'){ x=Math.sin(a)**3; y=-(13*Math.cos(a)-5*Math.cos(2*a)-2*Math.cos(3*a)-Math.cos(4*a))/16; }
    else if(shape==='spiral'){ x=Math.cos(a*3)*(1-u*.85); y=Math.sin(a*3)*(1-u*.85); }
    else if(shape==='infinity'){ x=1.25*Math.sin(a); y=.6*Math.sin(2*a); }
    else if(shape==='star'){ const n=u*5, i=Math.floor(n), f=n-i, v=j=>[Math.sin(j*TAU*.4),-Math.cos(j*TAU*.4)], A=v(i), B=v(i+1); x=A[0]+(B[0]-A[0])*f; y=A[1]+(B[1]-A[1])*f; }
    else if(shape==='loops'){ x=(u-.5)*2.6+.35*Math.cos(a*4); y=.45*Math.sin(a*4); }
    else { x=(u-.5)*2.8; y=.5*Math.sin(a*2.5); }
    x*=dirx*rad; y*=rad;
    return [cx+x*Math.cos(turn)-y*Math.sin(turn), cy+x*Math.sin(turn)+y*Math.cos(turn)];
  };
  const N=150, pts=[], end=at(1);
  for(let i=0;i<=N*eio(clamp(g.p/.8));i++) pts.push(at(i/N));
  if(g.p>.8){ const q=(g.p-.8)/.2; for(let j=1;j<=30*q;j++){ const u=j/30; pts.push([end[0]+(tx-end[0])*u, end[1]+(ty-end[1])*u-Math.sin(Math.PI*u)*rad*.5]); } }
  return pts;
}
function stroke(c,pts,width,col){ if(pts.length<2) return; c.strokeStyle=col; c.lineWidth=width; c.lineCap='round'; c.lineJoin='round'; c.beginPath(); c.moveTo(...pts[0]); pts.forEach(q=>c.lineTo(...q)); c.stroke(); }
const choose=(key,list,i)=>{const v=list.includes(D.opt[key])?D.opt[key]:list[Math.floor(R(i*11.7+3)*list.length)]; window.__res[key]=v; return v;};
const FONTS={serif:"Georgia,'DejaVu Serif',serif",script:"'Segoe Script','Dancing Script','Comic Sans MS',cursive",heavy:"Impact,'Arial Black','DejaVu Sans Condensed',sans-serif",
  mono:"'DejaVu Sans Mono','Courier New',monospace",rounded:"'Trebuchet MS',Verdana,sans-serif"};
const fontOf=def=>{const f=choose('font',['style',...Object.keys(FONTS)],21); return f==='style'?def:FONTS[f];};
const POSY={high:-.14,middle:0,low:.13}[choose('position',['high','middle','low'],22)];
const LAYOUT=choose('layout',['centered','left','right','stairs','arc','zigzag','scattered'],23);
const TINT=choose('colour',['classic','gold','sky','rose','mint','rainbow'],24);
const tintOf=(w,col)=>TINT==='classic'?col:TINT==='rainbow'?`hsl(${(w.i*47+D.seed)%360},95%,76%)`:{gold:'#ffd768',sky:'#9fdcff',rose:'#ffa9c4',mint:'#a6ffd2'}[TINT];
function arrange(lay){
  const rows={}; lay.words.forEach(q=>(rows[q.y]=rows[q.y]||[]).push(q));
  Object.values(rows).forEach((row,ri)=>{
    const left=Math.min(...row.map(q=>q.x-q.wd/2)), right=Math.max(...row.map(q=>q.x+q.wd/2));
    row.forEach((q,i)=>{
      if(LAYOUT==='left') q.x+=-W*.43-left;
      else if(LAYOUT==='right') q.x+=W*.43-right;
      else if(LAYOUT==='stairs') q.y+=(i-(row.length-1)/2)*lay.size*.34;
      else if(LAYOUT==='arc') q.y+=(q.x/(W*.42))**2*lay.size*1.1-lay.size*.35;
      else if(LAYOUT==='zigzag') q.y+=(i%2?1:-1)*lay.size*.24;
      else if(LAYOUT==='scattered'){ q.x+=(R(q.w.i+31)-.5)*Math.max(0,W*.84-(right-left))*.8; q.y+=(R(q.w.i+32)-.5)*lay.size*.5; }
    });
    if(LAYOUT==='stairs'||LAYOUT==='arc'||LAYOUT==='zigzag') row.forEach(q=>q.y+=(ri-(Object.keys(rows).length-1)/2)*lay.size*.3);
  });
  return lay;
}
const CAMERA=choose('camera',['still','slow-zoom','sway','drift','pulse'],25);
function camera(c,t){
  if(CAMERA==='still') return;
  let z=1.07, x=0, y=0, a=0;
  if(CAMERA==='slow-zoom') z=1.07+.05*Math.sin(t*.35);
  else if(CAMERA==='sway') a=.022*Math.sin(t*.55);
  else if(CAMERA==='drift'){ x=26*U*Math.sin(t*.4); y=20*U*Math.cos(t*.31); }
  else z=1.04+.035*beatAt(t);
  c.translate(W/2+x,H/2+y); c.rotate(a); c.scale(z,z); c.translate(-W/2,-H/2);
}
const EXIT=choose('exit',['fall','zoom','slide','rise','spin'],41);
function drawLine(c,lay,t,cx,cy,font,col,out,o={}){
  lay.words.forEach(q=>{
    const w=q.w; if(t<w.s) return;
    const x=cx+q.x, y=cy+q.y, on=live(w,t), r=R(w.i+40)-.5;
    if(!out&&o.impact!==false) impact(c,x,y,q.wd*.55,w,t,o.spark||'#ffffff');
    c.save(); c.translate(x,y-on*18*U);
    if(out){ const e=out*out; if(EXIT==='fall') c.translate(r*200*U*e,H*.6*e); else if(EXIT==='zoom') c.scale(1+2*e,1+2*e); else if(EXIT==='slide') c.translate((w.i%2?1:-1)*W*e,0); else if(EXIT==='rise') c.translate(r*160*U*e,-H*.45*e); else { c.rotate(r*9*e); c.scale(1-e,1-e); } c.globalAlpha*=1-out; }
    { const ar=1-eOut(prog(t,w.s,.4)); if(ARRIVE==='left') c.translate(-ar*W*.55,0); else if(ARRIVE==='right') c.translate(ar*W*.55,0); else if(ARRIVE==='top') c.translate(0,-ar*H*.4); else if(ARRIVE==='bottom') c.translate(0,ar*H*.4); else if(ARRIVE==='spin') c.rotate(ar*6); }
    const k=punch(w,t,ARRIVE==='grow'?.2:ARRIVE==='burst'?(o.from||2.6):1); c.scale(k,k);
    if(o.back) o.back(c,q,on);
    const color=typeof col==='function'?col(w,on):col;
    if(o.glow){ c.shadowColor=o.glow; c.shadowBlur=(18+26*on)*U; }
    fxText(c,w,t,lay.size,font,color,o.edge===undefined?'rgba(0,0,0,.45)':o.edge,o.plain);
    c.restore();
  });
}
function lines(c,LAY,t,cx,cy,font,col,o){
  const n=lineAt(t);
  if(n>0){ const out=prog(t,LINES[n].s-.3,.45); if(out<1) drawLine(c,LAY[n-1],t,cx,cy,font,col,out,o); }
  if(LAY[n]) drawLine(c,LAY[n],t,cx,cy,font,col,0,o);
}
const dim=(c,a)=>{c.fillStyle=`rgba(0,0,0,${a})`; c.fillRect(0,0,W,H);};
const live=(w,t)=>prog(t,w.s,.08)*(1-prog(t,w.e,.18));
const punch=(w,t,from)=>{const p=prog(t,w.s,.3); return (p<1?from+(1-from)*eBack(p):1)+.16*live(w,t)+.34*hold(w,t);};
function impact(c,x,y,r,w,t,col){
  const q=prog(t,w.s,.5); if(q<=0||q>=1||BURST==='none') return;
  c.save(); c.translate(x,y); c.globalAlpha*=1-q; c.strokeStyle=col; c.fillStyle=col; c.lineCap='round'; const e=eOut(q);
  if(BURST==='ring'){ c.lineWidth=12*U*(1-q); c.beginPath(); c.ellipse(0,0,r*(.6+1.1*e),r*(.35+.6*e),0,0,TAU); c.stroke(); }
  else if(BURST==='sparks'){ for(let i=0;i<16;i++){ const a=R(w.i*9+i)*TAU, d=r*(.5+1.5*e)*(.5+R(w.i+i)); glow(c,Math.cos(a)*d,Math.sin(a)*d*.7,(10+10*(1-q))*U,'255,255,255',.9); } }
  else if(BURST==='ink'){ for(let i=0;i<9;i++){ const a=R(w.i*7+i)*TAU, d=r*(.3+1.1*e)*R(w.i+i*3); c.beginPath(); c.arc(Math.cos(a)*d,Math.sin(a)*d*.7,(8+26*R(i+w.i))*U*(1-q*.6),0,TAU); c.fill(); } }
  else if(BURST==='confetti'){ for(let i=0;i<18;i++){ const a=R(w.i*5+i)*TAU, d=r*(.4+1.8*e); c.save(); c.translate(Math.cos(a)*d,Math.sin(a)*d*.8+q*q*120*U); c.rotate(q*9*(R(i)-.5)+i); c.fillRect(-9*U,-5*U,18*U,10*U); c.restore(); } }
  else if(BURST==='shock'){ c.lineWidth=5*U*(1-q); for(let k=0;k<3;k++){ c.beginPath(); c.arc(0,0,r*(.4+(e*1.6)-k*.25)*(k+1)*.6+10,0,TAU); c.stroke(); } }
  else if(BURST==='slash'){ c.lineWidth=10*U*(1-q); for(let i=0;i<5;i++){ const a=(R(w.i+i)-.5)*1.2, d=r*(.6+e); c.beginPath(); c.moveTo(Math.cos(a)*d*.3-r,Math.sin(a)*d*.3); c.lineTo(Math.cos(a)*d+r*1.2,Math.sin(a)*d); c.stroke(); } }
  c.restore();
}
const BURSTS=['ring','sparks','ink','confetti','shock','slash','none'];
const BURST=(()=>{ const v=D.opt.burst; return BURSTS.includes(v)?v:BURSTS[Math.floor(R(61.7)*BURSTS.length)]; })();
const ARRIVES=['burst','left','right','top','bottom','spin','grow'];
const ARRIVE=(()=>{ const v=D.opt.arrive; return ARRIVES.includes(v)?v:ARRIVES[Math.floor(R(62.9)*ARRIVES.length)]; })();
const OVERLAYS=['none','grain','vignette','light-leaks','scanlines','bokeh','snow','petals','dust'];
const OVERLAY=(()=>{ const v=D.opt.overlay; return OVERLAYS.includes(v)?v:OVERLAYS[Math.floor(R(63.3)*OVERLAYS.length)]; })();
const SHIFTS={none:null,warm:25,cool:215,pink:320,green:130,violet:270};
const SHIFTK=(()=>{ const v=D.opt.shift, ks=['none','none','warm','cool','pink','green','violet']; return ks.includes(v)?v:ks[Math.floor(R(64.1)*ks.length)]; })();
function overlay(c,t){
  c.save(); c.setTransform(1,0,0,1,0,0); c.globalAlpha=1;
  if(SHIFTK!=='none'){ c.globalCompositeOperation='hue'; c.fillStyle=`hsl(${SHIFTS[SHIFTK]},65%,50%)`; c.fillRect(0,0,W,H); c.globalCompositeOperation='source-over'; }
  if(OVERLAY==='grain'){ for(let i=0;i<260;i++){ c.fillStyle=`rgba(255,255,255,${.05+.12*R(i+Math.floor(t*24))})`; c.fillRect(R(i*3+Math.floor(t*24))*W,R(i*7+Math.floor(t*24))*H,2*U,2*U); } }
  else if(OVERLAY==='vignette'){ const g=c.createRadialGradient(W/2,H/2,Math.min(W,H)*.3,W/2,H/2,Math.max(W,H)*.75); g.addColorStop(0,'rgba(0,0,0,0)'); g.addColorStop(1,'rgba(0,0,0,.65)'); c.fillStyle=g; c.fillRect(0,0,W,H); }
  else if(OVERLAY==='light-leaks'){ c.globalCompositeOperation='screen'; for(let i=0;i<3;i++) glow(c,mod(R(i+70)*W+t*40*U,W*1.4)-W*.2,H*(.2+.3*i)+Math.sin(t*.5+i)*60*U,Math.max(W,H)*.5,['255,120,60','255,60,140','255,200,90'][i],.18+.1*Math.sin(t*.7+i)); c.globalCompositeOperation='source-over'; }
  else if(OVERLAY==='scanlines'){ c.fillStyle='rgba(0,0,0,.16)'; for(let y=0;y<H;y+=5*U) c.fillRect(0,y,W,2*U); }
  else if(OVERLAY==='bokeh'){ for(let i=0;i<14;i++){ const x=mod(R(i+80)*W+t*14*U*(R(i)-.3),W), y=mod(R(i+81)*H-t*10*U,H); glow(c,x,y,(40+90*R(i+82))*U,'255,255,255',.08+.06*Math.sin(t+i)); } }
  else if(OVERLAY==='snow'){ c.fillStyle='rgba(255,255,255,.8)'; for(let i=0;i<70;i++){ c.beginPath(); c.arc(mod(R(i+90)*W+Math.sin(t*.7+i)*30*U,W),mod(R(i+91)*H+t*(50+60*R(i))*U,H),(2+4*R(i+92))*U,0,TAU); c.fill(); } }
  else if(OVERLAY==='petals'){ for(let i=0;i<22;i++){ c.save(); c.translate(mod(R(i+95)*W+t*30*U+Math.sin(t+i)*40*U,W),mod(R(i+96)*H+t*(60+50*R(i))*U,H)); c.rotate(t*(R(i)-.5)*3+i); c.fillStyle=`hsla(${330+30*R(i)},80%,80%,.8)`; c.beginPath(); c.ellipse(0,0,14*U,7*U,0,0,TAU); c.fill(); c.restore(); } }
  else if(OVERLAY==='dust'){ for(let i=0;i<50;i++) glow(c,mod(R(i+100)*W+t*8*U,W),mod(R(i+101)*H-t*14*U,H),(6+10*R(i+102))*U,'255,240,210',.3*Math.sin(t+i)**2); }
  c.restore();
}
"""
