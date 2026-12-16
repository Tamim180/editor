from presets._stage import preset

PRESET = preset("receipt", "receipt", "chill", 350, {
    "paper": ("Paper", ["white", "thermal-yellow", "pink", "blue"]),
    "ink": ("Ink", ["black", "faded-blue", "red"]),
    "stamp": ("Stamp", ["PAID", "NO REFUNDS", "THANK YOU", "none"]),
}, r"""
const paper={'white':'#fbfbf7','thermal-yellow':'#fbf3c9','pink':'#ffe4ea','blue':'#e3f0ff'}[opt('paper',['white','thermal-yellow','pink','blue'],1)];
const ink={'black':'#1a1a1a','faded-blue':'#34496e','red':'#8c1c1c'}[opt('ink',['black','faded-blue','red'],2)];
const stamp=opt('stamp',['PAID','NO REFUNDS','THANK YOU','none'],3);
const MONO="'DejaVu Sans Mono','Courier New',monospace";
const SHOP=pick(['LYRIC MART','THE SONG SHOP','CHORUS & CO','MELODY STORE','VERSE MARKET'],4);
const PW=Math.min(W*.82,880*U), FS=(TALL?58:52)*U, LH=FS*1.35, PAD=PW*.07;
const mctx=document.createElement('canvas').getContext('2d'); mctx.font=`800 ${FS}px ${MONO}`;
let y=LH*5.2;
const ITEMS=LINES.map((L,n)=>{
  const item={n,s:L.s,top:y,words:[]}; let x=0; y+=LH*.9;
  L.words.forEach(w=>{
    const text=w.w.toUpperCase(), wd=Math.min(mctx.measureText(text).width,PW-2*PAD);
    if(x&&x+wd>PW-2*PAD){ x=0; y+=LH; }
    item.words.push({w,text,x,y,wd}); x+=wd+FS*.6;
  });
  item.last=y; y+=LH*1.6;
  item.price=(1+rnd(n+D.seed%67)*8).toFixed(2);
  return item;
});
const total=ITEMS.reduce((a,i)=>a+Number(i.price),0).toFixed(2);
const END=WORDS.length?WORDS[WORDS.length-1].e:0;
HOOKS.stage=(c,t,pal)=>{
  grad(c,pal.bg1,pal.bg2);
  let head=LH*5.2;
  for(const it of ITEMS) for(const q of it.words){ if(t<q.w.s-.3) break; head+=(Math.max(head,q.y)-head)*eio(prog(t,q.w.s-.3,.3)); }
  const off=H*.62-head, x0=(W-PW)/2, bottom=Math.min(H+40,off+head+LH*1.4);
  c.fillStyle='rgba(0,0,0,.35)'; c.fillRect(x0+18*U,Math.max(0,off)+18*U,PW,bottom-Math.max(0,off));
  c.fillStyle=paper; c.beginPath(); c.moveTo(x0,Math.max(-40,off)); c.lineTo(x0+PW,Math.max(-40,off)); c.lineTo(x0+PW,bottom);
  for(let i=24;i>=0;i--) c.lineTo(x0+PW*i/24,bottom+(i%2?16*U:0));
  c.closePath(); c.fill();
  c.fillStyle='#141414'; box(c,x0-24*U,bottom+4*U,PW+48*U,70*U,22*U); c.fill();
  c.save(); c.beginPath(); c.rect(x0,0,PW,bottom); c.clip(); c.translate(0,off);
  txt(c,SHOP,W/2,LH*1.4,FS*1.15,MONO,ink,'center',PW-2*PAD);
  txt(c,`ORDER #${String(D.seed).padStart(5,'0')}`,W/2,LH*2.6,FS*.6,MONO,ink);
  const rule=yy=>{c.fillStyle=ink; for(let x=x0+PAD;x<x0+PW-PAD;x+=26*U) c.fillRect(x,yy,14*U,3*U);};
  rule(LH*3.6);
  ITEMS.forEach(it=>{
    if(t<it.s-.3) return;
    txt(c,`ITEM ${String(it.n+1).padStart(2,'0')}`,x0+PAD,it.top,FS*.5,MONO,ink,'left');
    txt(c,'$'+it.price,x0+PW-PAD,it.top,FS*.5,MONO,ink,'right');
    it.words.forEach(q=>{
      const p=prog(t,q.w.s,Math.min(.3,q.w.e-q.w.s+.05)); if(p<=0) return;
      const x=x0+PAD+q.x;
      c.save(); c.beginPath(); c.rect(x,q.y-LH*.6,q.wd*p,LH*1.2); c.clip();
      if(t<q.w.e){ c.fillStyle=ink; c.fillRect(x-4*U,q.y-LH*.48,q.wd+8*U,LH*.96); }
      txt(c,q.text,x,q.y,FS,MONO,t<q.w.e?paper:ink,'left',PW-2*PAD);
      c.restore();
      if(p<1){ c.fillStyle=pal.accent; c.fillRect(x+q.wd*p,q.y-LH*.5,8*U,LH); }
    });
    rule(it.last+LH*.75);
  });
  if(t>END+.2){
    const yy=y+LH*.3; txt(c,'TOTAL',x0+PAD,yy,FS,MONO,ink,'left'); txt(c,'$'+total,x0+PW-PAD,yy,FS,MONO,ink,'right');
    let bx=x0+PAD*2; for(let i=0;bx<x0+PW-PAD*2;i++){ const bw=(3+9*rnd(i+D.seed%53))*U; if(i%2===0){c.fillStyle=ink; c.fillRect(bx,yy+LH,bw,LH*1.6);} bx+=bw; }
  }
  c.restore();
  if(stamp!=='none'&&t>END+.6){
    const s=1+1.5*(1-eOut(prog(t,END+.6,.25)));
    c.translate(W/2+PW*.12,H*.42); c.rotate(-.25); c.scale(s,s); c.globalAlpha=.8;
    c.font=`800 ${FS*1.4}px ${MONO}`; const sw=c.measureText(stamp).width+FS;
    c.strokeStyle='#c22b2b'; c.lineWidth=9*U; box(c,-sw/2,-FS*1.1,sw,FS*2.2,14*U); c.stroke(); txt(c,stamp,0,0,FS*1.4,MONO,'#c22b2b');
  }
};
""")
