"""Shared JS helpers for presets: seeded randomness + song-activity probes."""

JS = r"""
const V=i=>rnd((D.seed%9973)*1.37+i*17.31);
const pick=(a,i)=>a[Math.floor(V(i)*a.length)%a.length];
const between=(a,b,i)=>a+(b-a)*V(i);
const secAt=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const SV=(si,i)=>rnd((D.seed%9973)*1.37+SE[si].key*.77+i*31.7);
const pickS=(si,a,i)=>a[Math.floor(SV(si,i)*a.length)%a.length];
const curTok=t=>{let c=null; for(const k of T){ if(k.start<=t) c=k; else break; } return c;};
const activity=t=>{let a=0; for(const k of T){ if(k.start>t) break; if(t<=k.end) return 1; a=Math.max(a,Math.exp(-(t-k.end)*2.5)); } return a;};
const heldAt=t=>{for(const k of T){ if(k.start>t) break; if(k.held&&t<=k.end) return clamp((t-k.start)/Math.max(k.end-k.start,.1)); } return 0;};
const wrap=(v,m)=>((v%m)+m)%m;
const mixa=(a,b,f,al)=>{const A=hx(a),B=hx(b);return `rgba(${Math.round(A[0]+(B[0]-A[0])*f)},${Math.round(A[1]+(B[1]-A[1])*f)},${Math.round(A[2]+(B[2]-A[2])*f)},${al})`;};
"""
