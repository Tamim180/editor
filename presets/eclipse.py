from presets._stage import preset, FLOW

PRESET = preset("eclipse", "eclipse", "dark", 650, {
    "corona": ("Corona colour", ["white-gold", "blood", "aqua", "magenta"]),
    "rays": ("Rays", ["spokes", "rings", "flares"]),
    "stars": ("Sky", ["stars", "dust", "clear"]),
}, FLOW + r"""
const CO={'white-gold':['255,235,190','#ffeec4'],blood:['255,60,50','#ff6a5c'],aqua:['80,230,255','#a0f0ff'],magenta:['255,80,220','#ff9ae8']}[choose('corona',['white-gold','blood','aqua','magenta'],51)];
const RAY=choose('rays',['spokes','rings','flares'],52), SKYK=choose('stars',['stars','dust','clear'],53);
const FONT=fontOf("Georgia,'DejaVu Serif',serif");
const CX=W/2, CY=H*(TALL?.4:.5)+POSY*H*.4, DISC=Math.min(W,H)*(TALL?.2:.2), SIZE=(TALL?100:92)*U;
function ringLine(c,k,t,out){
  const L=LINES[k]; if(!L) return;
  c.font=`800 ${SIZE}px ${FONT}`;
  const ws=L.words.map(w=>c.measureText(w.w).width+SIZE*.5), tot=ws.reduce((a,b)=>a+b,0), Rr=DISC*1.6+SIZE*.5;
  const span=Math.min(tot/Rr,TAU*.9), sc=Math.min(1,span*Rr/tot), start=-span/2; let cum=0;
  L.words.forEach((w,i)=>{
    const a=start+(cum+ws[i]/2)/tot*span; cum+=ws[i];
    if(t<w.s) return;
    const on=live(w,t), k2=punch(w,t,2.4);
    c.save(); c.translate(CX,CY); c.rotate(a); c.translate(0,-Rr-on*16*U); c.scale(sc*k2,sc*k2); c.globalAlpha*=1-out;
    c.shadowColor=`rgb(${CO[0]})`; c.shadowBlur=(16+30*on)*U;
    fxText(c,w,t,SIZE,FONT,on>.3?CO[1]:'#ffffff','rgba(0,0,0,.5)'); c.restore();
    if(!out) impact(c,CX+Math.sin(a)*Rr,CY-Math.cos(a)*Rr,SIZE*.8,w,t,CO[1]);
  });
}
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t);
  fill(c,'#020204');
  if(SKYK!=='clear') for(let i=0;i<(SKYK==='stars'?110:50);i++) glow(c,R(i+400)*W,R(i+401)*H,(SKYK==='stars'?4:12)*U*(1+R(i+402)),'255,255,255',.3+.5*Math.sin(t*1.6+i)**2*(SKYK==='stars'?1:.4));
  glow(c,CX,CY,DISC*(3.2+.5*b),CO[0],.5+.15*b);
  c.save(); c.translate(CX,CY);
  if(RAY==='spokes'){ c.rotate(t*.12); c.fillStyle=`rgba(${CO[0]},.1)`; for(let i=0;i<24;i++){ c.rotate(TAU/24); c.beginPath(); c.moveTo(0,0); c.lineTo(DISC*(4+2*R(i)),-16*U); c.lineTo(DISC*(4+2*R(i)),16*U); c.fill(); } }
  else if(RAY==='rings'){ for(let i=0;i<5;i++){ const r=mod(t*.2+i/5,1); c.strokeStyle=`rgba(${CO[0]},${.4*(1-r)})`; c.lineWidth=(8+10*b)*U; c.beginPath(); c.arc(0,0,DISC*(1.1+r*3.2),0,TAU); c.stroke(); } }
  else { for(let i=0;i<7;i++){ const a=t*.3+i*.9, r=DISC*(1+.25*Math.sin(t*1.7+i)); c.strokeStyle=`rgba(${CO[0]},.7)`; c.lineWidth=7*U; c.beginPath(); c.arc(0,0,r*1.08,a,a+.7); c.stroke(); glow(c,Math.cos(a+.35)*r*1.1,Math.sin(a+.35)*r*1.1,60*U,CO[0],.6); } }
  c.fillStyle=`rgb(${CO[0]})`; c.beginPath(); c.arc(0,0,DISC*1.07,0,TAU); c.fill(); c.fillStyle='#000'; c.beginPath(); c.arc(0,0,DISC,0,TAU); c.fill(); c.restore();
  const n=lineAt(t);
  if(n>0){ const out=prog(t,LINES[n].s-.3,.45); if(out<1) ringLine(c,n-1,t,out); }
  ringLine(c,n,t,0);
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,CX,CY,W*.25,CY); stroke(c,pts,26*U,`rgba(${CO[0]},.3)`); stroke(c,pts,7*U,CO[1]); if(pts.length) glow(c,...pts[pts.length-1],100*U,CO[0],.9); }
};
""")
