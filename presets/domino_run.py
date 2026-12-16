from presets._stage import preset

PRESET = preset("domino-run", "domino-run", "playful", 320, {
    "tile": ("Tile material", ["ivory", "ebony", "wood", "candy"]),
    "path": ("Run shape", ["flat", "stairs-up", "stairs-down", "hills"]),
    "direction": ("Direction", ["left-to-right", "right-to-left"]),
}, r"""
const tile=opt('tile',['ivory','ebony','wood','candy'],1), shape=opt('path',['flat','stairs-up','stairs-down','hills'],2);
const dir=D.opt.direction==='right-to-left'?-1:1;
const FS=(TALL?92:84)*U, TH=FS*3.1, FONT="Verdana,'DejaVu Sans',sans-serif";
const floorY=i=>shape==='stairs-up'?-i*46*U:shape==='stairs-down'?i*46*U:shape==='hills'?Math.sin(i*.55)*170*U:0;
const mctx=document.createElement('canvas').getContext('2d'); mctx.font=`800 ${FS}px ${FONT}`;
let cursor=0;
const TILES=WORDS.map((w,i)=>{
  const wide=Math.max(mctx.measureText(w.w).width+FS*.9,FS*1.8);
  const x=cursor+wide/2; cursor+=wide+26*U;
  return {w,x,wide,y:floorY(i),i};
});
HOOKS.stage=(c,t,pal)=>{
  grad(c,pal.bg1,pal.bg2);
  const n=Math.max(0,lastAt(WORDS,t)), a=TILES[Math.max(0,n-1)], b=TILES[n];
  if(!b) return;
  const f=eio(prog(t,b.w.s,.45)), camX=a.x+(b.x-a.x)*f, camY=a.y+(b.y-a.y)*f;
  const zoom=Math.min(1,W*.8/b.wide);
  c.translate(W/2,H*.62); c.scale(zoom,zoom); c.translate(-camX*dir,-camY);
  for(const d of TILES){
    const x=d.x*dir; if(Math.abs(x-camX*dir)>W/zoom) continue;
    c.fillStyle=mix(pal.bg2,pal.accent,.28); c.fillRect(x-d.wide/2-13*U,d.y,d.wide+26*U,H);
    c.fillStyle=pal.accent; c.fillRect(x-d.wide/2-13*U,d.y,d.wide+26*U,6*U);
    const up=eBounce(prog(t,d.w.s-.06,.42)), h=TH*(.12+.88*up);
    const next=TILES[d.i+1], tap=next?Math.sin(Math.PI*prog(t,next.w.s-.22,.3)):0;
    c.save(); c.translate(x+dir*d.wide/2,d.y); c.rotate(dir*tap*.16); c.translate(-dir*d.wide/2,0);
    const body={ivory:['#f7f1e1','#17140f'],ebony:['#141416','#f4f4f4'],wood:['#b9813f','#2b1604'],
      candy:[['#ff6b81','#ffd166','#4ecdc4','#a29bfe'][d.i%4],'#1d1330']}[tile];
    c.fillStyle='rgba(0,0,0,.3)'; box(c,-d.wide/2+14*U,-h+10*U,d.wide,h,18*U); c.fill();
    c.fillStyle=body[0]; box(c,-d.wide/2,-h,d.wide,h,18*U); c.fill();
    if(t>=d.w.s&&t<d.w.e){ c.strokeStyle=pal.accent; c.lineWidth=10*U; c.stroke(); }
    if(up>.3){
      c.save(); c.translate(0,-h); c.scale(1,h/TH);
      c.fillStyle=body[1]; c.fillRect(-d.wide*.36,TH*.5,d.wide*.72,5*U);
      const pips=1+Math.floor(rnd(d.i+D.seed%97)*5);
      for(let p=0;p<pips;p++){ c.beginPath(); c.arc((p-(pips-1)/2)*26*U,TH*.27,9*U,0,TAU); c.fill(); }
      if(t>=d.w.s-.06) txt(c,d.w.w,0,TH*.74,FS,FONT,body[1]);
      c.restore();
    }
    c.restore();
  }
};
""")
