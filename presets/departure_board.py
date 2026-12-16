from presets._stage import preset

PRESET = preset("departure-board", "departure-board", "energetic", 310, {
    "board": ("Board colour", ["black", "navy", "green", "cream"]),
    "flip": ("Flip speed", ["slow", "medium", "fast"]),
    "tiles": ("Tile size", ["small", "medium", "large"]),
}, r"""
const BOARD={black:['#0b0b0d','#1c1c20','#f4f1e8'],navy:['#071426','#112a4a','#ffe9a8'],green:['#06160f','#10301f','#e9ffe9'],cream:['#d9d0bb','#f3ecda','#1b1a17']};
const bd=BOARD[opt('board',Object.keys(BOARD),1)];
const speed={slow:.07,medium:.045,fast:.028}[opt('flip',['slow','medium','fast'],2)];
const sizeK=opt('tiles',['small','medium','large'],3);
const COLS=(TALL?{small:15,medium:12,large:10}:{small:26,medium:22,large:18})[sizeK];
const ABC='ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
const MONO="'DejaVu Sans Mono','Courier New',monospace";
const PAGES=LINES.map(L=>{
  const rows=[[]]; let used=0;
  L.words.forEach(w=>{
    const s=w.w.toUpperCase(), chunks=[]; for(let i=0;i<s.length;i+=COLS) chunks.push(s.slice(i,i+COLS));
    chunks.forEach(p=>{
      if(used&&used+1+p.length>COLS){ rows.push([]); used=0; }
      const col=used?used+1:0; rows[rows.length-1].push({p,col,w}); used=col+p.length;
    });
  });
  return {s:L.s,rows,used:rows.map(r=>r.length?r[r.length-1].col+r[r.length-1].p.length:0)};
});
HOOKS.stage=(c,t,pal)=>{
  grad(c,pal.bg1,pal.bg2);
  const cw=W*.94/COLS, ch=cw*1.45, gap=cw*.08;
  const n=Math.max(0,lastAt(PAGES,t)), pg=PAGES[n];
  const nr=Math.max(Math.floor(H*(TALL?.4:.6)/ch),3), top=(H-nr*ch)/2, left=(W-COLS*cw)/2;
  c.fillStyle=bd[0]; box(c,left-cw*.2,top-ch*1.3,COLS*cw+cw*.4,nr*ch+ch*1.6,cw*.3); c.fill();
  txt(c,'DEPARTURES',left,top-ch*.65,ch*.5,MONO,pal.accent,'left');
  txt(c,`GATE ${1+Math.floor(V(9)*30)}`,left+COLS*cw,top-ch*.65,ch*.5,MONO,pal.accent,'right');
  const first=Math.max(0,Math.floor((nr-pg.rows.length)/2)), cells={};
  pg.rows.forEach((row,r)=>{
    const off=Math.floor((COLS-pg.used[r])/2);
    row.forEach(it=>[...it.p].forEach((letter,i)=>cells[(first+r)*COLS+off+it.col+i]={letter,i,w:it.w}));
  });
  for(let r=0;r<nr;r++) for(let q=0;q<COLS;q++){
    const id=r*COLS+q, x=left+q*cw, y=top+r*ch, cell=cells[id];
    let ch_='', flap=0, col=bd[2];
    if(cell){
      const u=t-cell.w.s-cell.i*speed*.6;
      if(u>=0){
        const steps=3+Math.floor(rnd(id+cell.i)*4), k=Math.floor(u/speed);
        ch_=k<steps?ABC[Math.floor(rnd(id*31+k)*ABC.length)]:cell.letter;
        if(k<steps) flap=(u%speed)/speed;
        if(t<cell.w.e) col=pal.accent;
      }
    }
    c.fillStyle=bd[1]; box(c,x+gap,y+gap,cw-2*gap,ch-2*gap,cw*.1); c.fill();
    if(ch_){ c.save(); c.translate(x+cw/2,y+ch/2); if(flap) c.scale(1,.25+.75*Math.abs(1-2*flap)); txt(c,ch_,0,ch*.03,ch*.62,MONO,col); c.restore(); }
    c.fillStyle='rgba(0,0,0,.45)'; c.fillRect(x+gap,y+ch/2-1,cw-2*gap,2);
  }
};
""")
