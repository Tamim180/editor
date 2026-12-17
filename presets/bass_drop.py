from presets._stage import preset, FLOW

PRESET = preset("bass-drop", "bass-drop", "energetic", 570, {
    "core": ("Centre piece", ["speaker", "rings", "cube", "burst"]),
    "scheme": ("Colours", ["acid", "magma", "ice", "ultraviolet"]),
    "floor": ("Floor", ["grid", "bars", "tiles", "none"]),
}, FLOW + r"""
const SC={acid:['#050a02','#b6ff1a','#ff2bd6'],magma:['#0d0301','#ff5a1f','#ffd11a'],ice:['#020812','#22d3ff','#ffffff'],ultraviolet:['#09021a','#9b4dff','#21ffd0']}[choose('scheme',['acid','magma','ice','ultraviolet'],51)];
const CORE=choose('core',['speaker','rings','cube','burst'],52), FLOOR=choose('floor',['grid','bars','tiles','none'],53);
const FONT=fontOf("Impact,'Arial Black','DejaVu Sans Condensed',sans-serif");
const LAY=LINES.map(L=>arrange(layout(L,(TALL?190:170)*U,FONT,W*.84,TALL?4:3)));
HOOKS.stage=(c,t,pal)=>{
  const b=beatAt(t), a=activity(t), cy=H*.5;
  fill(c,SC[0]);
  const k=Math.max(0,lastAt(WORDS,t)), age=WORDS[k]?t-WORDS[k].s:9;
  if(age>=0&&age<.3){ c.translate(Math.sin(t*90)*18*U*(1-age/.3),Math.cos(t*77)*18*U*(1-age/.3)); }
  c.save(); c.translate(W/2,cy); c.globalAlpha=.55;
  const S=Math.min(W,H)*.34*(1+.22*b);
  if(CORE==='speaker'){ for(let i=6;i>0;i--){ c.fillStyle=i%2?'#15151a':'#2a2a33'; c.beginPath(); c.arc(0,0,S*i/6*(1+.08*b*(i%2)),0,TAU); c.fill(); } c.strokeStyle=SC[1]; c.lineWidth=14*U; c.beginPath(); c.arc(0,0,S,0,TAU); c.stroke(); }
  else if(CORE==='rings'){ for(let i=0;i<8;i++){ const r=mod(t*.45+i/8,1); c.strokeStyle=SC[1+i%2]; c.lineWidth=(30*(1-r)+4)*U; c.globalAlpha=.6*(1-r); c.beginPath(); c.arc(0,0,r*Math.max(W,H)*.7,0,TAU); c.stroke(); } }
  else if(CORE==='cube'){ const ay=t*.9, ax=t*.6, P=[]; for(let i=0;i<8;i++){ let x=i&1?1:-1,y=i&2?1:-1,z=i&4?1:-1; [x,z]=[x*Math.cos(ay)-z*Math.sin(ay),x*Math.sin(ay)+z*Math.cos(ay)]; [y,z]=[y*Math.cos(ax)-z*Math.sin(ax),y*Math.sin(ax)+z*Math.cos(ax)]; const f=2.8/(2.8+z*.6); P.push([x*S*f*.8,y*S*f*.8]); } [[0,1],[1,3],[3,2],[2,0],[4,5],[5,7],[7,6],[6,4],[0,4],[1,5],[2,6],[3,7]].forEach(([i,j],n)=>stroke(c,[P[i],P[j]],(10+10*b)*U,SC[1+n%2])); }
  else { c.rotate(t*.35); for(let i=0;i<20;i++){ c.rotate(TAU/20); c.fillStyle=SC[1+i%2]; c.globalAlpha=.2+.25*b; c.beginPath(); c.moveTo(0,0); c.lineTo(Math.max(W,H),-50*U); c.lineTo(Math.max(W,H),50*U); c.fill(); } }
  c.restore();
  if(FLOOR==='grid'){ c.strokeStyle=SC[1]; c.lineWidth=3*U; c.globalAlpha=.4; const hz=H*.72; for(let i=0;i<12;i++){ const y=hz+mod(i/12+t*.5,1)**2*(H-hz); c.beginPath(); c.moveTo(-40,y); c.lineTo(W+40,y); c.stroke(); } for(let i=-10;i<=10;i++){ c.beginPath(); c.moveTo(W/2+i*40*U,hz); c.lineTo(W/2+i*260*U,H+40); c.stroke(); } c.globalAlpha=1; }
  else if(FLOOR==='bars'){ for(let i=0;i<24;i++){ const h=H*.16*(.1+a*Math.abs(Math.sin(t*(6+3*R(i))+i))+b*.4); c.fillStyle=SC[1+i%2]; c.globalAlpha=.6; c.fillRect(i*W/24+3,H-h,W/24-6,h+30); } c.globalAlpha=1; }
  else if(FLOOR==='tiles'){ for(let i=0;i<8;i++) for(let j=0;j<3;j++){ c.fillStyle=SC[1+(i+j)%2]; c.globalAlpha=.12+.5*(R(i*9+j+Math.floor(t*4))>.6?1:0); c.fillRect(i*W/8+4,H*.82+j*H*.06+4,W/8-8,H*.06-8); } c.globalAlpha=1; }
  dim(c,.25);
  const word=(w,on)=>on>.3?SC[1]:'#ffffff';
  if(age>=0&&age<.14){ c.save(); c.globalAlpha=.45; c.translate(24*U*(1-age/.14),0); lines(c,LAY,t,W/2,H*(.5+POSY),FONT,SC[2],{impact:false,plain:true,edge:null,from:4}); c.restore(); }
  lines(c,LAY,t,W/2,H*(.5+POSY),FONT,word,{from:4,spark:SC[2],glow:SC[1]});
  if(age>=0&&age<.1){ c.fillStyle=`rgba(255,255,255,${.22*(1-age/.1)})`; c.fillRect(-60,-60,W+120,H+120); }
  const gp=gapAt(t);
  if(gp){ c.globalAlpha=gp.k; const pts=gapPath(t,gp,W/2,H*.5,W*.25,H*.5).map((q,i)=>[q[0]+Math.sin(i*2.3+t*30)*16*U*(1+b),q[1]+Math.cos(i*3.1+t*27)*16*U]);
    stroke(c,pts,30*U,SC[1]+'55'); stroke(c,pts,9*U,SC[1]); stroke(c,pts,3*U,'#ffffff');
    if(pts.length){ const [x,y]=pts[pts.length-1]; c.strokeStyle=SC[2]; c.lineWidth=6*U; for(let i=0;i<9;i++){ const an=i/9*TAU+t*5; c.beginPath(); c.moveTo(x,y); c.lineTo(x+Math.cos(an)*90*U*R(i+Math.floor(t*20)),y+Math.sin(an)*90*U); c.stroke(); } } }
};
""")
