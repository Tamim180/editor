from presets._stage import preset

PRESET = preset("block-tower", "block-tower", "energetic", 340, {
    "material": ("Block material", ["wood", "stone", "candy", "glass"]),
    "stacking": ("Stacking", ["straight", "zigzag", "messy"]),
    "collapse": ("Collapse", ["topple", "explode", "drop"]),
}, r"""
const mat=opt('material',['wood','stone','candy','glass'],1), stack=opt('stacking',['straight','zigzag','messy'],2), fall=opt('collapse',['topple','explode','drop'],3);
const FONT="'Arial Black','DejaVu Sans',sans-serif", BH=(TALL?150:132)*U;
const COL={wood:['#c98d4b','#a86f35','#dcab6c'],stone:['#8d9299','#6f747c','#adb2b8'],candy:['#ff6b81','#4ecdc4','#ffd166'],glass:['rgba(160,215,255,.34)','rgba(200,170,255,.34)','rgba(160,255,215,.34)']}[mat];
const mctx=document.createElement('canvas').getContext('2d'); mctx.font=`800 ${BH*.55}px ${FONT}`;
const TOWERS=[];
WORDS.forEach(w=>{
  let tw=TOWERS[TOWERS.length-1];
  if(!tw||tw.sec!==w.sec||tw.blocks.length>=12){ tw={sec:w.sec,s:w.s,blocks:[]}; TOWERS.push(tw); }
  const n=tw.blocks.length, wide=Math.min(W*.82,Math.max(mctx.measureText(w.w).width+BH*.7,BH*1.7));
  const off=stack==='straight'?0:stack==='zigzag'?(n%2?1:-1)*46*U:(rnd(w.i*7+D.seed%83)-.5)*150*U;
  tw.blocks.push({w,wide,x:off,n});
});
TOWERS.forEach((tw,i)=>tw.end=i+1<TOWERS.length?TOWERS[i+1].s:1e9);
HOOKS.stage=(c,t,pal)=>{
  grad(c,pal.bg1,pal.bg2);
  c.fillStyle=pal.accent; c.globalAlpha=.18;
  for(let i=0;i<14;i++){ box(c,rnd(i+D.seed%71)*W,rnd(i+31)*H,(30+70*rnd(i+5))*U,(30+70*rnd(i+5))*U,10*U); c.fill(); }
  c.globalAlpha=1;
  const n=Math.max(0,lastAt(TOWERS,t)), tw=TOWERS[n]; if(!tw) return;
  const shown=tw.blocks.filter(b=>t>=b.w.s-.28);
  let height=0; shown.forEach(b=>height+=eOut(prog(t,b.w.s-.1,.35)));
  const base=H*.82+Math.max(0,height*BH-H*.5);
  c.fillStyle=mix(pal.bg2,pal.accent,.45); c.fillRect(0,base,W,H);
  const last=tw.blocks[tw.blocks.length-1].w, from=Math.max(tw.end-.7,Math.min(last.e,tw.end-.3)), q=tw.end<1e8?prog(t,from,tw.end-from):0;
  shown.forEach(b=>{
    const land=prog(t,b.w.s-.28,.28), squash=Math.sin(Math.PI*prog(t,b.w.s,.22))*.12;
    let x=W/2+b.x, y=base-BH*(b.n+.5)-(1-land*land)*H*.9, rot=0;
    x+=Math.sin(t*2.2)*b.n*b.n*.22*U*(stack==='messy'?1.8:1); rot+=Math.sin(t*2.2)*b.n*.0025;
    if(q>0){
      const r=rnd(b.w.i*11+3)-.5, g=q*q;
      if(fall==='topple'){ x+=(b.n+1)*g*110*U; y+=g*b.n*BH*.8; rot+=g*(.5+b.n*.09); }
      else if(fall==='explode'){ x+=r*q*W*1.6; y+=(rnd(b.w.i+8)-.6)*q*H*.7+g*H*.4; rot+=r*q*9; }
      else { y+=g*H*(.5+rnd(b.w.i+2)); rot+=r*g*2; }
    }
    c.save(); c.translate(x,y+BH*.5*squash); c.rotate(rot); c.scale(1+squash,1-squash);
    c.fillStyle='rgba(0,0,0,.3)'; box(c,-b.wide/2+12*U,-BH/2+12*U,b.wide,BH-6*U,16*U); c.fill();
    c.fillStyle=COL[b.w.i%3]; box(c,-b.wide/2,-BH/2,b.wide,BH-6*U,mat==='candy'?BH*.4:12*U); c.fill();
    c.strokeStyle=(t>=b.w.s&&t<b.w.e)?pal.accent:'rgba(0,0,0,.35)'; c.lineWidth=(t>=b.w.s&&t<b.w.e)?10*U:4*U; c.stroke();
    if(mat==='wood'){ c.strokeStyle='rgba(80,40,5,.3)'; c.lineWidth=3*U; for(let j=1;j<4;j++){ c.beginPath(); c.moveTo(-b.wide*.45,-BH/2+j*BH*.24); c.bezierCurveTo(-b.wide*.1,-BH/2+j*BH*.24-9*U,b.wide*.15,-BH/2+j*BH*.24+9*U,b.wide*.45,-BH/2+j*BH*.24); c.stroke(); } }
    txt(c,b.w.w,0,-2*U,BH*.55,FONT,mat==='glass'?'#ffffff':'#1c130b','center',b.wide*.86);
    c.restore();
  });
};
""")
