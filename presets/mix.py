"""
mix - several presets in ONE video.

How it works
  * "sections" mode: the song's sections each use a different preset (its own palette, fonts, word
    arrivals, pen lines, backgrounds, size) and the background cross-fades at every section change.
    Sections with the same lyrics (a repeated chorus) always get the same preset.
  * "layers" mode: one preset drives words/colours/fonts, while the backgrounds of 2-3 presets are
    drawn on top of each other.
Only presets that bring their own drawing code (the ones with a "js" entry) can be mixed. The
older presets whose look lives inside engine.py (pen-trail, shatter, ink, neon, glitch, bounce,
orbit, wall, spotlight, love-letter, dream-petals, constellation, comic, paper-cutout) cannot.

Optional keys in the style dict (a GUI can set them):
    "mix":       ["lava-lamp", "film-burn"]   which presets to mix (default: random 2-4 from the seed)
    "mix_mode":  "sections" | "layers"     (default: random)
    "mix_count": 3                         how many presets when "mix" is not given
"""
import random
import zlib

CODE = "mix"


def _crc(s):
    return zlib.crc32(str(s).encode())


def components():
    """Codes of the presets that can be mixed."""
    from presets import PRESETS
    return [c for c, p in PRESETS.items() if p.get("js") and "arr" in p and c != CODE and not p.get("own_words")]


def list_components():
    """[(code, name, category)] for a GUI picker."""
    from presets import PRESETS
    return [(c, PRESETS[c].get("name", c), PRESETS[c].get("category", "")) for c in components()]


def setup(seed, style):
    """Everything the engine needs to build a mixed video (called from engine.build_plan)."""
    from presets import PRESETS
    import styles as _styles
    pool = components()
    rng = random.Random(seed * 911 + 17)
    wanted = [c for c in (style.get("mix") or []) if c in pool]
    n = int(style.get("mix_count") or rng.choice([2, 3, 3, 4]))
    comps = wanted or rng.sample(pool, min(max(n, 2), len(pool)))
    mode = style.get("mix_mode")
    if mode not in ("sections", "layers"):
        mode = rng.choice(["sections", "sections", "layers"])
    layers = comps[:min(3, len(comps))] if mode == "layers" else []

    pals, size = {}, {}
    for c in comps:
        p = PRESETS[c]
        r = random.Random(seed * 131 + _crc(c))
        if p.get("palette_fn"):
            pals[c] = [p["palette_fn"](r) for _ in range(3)]
        elif p.get("palettes"):
            pals[c] = r.sample(p["palettes"], min(3, len(p["palettes"])))
        else:
            pals[c] = r.sample(_styles.PALETTES, 3)
        s = p.get("size", 1.0)
        size[c] = random.Random(seed * 3571 + _crc(c)).uniform(*s) if isinstance(s, (tuple, list)) else s

    state = {"by_key": {}, "prev": None}
    ar = random.Random(seed * 977 + 3)

    def assign(key, si):
        if mode == "layers":
            return comps[0]
        if key in state["by_key"]:                       # repeated chorus -> same preset
            comp = state["by_key"][key]
        else:
            options = [c for c in comps if c != state["prev"]] or comps
            comp = ar.choice(options)
            state["by_key"][key] = comp
        state["prev"] = comp
        return comp

    alpha = round(random.Random(seed * 53 + 1).uniform(.5, .7), 2)
    return {"comps": comps, "assign": assign, "pals": pals, "size": size,
            "plan": {"comps": comps, "mode": mode, "layers": layers, "alpha": alpha}}


_DISPATCH = r"""
const MIX=D.mix;
const mixSec=t=>{let n=0; for(let i=0;i<SE.length;i++) if(SE[i].start<=t) n=i; return n;};
const compOf=si=>(SE[si]&&SE[si].comp)||MIX.comps[0];
const hk=code=>CMP[code]||{};
const safe=(f,...a)=>{ if(!f) return; try{ f(...a); }catch(e){ if(!window.__mixErr){window.__mixErr=1; console.error('mix component error:',e);} } };
const OFFS=[];
const getOff=i=>{ if(!OFFS[i]){ const c=document.createElement('canvas'); c.width=W; c.height=H; OFFS[i]={c:c,x:c.getContext('2d')}; } OFFS[i].x.clearRect(0,0,W,H); return OFFS[i]; };
HOOKS.background=(ctx,t,pal)=>{
  const si=mixSec(t);
  if(MIX.mode==='layers'){
    MIX.layers.forEach((code,i)=>{
      if(i===0) safe(hk(code).background,ctx,t,pal);
      else { const o=getOff(0); safe(hk(code).background,o.x,t,pal); ctx.save(); ctx.globalAlpha=MIX.alpha; ctx.drawImage(o.c,0,0); ctx.restore(); }
    });
    return;
  }
  const code=compOf(si), FADE=.9, ts=t-SE[si].start;
  if(si>0&&ts<FADE&&compOf(si-1)!==code){
    safe(hk(compOf(si-1)).background,ctx,t,SE[si-1].pal);
    const o=getOff(0); safe(hk(code).background,o.x,t,pal);
    ctx.save(); ctx.globalAlpha=clamp(ts/FADE); ctx.drawImage(o.c,0,0); ctx.restore();
  } else safe(hk(code).background,ctx,t,pal);
};
HOOKS.word=(st,k,t)=>safe(hk(compOf(k.sec)).word,st,k,t);
HOOKS.overWord=(ctx,k,t,pal)=>safe(hk(compOf(k.sec)).overWord,ctx,k,t,pal);
HOOKS.camera=(cam,t,cs)=>safe(hk(compOf(mixSec(t))).camera,cam,t,cs);
HOOKS.top=(c,t,pal,si)=>{
  if(MIX.mode==='layers') MIX.layers.forEach(code=>safe(hk(code).top,c,t,pal,si));
  else safe(hk(compOf(si)).top,c,t,pal,si);
};
"""


def build_js(plan):
    """Page JS for the mix: every chosen preset's code runs in its own scope with its own HOOKS and
    its own random stream; a dispatcher then routes each hook to the right preset."""
    from presets import PRESETS
    out = ["const CMP={};"]
    for i, code in enumerate(plan["mix"]["comps"]):
        body = PRESETS[code]["js"]
        out.append(
            "CMP[%r]=(function(__D){const D=Object.assign({},__D,{seed:(__D.seed*31+%d)%%99991});"
            "const HOOKS={};%s\nreturn HOOKS;})(D);" % (code, 7919 * (i + 1), body))
    out.append(_DISPATCH)
    return "\n".join(out)


PRESET = {
    "name": "mix", "code": CODE, "category": "mix", "order": 2000,
    "arr": lambda r: r.sample(["fade", "rise", "pop", "slide", "zoom", "blurin"], 3),   # fallbacks only
    "paths": ["curve", "wave", "fly"], "bgs": ["solid-gradient", "radial-glow"], "size": 1.0,
    "keep_colors": True,
    "js": build_js,      # called with the plan when the page is built
}
