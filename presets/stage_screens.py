from presets._stage import preset, FLOW

PRESET = preset("stage-screens", "stage-screens", "energetic", 580, {
    "wall": ("Screen wall", ["one-big", "three-panels", "tile-grid", "arch"]),
    "rig": ("Stage lights", ["beams", "lasers", "spots", "strobes"]),
    "tone": ("Colours", ["festival", "sunset", "electric", "mono"]),
}, FLOW + r"""
const TONE={festival:['#ff2e88','#2ee6ff','#ffe14d'],sunset:['#ff6a3d','#ff3d7f','#ffc14d'],electric:['#3d6bff','#a23dff','#3dffd0'],mono:['#ffffff','#aab4c8','#ffffff']}[choose('tone',['festival','sunset','electric','mono'],51)];
const WALL=choose('wall',['one-big','three-panels','tile-grid','arch'],52), RIG=choose('rig',['beams','lasers','spots','strobes'],53);
const FONT=fontOf("'Arial Black',Impact,'DejaVu Sans',sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?150:136)*U,FONT,W*.8,TALL?4:3)));
const SY=H*(.46+POSY), SH=H*(TALL?.46:.66);
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), a=activity(t);
  fill(c,'#05050a');
  const panels=WALL==='one-big'?[[.03,0,.94,1]]:WALL==='three-panels'?[[.02,.06,.2,.88],[.24,0,.52,1],[.78,.06,.2,.88]]:WALL==='arch'?[[.02,.3,.16,.7],[.19,.1,.16,.9],[.36,0,.28,1],[.65,.1,.16,.9],[.82,.3,.16,.7]]:[...Array(20)].map((_,i)=>[(i%4)*.242+.02,Math.floor(i/4)*.2,.232,.19]);
  panels.forEach((p,i)=>{ const x=p[0]*W, y=SY-SH/2+p[1]*SH, w=p[2]*W, h=p[3]*SH;
    const g=c.createLinearGradient(x,y,x+w,y+h); const col=TONE[(i+Math.floor(t*.7))%3];
    g.addColorStop(0,'#0c0c18'); g.addColorStop(.5+.45*Math.sin(t*1.3+i),col+'55'); g.addColorStop(1,'#0c0c18');
    c.fillStyle=g; c.fillRect(x,y,w,h); c.strokeStyle=col; c.lineWidth=(4+6*b)*U; c.strokeRect(x,y,w,h); });
  c.fillStyle='rgba(0,0,0,.35)'; for(let y=SY-SH/2;y<SY+SH/2;y+=12*U) c.fillRect(0,y,W,3*U);
  c.save(); c.globalCompositeOperation='lighter';
  for(let i=0;i<6;i++){ const x=W*(i+.5)/6, sway=Math.sin(t*(1.1+.2*i)+i*2), col=TONE[i%3];
    if(RIG==='beams'){ c.fillStyle=col+'22'; c.beginPath(); c.moveTo(x-14*U,0); c.lineTo(x+14*U,0); c.lineTo(x+sway*W*.3+110*U,H); c.lineTo(x+sway*W*.3-110*U,H); c.fill(); }
    else if(RIG==='lasers'){ for(let k=-1;k<=1;k++) stroke(c,[[x,H*.02],[x+(sway+k*.35)*W*.5,H]],4*U,col+'99'); }
    else if(RIG==='spots'){ glow(c,x+sway*W*.12,H*(.1+.05*Math.sin(t*2+i)),(150+110*b)*U,['255,90,160','90,220,255','255,220,110'][i%3],.45); }
    else if(R(i+Math.floor(t*6))>.6){ glow(c,x,R(i*3+Math.floor(t*6))*H*.3,220*U,'255,255,255',.4); } }
  c.restore();
  dim(c,.2);
  lines(c,LAY,t,W/2,SY,FONT,(w,on)=>on>.3?TONE[w.i%3]:'#ffffff',{glow:TONE[0],spark:TONE[2]});
  c.fillStyle='#020204'; for(let i=0;i<26;i++){ const x=(i+.5)*W/26+(R(i)-.5)*30*U, jump=Math.abs(Math.sin(t*(3+2*R(i+1))+i))*(14+40*b)*U, y=H*.93-R(i+2)*H*.04-jump; c.beginPath(); c.arc(x,y,(30+14*R(i+3))*U,0,TAU); c.fill(); c.fillRect(x-42*U,y+20*U,84*U,H); if(i%3===0){ stroke(c,[[x+26*U,y+40*U],[x+60*U+Math.sin(t*4+i)*14*U,y-70*U]],14*U,'#020204'); glow(c,x+60*U,y-78*U,34*U,'255,240,200',.8); } }
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,SY,W*.25,SY);
    for(let i=0;i<pts.length;i+=3){ const col=TONE[Math.floor(i/3+t*8)%3]; c.fillStyle=col; const z=(16+8*Math.sin(t*10-i*.3))*U; c.fillRect(pts[i][0]-z/2,pts[i][1]-z/2,z,z); }
    if(pts.length){ const h=pts[pts.length-1]; stroke(c,[[W/2,0],h],6*U,'rgba(255,255,255,.55)'); glow(c,...h,120*U,'255,255,255',.9); } }
};
""")
