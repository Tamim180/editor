PRESET = {
    "name": "static-void",
    "code": "static-void",
    "category": "dark",
    "order": 220,
    "palettes": [
        {"bg1": "#000000", "bg2": "#0b0b0d", "text": "#f2f2f2", "accent": "#8d99a6"},
        {"bg1": "#000000", "bg2": "#0a0d0b", "text": "#e9f0ea", "accent": "#6f8f7a"},
        {"bg1": "#000000", "bg2": "#0e0a12", "text": "#f0eaf5", "accent": "#9a7fb0"},
        {"bg1": "#000000", "bg2": "#120b0a", "text": "#f5ecea", "accent": "#b0766f"},
    ],
    "keep_colors": True,
    "arr": lambda r: r.sample(["flicker", "glitch", "wipe", "zoom", "letters"], 3),
    "paths": ["fly", "circuit", "zigzag", "straight"],
    "bgs": ["solid-gradient", "subtle-grid", "radial-glow"],
    "size": 1.1,
    "js": r"""
const V=i=>rnd((D.seed%9973)*1.37+i*17.31);
const pick=(a,i)=>a[Math.floor(V(i)*a.length)%a.length];
const between=(a,b,i)=>a+(b-a)*V(i);
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SV=(si,i)=>rnd((D.seed%9973)*1.37+SE[si].key*.77+i*31.7);
if(!MANUAL_FX){
  T.forEach(k=>{k.emph=false; k.ring=k.ring&&k.seed%4===0; k.underline=k.underline&&k.seed%3===0; if(k.seed%3) k.burstT=null;});
  SE.forEach((s,si)=>{
    const q=(a,i)=>a[Math.floor(SV(si,i)*a.length)%a.length];
    s.fx.trans=q(['none','none','zoom'],1); s.fx.cam.shake=0; s.fx.cam.tilt=q([0,0,-2,2],2);
    s.fx.overlay=q(['none','grain','light','scan'],3); s.fx.exit=q(['fade','blur','slide-down','slide-up','zoom-out'],4);
    s.fx.decor.shape=q(['none','none','dot','line','ring'],5); s.fx.decor.n=Math.min(s.fx.decor.n,14); s.fx.decor.alpha=.25;
    s.fx.burst=q(['spark','ring','petal','circle'],6); s.fx.text.skew=0;
  });
}

const noise=pick(['grain','bars','lines','blocks'],1), amount=between(.5,1.4,2), rate=between(5,13,3);
const split=pick([['rgba(180,0,30,.8)','rgba(0,110,140,.8)'],['rgba(120,0,160,.8)','rgba(0,130,60,.8)'],['rgba(170,90,0,.8)','rgba(20,40,170,.8)'],['rgba(140,140,140,.6)','rgba(150,0,0,.7)']],4);
const flick=between(.86,.97,5);
HOOKS.background=(ctx,t,pal)=>{
  const f=Math.floor(t*24), si=secAt(t), a=amount*(.6+.8*SV(si,9));
  ctx.save(); ctx.fillStyle=pal.accent;
  for(let i=0;i<(noise==='grain'?800:220)*a;i++){ctx.globalAlpha=.05+.2*rnd(i+f); ctx.fillRect(rnd(i*7+f*13)*W,rnd(i*11+f*7)*H,3,3);}
  if(noise==='bars'&&rnd(Math.floor(t*rate)+D.seed%97)>.65){ctx.globalAlpha=.14; ctx.fillRect(0,rnd(f)*H,W,4+60*a*rnd(f+1));}
  if(noise==='lines') for(let i=0;i<7*a;i++){const n=Math.floor(t*rate+i); ctx.globalAlpha=.1+.25*rnd(n+i); ctx.fillRect(rnd(n*3+i+D.seed%89)*W,0,1+3*rnd(n+7),H);}
  if(noise==='blocks'&&rnd(Math.floor(t*rate)+D.seed%97)>.5) for(let i=0;i<8*a;i++){const n=Math.floor(t*rate)*9+i;
    ctx.globalAlpha=.06+.14*rnd(n); ctx.fillRect(rnd(n+1)*W,rnd(n+2)*H,40+260*rnd(n+3),10+50*rnd(n+4));}
  ctx.restore();
};
HOOKS.word=(st,k,t)=>{
  const n=rnd(Math.floor(t*rate)+k.seed), o=n>.88?9:2;
  st.col=SE[k.sec].pal.text; st.shadow=`${o}px 0 ${split[0]}, ${-o}px 0 ${split[1]}`;
  if(n>flick) st.op*=.35;
};
""",
}
