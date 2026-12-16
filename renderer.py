"""
renderer.py (v2) - lyric lines + style dict -> silent .mp4

Motion is now computed per frame from time t in JavaScript (no frozen
animations): entrance + continuous idle motion + glow + exit + animated
background + per-word karaoke effects. Playwright sets t, screenshots,
ffmpeg stitches the frames. Deterministic: same t -> same frame.

Requires: playwright (+ chromium), ffmpeg on PATH.
"""

import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import styles

PAGE = r"""<!DOCTYPE html>
<html><head><meta charset="utf-8">
<style>
__FONTFACE__
*{margin:0;padding:0;box-sizing:border-box}
html,body{width:__W__px;height:__H__px;overflow:hidden;background:#000}
#bg{position:absolute;inset:0}
#fx{position:absolute;inset:0;overflow:hidden}
#flash{position:absolute;inset:0;background:__ACCENT__;opacity:0;mix-blend-mode:screen}
#vig{position:absolute;inset:0;background:radial-gradient(ellipse at center,transparent 55%,rgba(0,0,0,.55) 100%)}
#stage{position:absolute;inset:0}
.orb{position:absolute;border-radius:50%;filter:blur(90px);opacity:.38}
.pt{position:absolute;border-radius:50%}
.line{position:absolute;left:6%;width:88%;top:50%;text-align:center;font-weight:800;
  line-height:1.25;color:__TEXT__;font-family:__FONT__;
  text-shadow:0 4px 24px rgba(0,0,0,.5);display:none;will-change:transform,filter}
.line.bar{background:rgba(255,255,255,.08);border-radius:28px;padding:28px 20px}
.word{display:inline-block;margin:0 .14em}
#ghost{position:absolute;left:-15%;width:130%;top:50%;text-align:center;font-weight:900;line-height:.95;
  color:transparent;-webkit-text-stroke:3px __ACCENT__;opacity:0;font-family:__FONT__;display:none}
</style></head>
<body>
<div id="bg"></div><div id="fx"></div><div id="flash"></div><div id="vig"></div><div id="ghost"></div><div id="stage"></div>
<script>
const C = __CFG__;
const S = C.style, P = S.palette, L = C.lines, W = C.w, H = C.h;
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const eOut=p=>1-Math.pow(1-p,3);
const eIn=p=>p*p*p;
const eBack=p=>{const c1=1.70158,c3=c1+1;return 1+c3*Math.pow(p-1,3)+c1*Math.pow(p-1,2);};
const eElastic=p=>p<=0?0:p>=1?1:Math.pow(2,-10*p)*Math.sin((p*10-0.75)*(2*Math.PI)/3)+1;
const eBounce=p=>{const n=7.5625,d=2.75;if(p<1/d)return n*p*p;if(p<2/d){p-=1.5/d;return n*p*p+.75;}
  if(p<2.5/d){p-=2.25/d;return n*p*p+.9375;}p-=2.625/d;return n*p*p+.984375;};
const rnd=i=>{const x=Math.sin(i*12.9898+78.233)*43758.5453;return x-Math.floor(x);};
const TAU=Math.PI*2;

/* ---------- background ---------- */
const bg=document.getElementById('bg'), fx=document.getElementById('fx');
const flashEl=document.getElementById('flash');
const orbs=[], pts=[];
(function bgSetup(){
  const t=S.background;
  if(t==='floating-orbs'||t==='aurora'){
    const n=t==='aurora'?3:5;
    for(let i=0;i<n;i++){
      const d=document.createElement('div'); d.className='orb';
      d.style.background=(i%2===0)?P.accent:P.bg2;
      if(t==='aurora'){d.style.width='1500px';d.style.height='380px';d.style.borderRadius='50%';d.style.opacity='.45';}
      else{const s=520+110*i;d.style.width=s+'px';d.style.height=s+'px';}
      fx.appendChild(d); orbs.push(d);
    }
  }
  if(t==='soft-particles'){
    for(let i=0;i<26;i++){
      const d=document.createElement('div'); d.className='pt';
      const s=4+10*rnd(i+1); d.style.width=s+'px'; d.style.height=s+'px';
      d.style.background=P.accent; d.style.boxShadow='0 0 12px '+P.accent;
      fx.appendChild(d); pts.push(d);
    }
  }
})();
function bgUpdate(t){
  const ang=160+30*Math.sin(t*0.25), t2=(t*20)%48;
  if(S.background==='radial-glow'){
    const cx=50+15*Math.sin(t*.4), cy=30+10*Math.cos(t*.3), r=65+10*Math.sin(t*.8);
    bg.style.background=`radial-gradient(circle at ${cx}% ${cy}%, ${P.bg2} 0%, ${P.bg1} ${r}%)`;
  } else if(S.background==='subtle-grid'){
    bg.style.background=`repeating-linear-gradient(0deg,rgba(255,255,255,.05) 0 1px,transparent 1px 48px),`+
      `repeating-linear-gradient(90deg,rgba(255,255,255,.05) 0 1px,transparent 1px 48px),`+
      `linear-gradient(${ang}deg,${P.bg1},${P.bg2})`;
    bg.style.backgroundPosition=`0 ${t2}px, ${t2}px 0, 0 0`;
  } else {
    bg.style.background=`linear-gradient(${ang}deg,${P.bg1},${P.bg2})`;
  }
  orbs.forEach((d,i)=>{
    const x=50+38*Math.sin(t*(.15+.07*i)+i*2), y=50+38*Math.cos(t*(.12+.05*i)+i*1.3);
    const rot=S.background==='aurora'?(t*8+i*60):0;
    d.style.left=x+'%'; d.style.top=y+'%';
    d.style.transform=`translate(-50%,-50%) rotate(${rot}deg)`;
  });
  pts.forEach((d,i)=>{
    const x=rnd(i)*100+3*Math.sin(t+i);
    const y=100-((t*(3+6*rnd(i+50))+rnd(i+9)*110)%110);
    d.style.left=x+'%'; d.style.top=y+'%'; d.style.opacity=.15+.35*rnd(i+3);
  });
}

/* ---------- build lines ---------- */
const stage=document.getElementById('stage');
const objs=L.map((l,i)=>{
  const el=document.createElement('div'); el.className='line'+(S.layout==='karaoke-bar'?' bar':'');
  let size=S.size*clamp(30/Math.max(l.text.length,1),.68,1);
  el.style.fontSize=size+'px';
  if(S.path!=='static'){el.style.left='12%';el.style.width='76%';}
  if(S.caps) el.style.textTransform='uppercase';
  let spans=null;
  if(l.words&&l.words.length){
    spans=l.words.map(w=>{const s=document.createElement('span');s.className='word';s.textContent=w.t;el.appendChild(s);return s;});
  } else el.textContent=l.text;
  let echo=null;
  if(S.echo){
    echo=[0,1].map(()=>{const c=el.cloneNode(true);
      c.style.color=P.accent; c.querySelectorAll('.word').forEach(s=>s.style.color=P.accent);
      stage.appendChild(c); return c;});
  }
  stage.appendChild(el);
  return {i,el,size,start:l.start,end:l.end,words:l.words,spans,echo};
});

const ENT_DUR={'pop-zoom':.45,'slide-up':.4,'typewriter':.55,'glitch-in':.4,'flip-3d':.5,'bounce-drop':.7,
  'slide-side':.4,'blur-focus':.45,'spin-in':.5,'elastic-zoom':.8,'letter-spread':.6};

const AX=W*.2, AY=H*.2;
function anchor(i,k){return [(rnd(i*3.1+k)-.5)*2*AX*1.3,(rnd(i*5.7+k+9)-.5)*2*AY*1.6];}
function pathPos(o,q){
  const s=o.i%2?-1:1, e=q<.5?2*q*q:1-Math.pow(-2*q+2,2)/2, ph=o.i*1.3;
  switch(S.path){
    case 'drift-lr': return [s*(-AX+2*AX*e),(rnd(o.i)-.5)*AY*1.2];
    case 'drift-diag': return [s*(-AX+2*AX*e),s*(-AY+2*AY*e)];
    case 'orbit': {const a=ph+q*Math.PI*1.4; return [AX*1.1*Math.cos(a),AY*.9*Math.sin(a)];}
    case 'scatter-travel': {const a=anchor(o.i,0),b=anchor(o.i,1); return [a[0]+(b[0]-a[0])*e,a[1]+(b[1]-a[1])*e];}
    case 'zigzag': return [AX*Math.sin(q*TAU*1.5+ph),-AY+2*AY*e];
    case 'rise': return [(rnd(o.i)-.5)*AX,AY-2*AY*e];
    default: return [0,0];
  }
}
function paint(el,st,baseY,opMul){
  el.style.display='block';
  el.style.top=`calc(50% + ${baseY}px)`;
  el.style.opacity=clamp(st.op)*opMul;
  el.style.transform=`translateY(-50%) translate(${st.tx}px,${st.ty}px) perspective(900px) `+
    `rotateX(${st.rx}deg) rotate(${st.rot}deg) scale(${st.sc})`;
  const f=[]; if(st.blur>.1) f.push(`blur(${st.blur}px)`);
  if(st.g>.5) f.push(`drop-shadow(0 0 ${st.g}px ${P.accent})`);
  el.style.filter=f.length?f.join(' '):'none';
  el.style.clipPath=st.clip>0?`inset(0 ${st.clip*100}% 0 0)`:'none';
  el.style.letterSpacing=st.ls+'px';
}

function stateFor(o,t){
  const u=t-o.start, dur=Math.max(o.end-o.start,.1);
  const st={tx:0,ty:0,sc:1,rot:0,rx:0,blur:0,op:1,clip:0,ls:0};
  const ed=Math.min(ENT_DUR[S.entrance]||.45,dur*.5);
  const p=clamp(u/ed), e=eOut(p);
  switch(S.entrance){
    case 'pop-zoom': st.sc=.3+.7*eBack(p); st.op=Math.min(1,p*3); break;
    case 'slide-up': st.ty=(1-e)*70; st.op=e; break;
    case 'typewriter': st.clip=1-p; break;
    case 'glitch-in': st.tx=(1-p)*Math.sin(p*45)*26; st.op=(Math.floor(p*14)%2?.55:1)*Math.min(1,p*4);
      break;
    case 'flip-3d': st.rx=(1-e)*90; st.op=Math.min(1,p*3); break;
    case 'bounce-drop': st.ty=-(1-eBounce(p))*320; st.op=Math.min(1,p*5); break;
    case 'slide-side': st.tx=(1-e)*(o.i%2?170:-170); st.op=e; break;
    case 'blur-focus': st.blur=(1-e)*18; st.op=e; break;
    case 'spin-in': st.rot=(1-eBack(p))*-28; st.sc=.5+.5*eBack(p); st.op=Math.min(1,p*3); break;
    case 'elastic-zoom': st.sc=eElastic(p); st.op=Math.min(1,p*6); break;
    case 'letter-spread': st.ls=(1-e)*34; st.op=e; break;
  }
  /* idle motion: continuous, never frozen */
  const ph=o.i*1.7, k=e;
  const fl=()=>{st.ty+=14*Math.sin(TAU*.45*u+ph)*k;};
  const br=a=>{st.sc*=1+a*Math.sin(TAU*.6*u+ph)*k;};
  const gr=a=>{st.sc*=1+a*clamp(u/dur)*k;};
  switch(S.idle){
    case 'float': fl(); break;
    case 'breathe': br(.045); break;
    case 'grow': gr(.12); break;
    case 'sway': st.rot+=2*Math.sin(TAU*.33*u+ph)*k; st.tx+=10*Math.sin(TAU*.27*u+ph)*k; break;
    default: fl(); br(.03); gr(.06); st.rot+=1*Math.sin(TAU*.3*u+ph)*k;
  }
  const pp=pathPos(o,clamp(u/dur)); st.tx+=pp[0]; st.ty+=pp[1];
  /* exit */
  const xd=Math.min(.3,dur*.35), x=clamp((t-(o.end-xd))/xd);
  if(x>0){
    const xi=eIn(x);
    switch(S.exit){
      case 'slide-up-out': st.ty-=xi*90; break;
      case 'zoom-out': st.sc*=1+xi*.6; break;
      case 'blur-out': st.blur+=xi*18; break;
      case 'drop-out': st.ty+=xi*230; break;
      case 'shrink-spin': st.sc*=1-xi*.7; st.rot+=xi*22; break;
    }
    st.op*=1-xi;
  }
  /* glow strength (px) */
  let g=0;
  switch(S.glow){
    case 'pulse': g=12+16*(.5+.5*Math.sin(TAU*.8*u+ph)); break;
    case 'strong': g=30; break;
    case 'flicker': g=20+12*Math.sin(u*17)*Math.sin(u*5.3); break;
    default: g=10;
  }
  st.g=Math.max(0,g)*(x>0?1-x:1);
  return st;
}

function applyWords(o,t,active){
  if(!o.spans) return;
  let ai=-1;
  if(active) for(let j=0;j<o.words.length;j++) if(t>=o.words[j].s) ai=j;
  const fx=S.wordfx;
  o.spans.forEach((sp,j)=>{
    const w=o.words[j];
    sp.style.color=P.text; sp.style.opacity=1; sp.style.transform='none'; sp.style.textShadow='';
    if(!active) return;
    if(t<w.s){ sp.style.opacity=.35; return; }
    if(j===ai){
      const pop=eBack(clamp((t-w.s)/.2));
      sp.style.color=P.accent;
      sp.style.textShadow=`0 0 18px ${P.accent}, 0 0 44px ${P.accent}`;
      if(fx==='lift') sp.style.transform=`translateY(${-14*pop}px) scale(${1+.1*pop})`;
      else if(fx==='pop-glow') sp.style.transform=`scale(${1+.22*pop})`;
    } else {
      if(fx==='color-fill') sp.style.color=P.accent;
      if(fx==='pop-glow' && j===ai-1){
        const s=clamp((t-o.words[ai].s)/.2);
        sp.style.transform=`scale(${1+.22*(1-s)})`;
      }
    }
  });
}

const ghostEl=document.getElementById('ghost'), stg=document.getElementById('stage');
let ghostTxt='';
window.__setTime=function(t){
  bgUpdate(t);
  let cur=-1;
  for(const o of objs) if(t>=o.start&&t<o.end) cur=o.i;
  let ref=cur;
  if(cur<0) ref=(t<L[0].start)?-1:L.length-1;
  if(S.flash){
    const c=cur>=0?objs[cur]:null;
    flashEl.style.opacity=c?Math.min(.22,.22*Math.exp(-(t-c.start)*6)):0;
  }
  /* camera */
  let cz=1,cx=0,cy=0,cr=0;
  switch(S.camera){
    case 'zoom': cz=1+.06*Math.sin(t*.5); break;
    case 'pan': cx=45*Math.sin(t*.3); cy=30*Math.cos(t*.23); cz=1.04; break;
    case 'sway': cr=1.6*Math.sin(t*.28); cz=1.04; break;
    case 'combo': cz=1.03+.03*Math.sin(t*.5); cx=30*Math.sin(t*.3); cy=20*Math.cos(t*.23); cr=1*Math.sin(t*.28); break;
  }
  if((S.camera==='punch'||S.camera==='combo')&&cur>=0) cz+=.05*Math.exp(-(t-objs[cur].start)*7);
  stg.style.transform=`translate(${cx}px,${cy}px) rotate(${cr}deg) scale(${cz})`;
  fx.style.transform=`translate(${-cx*.5}px,${-cy*.5}px) scale(${1+(cz-1)*.5+.04})`;
  /* ghost backdrop text */
  if(S.ghost&&cur>=0){
    const o=objs[cur], q=clamp((t-o.start)/Math.max(o.end-o.start,.1));
    const txt=L[cur].text;
    if(txt!==ghostTxt){ghostTxt=txt; ghostEl.textContent=txt;
      ghostEl.style.fontSize=clamp(7000/Math.max(txt.length,1),80,240)+'px';
      if(S.caps) ghostEl.style.textTransform='uppercase';}
    ghostEl.style.display='block';
    ghostEl.style.transform=`translateY(-50%) translateX(${(q-.5)*-300}px) rotate(-8deg)`;
    ghostEl.style.opacity=.2*clamp(q*6)*(1-clamp((q-.9)*10));
  } else ghostEl.style.display='none';

  const baseY=S.layout==='bottom-third'?H*.25:0;
  const stacked=S.layout==='center-stacked-dim';
  for(const o of objs){
    const el=o.el;
    if(o.i===cur){
      const st=stateFor(o,t);
      paint(el,st,baseY,1);
      applyWords(o,t,true);
      if(o.echo) o.echo.forEach((ec,k)=>{
        const tt=t-.09*(k+1);
        if(tt<o.start){ec.style.display='none';return;}
        const s2=stateFor(o,tt); s2.g=0; s2.blur+=3*(k+1);
        paint(ec,s2,baseY,[.3,.15][k]);
      });
      continue;
    }
    if(o.echo) o.echo.forEach(ec=>ec.style.display='none');
    if(stacked&&(o.i===ref-1||o.i===ref+1||(ref===-1&&o.i===0))){
      const dir=(o.i<ref)?-1:1;
      el.style.display='block';
      el.style.top=`calc(50% + ${dir*o.size*2.1}px)`;
      el.style.opacity=.25;
      el.style.transform='translateY(-50%) scale(.8)';
      el.style.filter='none'; el.style.clipPath='none'; el.style.letterSpacing='0px';
      applyWords(o,t,false);
    } else el.style.display='none';
  }
};
window.__setTime(0);
</script></body></html>
"""


