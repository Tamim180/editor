from presets._stage import preset, FLOW

PRESET = preset("last-cassette", "last-cassette", "sad", 530, {
    "shell": ("Cassette colour", ["smoke", "red", "cream", "blue"]),
    "label": ("Label", ["MIX TAPE", "SIDE A", "FOR YOU", "LAST ONE"]),
    "tape": ("Tape colour", ["brown", "black", "chrome"]),
}, FLOW + r"""
const shell={smoke:'#3a3d45',red:'#a8343b',cream:'#d9cba9',blue:'#2f5f9e'}[opt('shell',['smoke','red','cream','blue'],1)];
const label=opt('label',['MIX TAPE','SIDE A','FOR YOU','LAST ONE'],2);
const tape={brown:['#3b2114','#6d422a','#fff1d6'],black:['#0e0e11','#34343b','#ffffff'],chrome:['#8d97a6','#e3e9f2','#111722']}[opt('tape',['brown','black','chrome'],3)];
const FONT="'Trebuchet MS',Verdana,sans-serif", CW=Math.min(W*.62,H*(TALL?.36:.46)), CH=CW*.62;
const CY=TALL?H*.21:H*.25, BAND=(TALL?210:178)*U;
const LAY=LINES.map(L=>layout(L,BAND*.7,FONT,W*.84,TALL?4:2));
const END=WORDS.length?WORDS[WORDS.length-1].e:1;
const turn=t=>{let a=t*2.2; for(const w of WORDS){ if(w.s>t) break; a+=2.4*Math.min(t,w.e)-2.4*w.s; } return a;};
function reel(c,x,y,r,a,rad){
  c.fillStyle=tape[0]; c.beginPath(); c.arc(x,y,rad,0,TAU); c.fill();
  c.strokeStyle='rgba(255,255,255,.14)'; c.lineWidth=2*U; for(let q=r*1.15;q<rad;q+=9*U){ c.beginPath(); c.arc(x,y,q,a+q,a+q+4); c.stroke(); }
  c.fillStyle='#f1ede4'; c.beginPath(); c.arc(x,y,r,0,TAU); c.fill();
  c.save(); c.translate(x,y); c.rotate(a); c.fillStyle='#17171b'; c.beginPath(); c.arc(0,0,r*.55,0,TAU); c.fill();
  c.fillStyle='#f1ede4'; for(let i=0;i<6;i++){ c.rotate(TAU/6); c.fillRect(-r*.08,r*.28,r*.16,r*.32); } c.restore();
}
HOOKS.stage=(c,t,pal)=>{
  grad(c,pal.bg1,mix(pal.bg2,pal.accent,.25));
  const b=beatAt(t), act=activity(t);
  c.strokeStyle=pal.accent; c.lineWidth=4*U;
  for(let i=Math.max(0,lastAt(WORDS,t)-5);i<=lastAt(WORDS,t);i++){ const a=t-WORDS[i].s; if(a<0||a>1.6) continue; c.globalAlpha=.2*(1-a/1.6); c.beginPath(); c.arc(W/2,CY,CH*.5+a*CW*.8,0,TAU); c.stroke(); }
  c.globalAlpha=1;
  const bars=TALL?36:56;
  for(let i=0;i<bars;i++){ const v=.08+act*(.35+.65*Math.abs(Math.sin(t*(5+4*R(i))+i*1.7)))*(.35+.65*R(i+Math.floor(t*9)))+b*.25, h=v*H*.07; c.fillStyle=mix(pal.accent,pal.text,v*.6); c.globalAlpha=.3; box(c,i*W/bars+4*U,H-h,W/bars-8*U,h+20,8*U); c.fill(); }
  c.globalAlpha=1;
  for(let i=0;i<8;i++){ const life=mod(t*(.04+.04*R(i))+R(i+1),1), x=R(i+2)*W+Math.sin(t*1.5+i)*50*U, y=H*1.05-life*H*1.15; c.save(); c.translate(x,y); c.rotate(.4*Math.sin(t*2+i)); c.globalAlpha=.3*Math.sin(Math.PI*life); txt(c,['♪','♫','♩','♬'][i%4],0,0,(40+46*R(i+3))*U*(1+.3*b),'sans-serif',i%2?pal.accent:pal.text); c.restore(); }
  c.save(); c.translate(W/2,CY+8*U*Math.sin(t*1.4)); c.rotate(.025*Math.sin(t*.8)); const z=1+.012*b; c.scale(z,z);
  c.fillStyle='rgba(0,0,0,.4)'; box(c,-CW/2+16*U,-CH/2+22*U,CW,CH,34*U); c.fill();
  c.fillStyle=shell; box(c,-CW/2,-CH/2,CW,CH,34*U); c.fill(); c.strokeStyle='rgba(255,255,255,.3)'; c.lineWidth=4*U; c.stroke();
  c.fillStyle='#f6efdd'; box(c,-CW*.43,-CH*.41,CW*.86,CH*.63,18*U); c.fill();
  c.fillStyle=pal.accent; c.fillRect(-CW*.43,-CH*.2,CW*.86,CH*.07);
  txt(c,label,0,-CH*.3,CH*.11,"'Segoe Script','Comic Sans MS',cursive",'#2a211c');
  c.fillStyle='#14141a'; box(c,-CW*.32,-CH*.1,CW*.64,CH*.27,CH*.13); c.fill();
  c.save(); box(c,-CW*.32,-CH*.1,CW*.64,CH*.27,CH*.13); c.clip();
  const done=clamp(t/END), a=turn(t), r=CH*.085;
  reel(c,-CW*.2,CH*.035,r,a,r+CH*.14*(1-done)); reel(c,CW*.2,CH*.035,r,a,r+CH*.14*done); c.restore();
  c.fillStyle='rgba(0,0,0,.3)'; c.beginPath(); c.moveTo(-CW*.3,CH/2); c.lineTo(-CW*.24,CH*.29); c.lineTo(CW*.24,CH*.29); c.lineTo(CW*.3,CH/2); c.fill();
  for(const sx of [-1,1]) for(const sy of [-1,1]){ c.save(); c.translate(sx*CW*.455,sy*CH*.42); c.rotate(.7*sx*sy); c.fillStyle='#c9ccd2'; c.beginPath(); c.arc(0,0,11*U,0,TAU); c.fill(); c.fillStyle='#555'; c.fillRect(-8*U,-2*U,16*U,4*U); c.restore(); }
  c.restore();
  dim(c,.18);
  const n=lineAt(t), mid=TALL?H*.62:H*.68;
  const strips=(k,out)=>{
    const lay=LAY[k], rows={};
    lay.words.forEach(q=>(rows[q.y]=rows[q.y]||[]).push(q));
    Object.keys(rows).sort((a,b)=>a-b).map(y=>rows[y]).forEach((row,ri)=>{
      const side=(ri+k)%2?1:-1, inE=eOut(prog(t,LINES[k].s-.3+ri*.08,.5)), slide=side*((1-inE)*W*1.2-out*out*W*1.3);
      const by=mid+(ri-(Object.keys(rows).length-1)/2)*Math.min(BAND*1.15,H*.5/Object.keys(rows).length);
      const hh=Math.min(BAND,H*.44/Object.keys(rows).length), sc=hh/BAND;
      const wave=x=>by+Math.sin(x*.006+t*3+ri)*8*U;
      const g=c.createLinearGradient(0,by-hh/2,0,by+hh/2); g.addColorStop(0,tape[0]); g.addColorStop(.3,tape[1]); g.addColorStop(.6,tape[0]); g.addColorStop(1,tape[0]);
      c.fillStyle=g; c.beginPath();
      for(let x=-20;x<=W+20;x+=16) c.lineTo(x+slide,wave(x)-hh/2);
      for(let x=W+20;x>=-20;x-=16) c.lineTo(x+slide,wave(x)+hh/2);
      c.fill();
      c.fillStyle='rgba(255,255,255,.2)'; for(let x=mod(-t*260*U*side,60*U);x<W;x+=60*U){ c.fillRect(x+slide,wave(x)-hh/2+7*U,22*U,4*U); c.fillRect(x+slide,wave(x)+hh/2-11*U,22*U,4*U); }
      row.forEach(q=>{
        const w=q.w, p=prog(t,w.s,.3), x=W/2+q.x+slide, h=hold(w,t), on=live(w,t);
        const tx=x, ty=wave(x-slide), e=eOut(p);
        if(!out) impact(c,tx,ty,q.wd*.55*sc,w,t,pal.accent);
        c.save(); c.translate(p>0?W/2+(tx-W/2)*e:tx, p>0?CY+(ty-CY)*e-on*16*U:ty);
        c.rotate((1-e)*(p>0?(R(w.i)-.5)*2.5:0));
        const s=sc*(p>0?punch(w,t,.2)+.9*Math.sin(Math.PI*p):1); c.scale(s,s);
        if(p>0&&on>.05){ c.fillStyle=pal.accent; box(c,-q.wd/2-20*U,-lay.size*.64,q.wd+40*U,lay.size*1.28,18*U); c.fill(); }
        c.globalAlpha=p>0?1:.16;
        fxText(c,w,t,lay.size,FONT,(p>0&&on>.05)?'#ffffff':tape[2]); c.restore();
      });
    });
  };
  if(n>0){ const out=prog(t,LINES[n].s-.3,.5); if(out<1) strips(n-1,out); }
  strips(n,0);
  const gp=gapAt(t);
  if(gp){
    const mid2=TALL?H*.62:H*.68, pts=gapPath(t,gp,W/2,mid2,W*.2,mid2);
    pts.unshift([W/2,CY+CH/2]);
    c.globalAlpha=gp.k; stroke(c,pts,34*U,tape[0]); stroke(c,pts,22*U,tape[1]);
    c.setLineDash([14*U,26*U]); c.lineDashOffset=-t*220*U; stroke(c,pts,6*U,pal.accent); c.setLineDash([]);
    const h2=pts[pts.length-1]; c.translate(...h2); c.rotate(.3*Math.sin(t*5)); txt(c,'♫',0,-30*U,90*U*(1+.2*Math.sin(t*8)),'sans-serif','#ffffff');
  }
};
""")
