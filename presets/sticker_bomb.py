from presets._stage import preset, FLOW

PRESET = preset("sticker-bomb", "sticker-bomb", "energetic", 610, {
    "palette": ("Sticker colours", ["candy", "retro", "neon"]),
    "wall": ("Wall", ["dots", "stripes", "checker", "zigzag"]),
    "shape": ("Sticker shape", ["mixed", "round", "burst", "label"]),
}, FLOW + r"""
const PAL={candy:['#ff5fa2','#ffd23f','#3ee0cf','#7a5cff','#ff8a3d'],retro:['#e8483c','#f5b82e','#2d9c8a','#3a5ba0','#f2e8d0'],neon:['#ff2bd6','#c7ff1a','#1ae0ff','#ff9a1a','#ffffff']}[choose('palette',['candy','retro','neon'],51)];
const WALLK=choose('wall',['dots','stripes','checker','zigzag'],52), SHP=choose('shape',['mixed','round','burst','label'],53);
const FONT=fontOf("'Arial Black',Impact,'DejaVu Sans',sans-serif"), SZ=(TALL?150:134)*U;
const LAY=LINES.map(L=>arrange(layout(L,SZ,FONT,W*.8,TALL?4:3)));
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t);
  fill(c,'#1b1530'); c.globalAlpha=.22; c.fillStyle=PAL[2]; c.strokeStyle=PAL[2]; c.lineWidth=18*U;
  const o=mod(t*30*U,120*U);
  if(WALLK==='dots'){ for(let x=-120*U;x<W+120*U;x+=120*U) for(let y=-120*U;y<H+120*U;y+=120*U){ c.beginPath(); c.arc(x+o,y+o,(20+8*b)*U,0,TAU); c.fill(); } }
  else if(WALLK==='stripes'){ for(let x=-H;x<W+H;x+=120*U){ c.beginPath(); c.moveTo(x+o,0); c.lineTo(x+o-H*.4,H); c.stroke(); } }
  else if(WALLK==='checker'){ for(let x=-1;x<W/(110*U)+1;x++) for(let y=-1;y<H/(110*U)+1;y++) if((x+y)%2===0) c.fillRect(x*110*U+o,y*110*U+o,110*U,110*U); }
  else { for(let y=0;y<H;y+=130*U){ c.beginPath(); for(let x=-40;x<W+80;x+=60*U) c.lineTo(x+o,y+((x/(60*U))%2?30*U:-30*U)); c.stroke(); } }
  c.globalAlpha=1;
  for(let i=0;i<26;i++){ const life=mod(t*(.05+.05*R(i))+R(i+1),1), x=R(i+2)*W+Math.sin(t+i)*30*U, y=life*H*1.1-H*.05; c.save(); c.translate(x,y); c.rotate(t*(R(i+3)-.5)*4+i); c.fillStyle=PAL[i%5]; c.globalAlpha=.7; c.fillRect(-9*U,-5*U,18*U,10*U); c.restore(); }
  lines(c,LAY,t,W/2,H*(.5+POSY),FONT,(w,on)=>on>.3?'#ffffff':'#1b1530',{plain:true,edge:null,from:3.2,spark:PAL[1],back:(c,q,on)=>{
    const w=q.w, col=PAL[w.i%5], kind=SHP==='mixed'?['round','burst','label'][w.i%3]:SHP, hw=q.wd/2+SZ*.34, hh=SZ*.72;
    c.rotate((R(w.i)-.5)*.34+Math.sin(t*3+w.i)*.02*on);
    const sh=(r)=>{ c.beginPath(); if(kind==='round') c.ellipse(0,0,hw+r,hh+r,0,0,TAU); else if(kind==='burst'){ for(let i=0;i<24;i++){ const a=i/24*TAU, rr=i%2?.82:1; c.lineTo(Math.cos(a)*(hw+r)*rr*1.08,Math.sin(a)*(hh+r)*rr*1.12); } c.closePath(); } else { c.roundRect(-hw-r,-hh*.82-r,2*(hw+r),hh*1.64+2*r,18*U); } };
    c.fillStyle='rgba(0,0,0,.4)'; c.save(); c.translate(10*U,12*U); sh(10*U); c.fill(); c.restore();
    c.fillStyle='#ffffff'; sh(10*U); c.fill(); c.fillStyle=on>.3?'#1b1530':col; sh(0); c.fill();
  }});
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.5,W*.25,H*.5);
    stroke(c,pts,26*U,'#ffffff'); for(let i=1;i<pts.length;i+=4) stroke(c,pts.slice(Math.max(0,i-4),i+1),16*U,PAL[Math.floor(i/4)%5]);
    if(pts.length){ c.fillStyle='#ffffff'; star(c,...pts[pts.length-1],46*U*(1+.2*Math.sin(t*9))); c.fill(); c.fillStyle=PAL[1]; star(c,...pts[pts.length-1],32*U); c.fill(); } }
};
""")