def _build_html(lines, style, width, height):
    style = styles.normalize(style)
    font = style["font"]
    fontface = ""
    if font.startswith("file:"):
        path = os.path.abspath(os.path.join(styles.FONT_DIR, font[5:]))
        fontface = (f"@font-face{{font-family:'LVFont';src:url('file://{path}');"
                    f"font-weight:100 900;}}")
        font = "'LVFont', sans-serif"

    cfg = {
        "lines": [
            {
                "start": l.start, "end": l.end, "text": l.text,
                "words": ([{"s": w[0], "t": w[1]} for w in l.words] if l.words else None),
            }
            for l in lines
        ],
        "style": style, "w": width, "h": height,
    }
    cfg_json = json.dumps(cfg).replace("</", "<\\/")
    palette = style["palette"]
    return (PAGE.replace("__FONTFACE__", fontface)
            .replace("__W__", str(width)).replace("__H__", str(height))
            .replace("__ACCENT__", palette["accent"]).replace("__TEXT__", palette["text"])
            .replace("__FONT__", font).replace("__CFG__", cfg_json))


def render_video(lines, style, output_path, width=1920, height=1080, fps=30,
                 total_duration=None, keep_frames=False, watch=False, watch_every=3,
                 progress_callback=None, control=None, workers=1):
    """
    Renders the lyric video to output_path (silent .mp4) with a live progress bar.
    watch=True also opens a visible (scaled-down) Chromium window that mirrors the
    animation while frames are captured (updates every `watch_every` frames).
    """
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        raise RuntimeError(
            "Playwright isn't installed. Run:\n"
            "  pip install playwright\n"
            "  playwright install chromium"
        )
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg not found on PATH. Install it first.")
    workers = int(workers)
    if not 1 <= workers <= 10:
        raise ValueError("Chromium workers must be between 1 and 10.")

    import progress
    prog = progress.Progress(callback=progress_callback)

    if total_duration is None:
        total_duration = lines[-1].end if lines else 5.0

    prog.stage("Planning scenes")
    style = styles.normalize(style)
    if style.get("edit"):
        import engine
        html, eng_total = engine.build_html(lines, style, width, height)
        total_duration = max(total_duration, eng_total)
    else:
        html = _build_html(lines, style, width, height)

    cache_key = hashlib.sha256(
        f"{width}x{height}|{fps}|{total_duration:.6f}\n{html}".encode("utf-8")
    ).hexdigest()[:20]
    output_stem = os.path.splitext(os.path.basename(output_path))[0]
    safe_stem = re.sub(r"[^A-Za-z0-9_-]+", "_", output_stem).strip("_") or "render"
    cache_root = os.path.join(tempfile.gettempdir(), "lrcvid_render_cache")
    os.makedirs(cache_root, exist_ok=True)
    tmp_dir = os.path.join(cache_root, f"{safe_stem}_{cache_key}")
    os.makedirs(tmp_dir, exist_ok=True)
    html_path = os.path.join(tmp_dir, "page.html")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)

    n_frames = int(total_duration * fps) + 1
    # Adopt an older interrupted render's /tmp frames when its saved HTML is
    # identical to this project. New renders use the stable hashed cache above.
    if not any(os.path.isfile(os.path.join(tmp_dir, f"frame_{i:06d}.jpg"))
               for i in range(n_frames)):
        old_dirs = sorted(glob.glob(os.path.join(tempfile.gettempdir(), "lrcvid_frames_*")),
                          key=lambda p: os.path.getmtime(p), reverse=True)
        for old_dir in old_dirs:
            old_html = os.path.join(old_dir, "page.html")
            try:
                if Path(old_html).read_text(encoding="utf-8") != html:
                    continue
            except (OSError, UnicodeError):
                continue
            for i in range(n_frames):
                old_frame = os.path.join(old_dir, f"frame_{i:06d}.jpg")
                new_frame = os.path.join(tmp_dir, f"frame_{i:06d}.jpg")
                if os.path.isfile(old_frame) and os.path.getsize(old_frame) > 0 and not os.path.exists(new_frame):
                    shutil.copy2(old_frame, new_frame)
            print(f"  Recovered matching frames from interrupted render: {old_dir}", flush=True)
            break

    cached_count = sum(
        1 for i in range(n_frames)
        if os.path.isfile(os.path.join(tmp_dir, f"frame_{i:06d}.jpg"))
        and os.path.getsize(os.path.join(tmp_dir, f"frame_{i:06d}.jpg")) > 0
    )
    print(f"  Frame cache: {cached_count}/{n_frames} ready at {tmp_dir}", flush=True)

    proc = None
    succeeded = False
    try:
        if cached_count == n_frames and not watch:
            prog.stage("Reusing cached frames", n_frames)
            for i in range(n_frames):
                if control:
                    control.checkpoint()
                prog.update(i + 1, f"cached frame {i + 1}/{n_frames}")
        else:
            active_workers = min(workers, n_frames)
            prog.stage(f"Starting {active_workers} Chromium workers"
                       f"{' + watch window' if watch else ''} "
                       f"({n_frames} frames, {total_duration:.1f}s at {fps}fps)")
            prog.stage(f"Rendering frames ({cached_count}/{n_frames} cached, "
                       f"{active_workers} workers)", n_frames)
            progress_lock = threading.Lock()
            stop_event = threading.Event()
            rendered = [0]

            def render_worker(worker_index):
                with sync_playwright() as p:
                    browser = p.chromium.launch()
                    pbrowser = pv = None
                    try:
                        page = browser.new_page(viewport={"width": width, "height": height})
                        page.goto(f"file://{html_path}")
                        page.evaluate("document.fonts.ready")
                        page.evaluate("Promise.all(window.__fontPromises || [])")
                        page.evaluate("window.__ready = true")
                        page.wait_for_timeout(150)

                        if watch and worker_index == 0:
                            try:
                                scale = min(1.0, 860 / height, 1300 / width)
                                pw_, ph_ = int(width * scale), int(height * scale)
                                pbrowser = p.chromium.launch(headless=False, args=[
                                    f"--window-size={pw_ + 16},{ph_ + 110}",
                                    "--window-position=40,20"])
                                pv = pbrowser.new_page(viewport={"width": pw_, "height": ph_})
                                pv.goto(f"file://{html_path}")
                                pv.evaluate("document.fonts.ready")
                                pv.evaluate("Promise.all(window.__fontPromises || [])")
                                pv.evaluate("window.__ready = true")
                                pv.evaluate(f"document.documentElement.style.zoom = {scale}")
                            except Exception as e:
                                print(f"  (couldn't open the watch window: {e}) - continuing without it")
                                if pbrowser is not None:
                                    pbrowser.close()
                                pbrowser = pv = None

                        for i in range(worker_index, n_frames, active_workers):
                            if stop_event.is_set():
                                break
                            if control:
                                control.checkpoint()
                            t = i / fps
                            frame_path = os.path.join(tmp_dir, f"frame_{i:06d}.jpg")
                            if not (os.path.isfile(frame_path) and os.path.getsize(frame_path) > 0):
                                page.evaluate(f"window.__setTime({t})")
                                frame_bytes = page.screenshot(type="jpeg", quality=95)
                                partial_frame = frame_path + ".partial"
                                with open(partial_frame, "wb") as frame_file:
                                    frame_file.write(frame_bytes)
                                os.replace(partial_frame, frame_path)
                            if pv is not None and i % max(1, watch_every * active_workers) == 0:
                                try:
                                    pv.evaluate(f"window.__setTime({t})")
                                except Exception:  # watch window was closed; continue rendering
                                    pv = None
                            with progress_lock:
                                rendered[0] += 1
                                prog.update(rendered[0], f"t={t:5.1f}s")
                    finally:
                        if pbrowser is not None:
                            pbrowser.close()
                        browser.close()

            with ThreadPoolExecutor(max_workers=active_workers,
                                    thread_name_prefix="lrcvid-chromium") as pool:
                futures = [pool.submit(render_worker, i) for i in range(active_workers)]
                try:
                    for future in as_completed(futures):
                        future.result()
                except Exception:
                    stop_event.set()
                    for future in futures:
                        future.cancel()
                    raise

        os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
        partial_output = output_path + ".partial.mp4"
        cmd = ["ffmpeg", "-y", "-loglevel", "error", "-nostats", "-progress", "pipe:1",
               "-framerate", str(fps), "-i", os.path.join(tmp_dir, "frame_%06d.jpg"),
               "-c:v", "libx264", "-preset", "fast", "-crf", "20",
               "-pix_fmt", "yuv420p", "-an", partial_output]
        prog.stage("Encoding video", n_frames)
        proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        for line in proc.stdout:
            if control:
                control.checkpoint()
            if line.startswith("frame="):
                try:
                    prog.update(int(line.split("=")[1]))
                except ValueError:
                    pass
        err = proc.stderr.read()
        if proc.wait() != 0:
            raise RuntimeError(f"ffmpeg failed:\n{err}")
        proc = None
        if control:
            control.checkpoint()
        os.replace(partial_output, output_path)
        prog.update(n_frames)

        if keep_frames:
            print(f"\n  Frames kept at: {tmp_dir}")
        prog.finish(f"Done -> {output_path}")
        succeeded = True
        if not keep_frames:
            shutil.rmtree(tmp_dir, ignore_errors=True)
        return output_path
    finally:
        if proc is not None and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        if not succeeded:
            print(f"  Render interrupted; cached frames retained at {tmp_dir}", flush=True)
            for partial_frame in glob.glob(os.path.join(tmp_dir, "*.partial")):
                try:
                    os.remove(partial_frame)
                except OSError:
                    pass
            try:
                os.remove(output_path + ".partial.mp4")
            except FileNotFoundError:
                pass
