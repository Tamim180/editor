from presets._stage import preset, FLOW

PRESET = preset("lofi-room", "lofi-room", "chill", 600, {
    "hour": ("Time of day", ["night", "dusk", "rainy", "morning"]),
    "window": ("Window view", ["city", "hills", "sea", "space"]),
    "screen": ("Screen", ["monitor", "old-tv", "projector", "notebook"]),
}, FLOW + r"""
const HOUR={night:['#140f2e','#241a45','#0b1033','#2c2a6a'],dusk:['#2e1730','#5a2a45','#ff8a5c','#6a3a8a'],rainy:['#141c26','#26333f','#3a4a5c','#5c6e82'],morning:['#8a6a5a','#c59a7a','#9fd4ff','#ffe6c0']}[choose('hour',['night','dusk','rainy','morning'],51)];
const VIEW=choose('window',['city','hills','sea','space'],52), SCR=choose('screen',['monitor','old-tv','projector','notebook'],53);
const FONT=fontOf("'DejaVu Sans Mono','Courier New',monospace");
const SW=W*.9, SH=Math.min(H*(TALL?.4:.56),SW*(TALL?.95:.6)), SY=H*(TALL?.53:.5)+POSY*H*.35;
const LAY=LINES.map(L=>arrange(layout(L,(TALL?128:110)*U,FONT,SW*.86,TALL?5:3)));
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t);
  grad(c,HOUR[0],HOUR[1]);
  const wx=W*.08, wy=H*.04, ww=W*.84, wh=Math.max(H*.12,SY-SH/2-H*.09);
  c.save(); box(c,wx,wy,ww,wh,20*U); c.clip();
  const g=c.createLinearGradient(0,wy,0,wy+wh); g.addColorStop(0,HOUR[2]); g.addColorStop(1,HOUR[3]); c.fillStyle=g; c.fillRect(wx,wy,ww,wh);
  for(let i=0;i<5;i++){ const x=wx+mod(R(i)*ww+t*(14+6*i)*U,ww+300*U)-150*U; c.fillStyle='rgba(255,255,255,.16)'; c.beginPath(); c.ellipse(x,wy+wh*(.15+.1*i),120*U,30*U,0,0,TAU); c.fill(); }
  if(VIEW==='city'){ for(let i=0;i<12;i++){ const h=wh*(.25+.5*R(i+5)); c.fillStyle='#101022'; c.fillRect(wx+i*ww/12,wy+wh-h,ww/12-4,h); for(let k=0;k<10;k++) if(Math.sin(t*.8+i*3+k*7)>.3){ c.fillStyle='#ffd98a'; c.fillRect(wx+i*ww/12+(10+(k%2)*28)*U,wy+wh-h+(14+Math.floor(k/2)*34)*U,12*U,14*U); } } }
  else if(VIEW==='hills'){ for(let l=0;l<3;l++){ c.fillStyle=['#2f4a55','#1f3540','#12222b'][l]; c.beginPath(); c.moveTo(wx,wy+wh); for(let x=0;x<=ww;x+=20) c.lineTo(wx+x,wy+wh*(.55+l*.13)+Math.sin(x*.008+l*2+t*.05*(l+1))*wh*.09); c.lineTo(wx+ww,wy+wh); c.fill(); } }
  else if(VIEW==='sea'){ for(let l=0;l<6;l++){ c.fillStyle=`rgba(${20+l*5},${50+l*8},${90+l*9},.9)`; c.beginPath(); c.moveTo(wx,wy+wh); for(let x=0;x<=ww;x+=20) c.lineTo(wx+x,wy+wh*(.55+l*.075)+Math.sin(x*.03+t*(1.5+l*.3)+l)*9*U); c.lineTo(wx+ww,wy+wh); c.fill(); } }
  else { for(let i=0;i<60;i++) glow(c,wx+R(i+9)*ww,wy+R(i+10)*wh,(4+8*R(i+11))*U,'255,255,255',.4+.6*Math.sin(t*2+i)**2); const px=wx+ww*.7, py=wy+wh*.45; c.fillStyle='#c9779a'; c.beginPath(); c.arc(px,py,wh*.16,0,TAU); c.fill(); c.strokeStyle='#f0c890'; c.lineWidth=8*U; c.beginPath(); c.ellipse(px,py,wh*.3,wh*.06,-.35+Math.sin(t*.3)*.05,0,TAU); c.stroke(); }
  if(D.opt.hour==='rainy'||HOUR[0]==='#141c26'){ c.strokeStyle='rgba(220,235,255,.4)'; c.lineWidth=2*U; c.beginPath(); for(let i=0;i<90;i++){ const x=wx+R(i+20)*ww, y=wy+mod(R(i+21)*wh+t*900*U,wh); c.moveTo(x,y); c.lineTo(x-5*U,y+34*U); } c.stroke(); }
  c.restore();
  c.strokeStyle='#3a2a22'; c.lineWidth=18*U; box(c,wx,wy,ww,wh,20*U); c.stroke(); stroke(c,[[W/2,wy],[W/2,wy+wh]],10*U,'#3a2a22');
  const desk=Math.min(H*.86,SY+SH/2+H*.07);
  c.fillStyle='#4a2f22'; c.fillRect(0,desk,W,H-desk); c.fillStyle='#62402e'; c.fillRect(0,desk,W,18*U);
  const lx=W*.12; stroke(c,[[lx,desk],[lx-30*U,desk-120*U],[lx+50*U,desk-200*U]],12*U,'#222'); glow(c,lx+60*U,desk-180*U,(280+30*b)*U,'255,190,110',.45);
  const mx=W*.82; c.fillStyle='#e8ddd0'; box(c,mx-42*U,desk-90*U,84*U,90*U,12*U); c.fill(); for(let i=0;i<3;i++){ const pts=[]; for(let k=0;k<14;k++) pts.push([mx+(i-1)*22*U+Math.sin(k*.6-t*3+i)*12*U,desk-100*U-k*13*U]); stroke(c,pts,7*U,'rgba(255,255,255,.22)'); }
  const cx=W*.45, br=Math.sin(t*1.6)*6*U; c.fillStyle='#141018'; c.beginPath(); c.ellipse(cx,desk+62*U,115*U,62*U+br*.5,0,0,TAU); c.fill(); c.beginPath(); c.arc(cx+95*U,desk+30*U+br,48*U,0,TAU); c.fill();
  for(const s of [-1,1]){ c.beginPath(); c.moveTo(cx+95*U+s*44*U,desk+12*U+br); c.lineTo(cx+95*U+s*34*U,desk-44*U+br); c.lineTo(cx+95*U+s*8*U,desk-12*U+br); c.fill(); }
  stroke(c,[[cx-110*U,desk+70*U],[cx-170*U,desk+50*U+Math.sin(t*2)*20*U],[cx-200*U,desk+Math.sin(t*2+1)*30*U]],26*U,'#141018');
  const x0=W/2-SW/2, y0=SY-SH/2;
  const frame={monitor:['#1c1c24','#0d1430'],'old-tv':['#6b4a30','#10281e'],projector:['#d8d4c8','#f4f1e8'],notebook:['#a5503c','#f7f0dc']}[SCR];
  c.fillStyle=frame[0]; box(c,x0-24*U,y0-24*U,SW+48*U,SH+48*U,(SCR==='old-tv'?70:20)*U); c.fill();
  c.fillStyle=frame[1]; box(c,x0,y0,SW,SH,(SCR==='old-tv'?52:8)*U); c.fill();
  const light=SCR==='projector'||SCR==='notebook';
  if(SCR==='old-tv'){ stroke(c,[[W/2-90*U,y0-120*U],[W/2,y0-24*U],[W/2+90*U,y0-120*U]],8*U,'#222'); }
  if(SCR==='notebook') for(let y=y0+60*U;y<y0+SH;y+=60*U) stroke(c,[[x0+20*U,y],[x0+SW-20*U,y]],2*U,'rgba(70,110,170,.3)');
  else for(let y=y0+mod(t*40*U,10*U);y<y0+SH;y+=10*U){ c.fillStyle='rgba(0,0,0,.08)'; c.fillRect(x0,y,SW,3*U); }
  lines(c,LAY,t,W/2,SY,FONT,(w,on)=>on>.3?(light?'#c8323c':'#7dffcf'):(light?'#1d1a20':'#ffffff'),{plain:light,edge:null,spark:light?'#c8323c':'#7dffcf',from:2.8});
  for(let i=0;i<14;i++){ const life=mod(t*.09+R(i+60),1); c.globalAlpha=.6*Math.sin(Math.PI*life); txt(c,['♪','♫','♩'][i%3],R(i+61)*W+Math.sin(t*1.4+i)*40*U,desk-life*H*.5,(36+30*R(i+62))*U,'sans-serif','#ffe2b0'); c.globalAlpha=1; }
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,SY,W*.25,SY); const col=light?'#c8323c':'#7dffcf';
    stroke(c,pts,22*U,col+'44'); stroke(c,pts,8*U,col);
    if(pts.length){ const [x,y]=pts[pts.length-1]; if(Math.floor(t*3)%2) { c.fillStyle=col; c.fillRect(x+10*U,y-34*U,30*U,62*U); } } }
};
""")
