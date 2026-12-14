"""Shared runtime hooks used by the edit-style renderer.

Preset-specific effects are implemented in each preset's own JS. These hooks
provide the shared extension points expected by the renderer while keeping
those preset effects in control of their own word, background, and camera work.
"""

JS = r"""
VAR.word=(state, token, t)=>state;
VAR.background=(context, t)=>{};
VAR.camera=(camera, t)=>camera;
"""
