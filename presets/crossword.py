from presets._stage import preset

PRESET = preset("crossword", "crossword", "artistic", 330, {
    "paper": ("Paper", ["newsprint", "cream", "blueprint", "chalkboard"]),
    "fill": ("Letter fill", ["typing", "stamp"]),
    "corners": ("Cell corners", ["sharp", "round"]),
}, r"""
const PAPER={newsprint:['#d8d5cc','#fbfaf5','#111111'],cream:['#e6d3a8','#fff6de','#3a2410'],blueprint:['#0d2f5e','#16447f','#eaf4ff'],chalkboard:['#1d3128','#27443a','#f1f5ee']};
const pp=PAPER[opt('paper',Object.keys(PAPER),1)], fillMode=opt('fill',['typing','stamp'],2), round=opt('corners',['sharp','round'],3)==='round';
const clean=s=>(s.toUpperCase().replace(/[^\p{L}\p{M}\p{N}]/gu,'')||s.toUpperCase());
const GR=(()=>{const g=new Intl.Segmenter(); return s=>[...g.segment(s)].map(x=>x.segment);})();
const MAXW=TALL?8:9;
function build(words){
  const cells=new Map(), placed=[], K=(x,y)=>x+','+y;
  const fits=(L,x,y,dx,dy)=>{
    if(cells.has(K(x-dx,y-dy))||cells.has(K(x+dx*L.length,y+dy*L.length))) return -1;
    let cross=0;
    for(let i=0;i<L.length;i++){
      const cx=x+dx*i, cy=y+dy*i, hit=cells.get(K(cx,cy));
      if(hit){ if(hit.ch!==L[i]||hit.dir===dx) return -1; cross++; }
      else if(cells.has(K(cx+dy,cy+dx))||cells.has(K(cx-dy,cy-dx))) return -1;
    }
    return cross;
  };
  const span=(x,y,dx,dy,n)=>{
    const xs=[x,x+dx*(n-1)], ys=[y,y+dy*(n-1)];
    placed.forEach(p=>{xs.push(p.x,p.x+p.dx*(p.L.length-1)); ys.push(p.y,p.y+p.dy*(p.L.length-1));});
    return [Math.max(...xs)-Math.min(...xs)+1, Math.max(...ys)-Math.min(...ys)+1];
  };
  words.forEach((w,n)=>{
    const L=GR(clean(w.w)); let best=null, score=1e9;
    for(const [key,cell] of cells){
      const [px,py]=key.split(',').map(Number), dx=cell.dir?0:1, dy=1-dx;
      L.forEach((ch,i)=>{
        if(ch!==cell.ch) return;
        const x=px-dx*i, y=py-dy*i; if(fits(L,x,y,dx,dy)<1) return;
        const [sw,sh]=span(x,y,dx,dy,L.length), sc=Math.max(sw*(TALL?1.7:1),sh*(TALL?1:1.7))+rnd(n*13+x*3+y+D.seed%97)*1.5;
        if(sc<score){score=sc; best={x,y,dx,dy};}
      });
    }
    if(!best){
      let y=0; placed.forEach(p=>y=Math.max(y,p.y+p.dy*(p.L.length-1)+2));
      best={x:placed.length?Math.floor(rnd(n+D.seed%89)*3):0,y,dx:1,dy:0};
    }
    L.forEach((ch,i)=>{const key=K(best.x+best.dx*i,best.y+best.dy*i); if(!cells.has(key)) cells.set(key,{ch,dir:best.dx});});
    placed.push({...best,L,w});
  });
  const all=placed.flatMap(p=>p.L.map((ch,i)=>[p.x+p.dx*i,p.y+p.dy*i]));
  const x0=Math.min(...all.map(a=>a[0])), x1=Math.max(...all.map(a=>a[0])), y0=Math.min(...all.map(a=>a[1])), y1=Math.max(...all.map(a=>a[1]));
  return {s:words[0].s,placed,x0,y0,cols:x1-x0+1,rows:y1-y0+1};
}
const PAGES=[]; let group=[];
LINES.forEach(L=>{
  if(group.length&&(group[0].sec!==L.sec||group.length+L.words.length>MAXW)){ PAGES.push(build(group)); group=[]; }
  L.words.forEach(w=>{ group.push(w); if(group.length>=MAXW){ PAGES.push(build(group)); group=[]; } });
});
if(group.length) PAGES.push(build(group));
HOOKS.stage=(c,t,pal)=>{
  fill(c,pp[0]);
  c.strokeStyle=pp[2]; c.globalAlpha=.07; c.lineWidth=1;
  for(let x=0;x<W;x+=40*U){c.beginPath(); c.moveTo(x,0); c.lineTo(x,H); c.stroke();}
  for(let y=0;y<H;y+=40*U){c.beginPath(); c.moveTo(0,y); c.lineTo(W,y); c.stroke();}
  c.globalAlpha=1;
  const n=Math.max(0,lastAt(PAGES,t)), g=PAGES[n]; if(!g) return;
  const cs=Math.min(W*.9/g.cols,H*.7/g.rows,130*U), ox=(W-cs*g.cols)/2, oy=(H-cs*g.rows)/2;
  const enter=eOut(prog(t,g.s-.2,.45));
  c.translate(W/2,H/2); c.scale(.92+.08*enter,.92+.08*enter); c.translate(-W/2,-H/2);
  const XY=(p,i)=>[ox+(p.x+p.dx*i-g.x0)*cs, oy+(p.y+p.dy*i-g.y0)*cs];
  g.placed.forEach(p=>p.L.forEach((ch,i)=>{
    if(t<p.w.s-.35) return;
    const [x,y]=XY(p,i); c.fillStyle=pp[1]; box(c,x,y,cs,cs,round?cs*.2:0); c.fill(); c.strokeStyle=pp[2]; c.lineWidth=3*U; c.stroke();
  }));
  g.placed.forEach((p,k)=>{
    if(t>=p.w.s&&t<p.w.e) p.L.forEach((ch,i)=>{const [x,y]=XY(p,i); c.fillStyle=pal.accent; c.globalAlpha=.55; box(c,x,y,cs,cs,round?cs*.2:0); c.fill(); c.globalAlpha=1;});
    if(t<p.w.s-.35) return;
    const [x,y]=XY(p,0); txt(c,String(k+1),x+cs*.1,y+cs*.17,cs*.2,'sans-serif',pp[2],'left');
  });
  const done=new Set();
  g.placed.forEach(p=>p.L.forEach((ch,i)=>{
    const [x,y]=XY(p,i), key=x+','+y, at=p.w.s+i*Math.min(.09,(p.w.e-p.w.s)/p.L.length);
    if(t<at||done.has(key)) return; done.add(key);
    const q=prog(t,at,.14), s=fillMode==='stamp'?1+1.2*(1-q):eBack(q);
    c.save(); c.translate(x+cs/2,y+cs*.55); c.scale(s,s); txt(c,ch,0,0,cs*.6,"Georgia,'DejaVu Serif',serif",pp[2]); c.restore();
  }));
};
""")
