# GPU scene

Source for the scroll-driven GPU build on the home page. It is an original illustration, not a model of a real product.

```bash
pip install bpy numpy pillow
python textures.py                      # writes the texture PNGs into this folder
python scene.py 0,0.5,1 1440 12 out     # times from 0 to 1, width, samples, output folder
```

The site uses 73 frames, at times `i/72`, saved as `rig/l/00.avif` to `72.avif` (1440 px) and `rig/s/` (960 px). `rig.js` draws them.
