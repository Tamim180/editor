from presets._stage import preset, FLOW

PRESET = preset("silk-ribbon", "silk-ribbon", "romantic", 550, {
    "silk": ("Silk colour", ["crimson", "blush", "royal", "emerald", "gold"]),
    "petals": ("In the air", ["rose-petals", "hearts", "sparkles"]),
    "flow": ("Ribbon flow", ["gentle", "wavy", "diagonal"]),
}, FLOW + r"""
const silk={crimson:['#5a0618','#c4143c','#ff7a93','#1a0309','#3d0a18'],blush:['#a84a66','#f08ca8','#ffe0e8','#2a0f1c','#5a2a40'],royal:['#14206b','#3550d8','#9db4ff','#050820','#141c4a'],
  emerald:['#04402f','#0f9a70','#8ff0cc','#021410','#0a3328'],gold:['#7a5210','#d9a62e','#fff0b8','#140e03','#3c2b0a']}[opt('silk',['crimson','blush','royal','emerald','gold'],1)];
const air=opt('petals',['rose-petals','hearts','sparkles'],2), flow=opt('flow',['gentle','wavy','diagonal'],3);
const FONT="Georgia,'Palatino Linotype','DejaVu Serif',serif", SIZE=(TALL?150:136)*U, BW=SIZE*1.7;
const GR=(()=>{const g=new Intl.Segmenter(); return s=>[...g.segment(s)].map(x=>x.segment);})();
const LAY=LINES.map(L=>layout(L,SIZE,FONT,W*.8,TALL?4:3));
const AMP={gentle:20,wavy:44,diagonal:24}[flow]*U, TILT={gentle:.03,wavy:.02,diagonal:.14}[flow];
const curve=(x,t,ri,k)=>Math.sin(x*.0052/U*(W>H?.7:1)-t*1.2+ri*.35+k)*AMP+Math.sin(x*.011/U-t*1.1+ri*.25)*AMP*.3+(x-W/2)*TILT*(k%2?1:-1);
function band(c,y0,th,t,ri,k,from,to,cols,alpha){
  if(to-from<4) return;
  const f=x=>y0+curve(x,t,ri,k), tw=x=>th*(.5+.07*Math.sin(x*.008/U+t*2.3+ri));
  c.globalAlpha=alpha;
  const g=c.createLinearGradient(mod(t*220*U,W)-W,0,mod(t*220*U,W)+W,0);
  [cols[0],cols[1],cols[2],cols[1],cols[0],cols[1],cols[2],cols[1],cols[0]].forEach((q,i)=>g.addColorStop(i/8,q));
  c.fillStyle=g; c.beginPath();
  for(let x=from;x<=to;x+=14) c.lineTo(x,f(x)-tw(x));
  c.lineTo(to+th*.35,f(to)); 
  for(let x=to;x>=from;x-=14) c.lineTo(x,f(x)+tw(x));
  c.lineTo(from-th*.35,f(from)); c.fill();
  c.strokeStyle='rgba(255,255,255,.4)'; c.lineWidth=3*U;
  for(const o of [-.72,.72]){ c.beginPath(); for(let x=from;x<=to;x+=14) c.lineTo(x,f(x)+tw(x)*o); c.stroke(); }
  c.globalAlpha=1;
}
HOOKS.stage=(c,t,pal)=>{
  grad(c,silk[3],silk[4]);
  const b=beatAt(t), n=lineAt(t);
  for(let i=0;i<7;i++) glow(c,mod(R(i+20)*W+t*30*U*(R(i)-.5),W),mod(R(i+21)*H-t*18*U,H),(60+150*R(i+22))*U*(1+.2*b),'255,200,210',.07+.07*Math.sin(t+i)**2);
  for(let i=0;i<2;i++) band(c,H*(.1+.8*i)+40*U*Math.sin(t*.7+i*2),(26+44*R(i+7))*U,t*(.8+.2*i),i+3,i,-60,W+60,silk,.2);
  const piece=(i,front)=>{
    const depth=front?1.6:.8, sp=(70+110*R(i+1))*U*depth, y=mod(R(i+2)*H+t*sp,H+200*U)-100*U, x=mod(R(i+3)*W+t*45*U*depth+Math.sin(t*1.6+i)*80*U,W+100*U)-50*U;
    const s=(10+18*R(i+4))*U*depth*(1+.25*b)*(air==='sparkles'?.6:1);
    c.save(); c.translate(x,y); c.rotate(t*(R(i+5)-.5)*3+i); c.scale(1,Math.max(.15,Math.abs(Math.cos(t*(1.5+R(i+6))+i)))); c.globalAlpha=front?.85:.55;
    if(air==='hearts'){ c.fillStyle=silk[2]; heart(c,0,0,s); c.fill(); }
    else if(air==='sparkles'){ c.fillStyle='#fff3d0'; star(c,0,0,s*1.7); c.fill(); }
    else { c.fillStyle=i%2?silk[1]:silk[2]; c.beginPath(); c.moveTo(0,-s); c.bezierCurveTo(s*1.3,-s,s,s*.8,0,s); c.bezierCurveTo(-s,s*.8,-s*1.3,-s,0,-s); c.fill(); }
    c.restore();
  };
  for(let i=0;i<16;i++) piece(i,false);
  dim(c,.15);
  const draw=(k,out)=>{
    const lay=LAY[k], L=LINES[k], rows={};
    lay.words.forEach(q=>(rows[q.y]=rows[q.y]||[]).push(q));
    const keys=Object.keys(rows).sort((a,b)=>a-b), count=keys.length, gap=Math.min(BW*1.35,H*.7/count);
    keys.forEach((key,ri)=>{
      const dir=(ri+k)%2?-1:1, unfurl=eio(prog(t,L.s-.35+ri*.1,.7)), gone=eio(out);
      const y0=H*.5+(ri-(count-1)/2)*gap, th=Math.min(BW,gap*.82), sc=th/BW;
      let from=-60, to=W+60;
      if(dir>0){ to=-60+(W+120)*unfurl; from=-60+(W+120)*gone; } else { from=W+60-(W+120)*unfurl; to=W+60-(W+120)*gone; }
      c.fillStyle='rgba(0,0,0,.25)'; c.beginPath(); for(let x=from;x<=to;x+=20) c.lineTo(x,y0+curve(x,t,ri,k)-th*.5+34*U); for(let x=to;x>=from;x-=20) c.lineTo(x,y0+curve(x,t,ri,k)+th*.5+34*U); c.fill();
      band(c,y0,th,t,ri,k,from,to,silk,1);
      rows[key].forEach(q=>{
        const w=q.w, h=hold(w,t), letters=GR(capsOf(w)?w.w.toUpperCase():w.w), on=live(w,t), mode=entranceOf(w), hm=heldOf(w), wx=W/2+q.x, wy=y0+curve(wx,t,ri,k);
        if(!out){ impact(c,wx,wy,q.wd*.55,w,t,'#ffffff'); if(on>0) glow(c,wx,wy,q.wd*.8+90*U,'255,255,255',.3*on); }
        mc.font=`800 ${lay.size}px ${FONT}`;
        let done=0;
        letters.forEach((ch,i)=>{
          const wd=mc.measureText(letters.slice(0,i+1).join('')).width, cw=wd-done, x=W/2+q.x-q.wd/2+done+cw/2; done=wd;
          if(x<from||x>to) return;
          const lp=prog(t,w.s+i*Math.min(.05,(w.e-w.s)/letters.length),.3);
          const y=y0+curve(x,t,ri,k), ang=Math.atan((curve(x+10,t,ri,k)-curve(x-10,t,ri,k))/20);
          c.save(); c.translate(x,y); c.rotate(ang); c.scale(sc,sc);
          const s=1+(lp>0?1.3*Math.sin(Math.PI*lp):0)+.16*on+h*(hm==='bulge'?.3+.4*Math.max(0,Math.sin(t*8-i*.8)):.35); 
          if(lp>0){ const u=1-eOut(lp); if(mode==='spin') c.rotate(u*(i%2?5:-5)); else if(mode==='drop') c.translate(0,-u*lay.size*2.5); else if(mode==='gather') c.translate(u*(R(w.i+i)-.5)*lay.size*8,u*(R(w.i*3+i)-.5)*lay.size*8); else if(mode==='flip') c.scale(1,Math.max(.05,eBack(lp))); else if(mode==='stretch') c.scale(1+u*1.6,1); }
          if(h>0&&hm==='shake') c.translate(Math.sin(t*61+i*7)*10*h*U,Math.sin(t*47+i*3)*10*h*U);
          c.translate(0,-(lp>0?110*Math.sin(Math.PI*lp):0)*U-on*18*U+h*(hm==='wave'||hm==='echo'?30:8)*U*Math.sin(t*11-i*.8)); c.scale(s,s);
          const gq=gapAt(t); c.globalAlpha=(lp>0?1:.25)*(gq?1-.8*gq.k:1);
          if(lp>0&&t<w.e){ c.shadowColor='#fff'; c.shadowBlur=30*U; }
          c.lineJoin='round'; c.lineWidth=9*U; c.strokeStyle='rgba(0,0,0,.35)'; c.font=`800 ${lay.size}px ${FONT}`; c.textAlign='center'; c.textBaseline='middle'; if(lp>0) c.strokeText(ch,0,0);
          txt(c,ch,0,0,lay.size,FONT,lp>0?'#ffffff':'#ffe9ee'); c.restore();
        });
        const age=t-w.s;
        if(age>=0&&age<.9){ for(let j=0;j<12;j++){ const a=R(w.i*17+j)*TAU, d=(80+260*R(w.i+j))*U*eOut(age/.9), x=W/2+q.x+Math.cos(a)*d, y=y0+curve(W/2+q.x,t,ri,k)+Math.sin(a)*d; c.globalAlpha=1-age/.9; c.fillStyle=j%2?'#ffffff':silk[2]; if(air==='hearts'){heart(c,x,y,11*U); c.fill();} else {star(c,x,y,18*U); c.fill();} c.globalAlpha=1; } }
      });
    });
  };
  c.save(); c.translate(W/2,H/2); const z=1+.018*b+.015*Math.sin(t*.6); c.scale(z,z); c.translate(-W/2,-H/2);
  if(n>0){ const out=prog(t,LINES[n].s-.35,.6); if(out<1) draw(n-1,out); }
  draw(n,0);
  c.restore();
  
  const gp=gapAt(t);
  if(gp){
    const pts=gapPath(t,gp,W/2,H*.5,W*.2,H*.5);
    c.globalAlpha=gp.k;
    for(let i=1;i<pts.length;i++){ const wd=(14+34*Math.abs(Math.sin(i*.11-t*3)))*U; stroke(c,[pts[i-1],pts[i]],wd,i%26<13?silk[1]:silk[2]); }
    stroke(c,pts,3*U,'rgba(255,255,255,.8)');
    if(pts.length){ c.fillStyle='#ffffff'; heart(c,...pts[pts.length-1],28*U*(1+.3*Math.sin(t*9))); c.fill(); }
  }};
""")
