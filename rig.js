/* Scroll-driven GPU build on the home page. No library.
   Frames load only when the section is near, decode off the main thread, and only
   the few around the current one stay in memory. Without JavaScript, with reduced
   motion or with data saving on, the page keeps the still picture and the text. */
(() => {
  const rig = document.querySelector('.rig');
  if (!rig || !window.createImageBitmap || !window.IntersectionObserver) return;
  const net = navigator.connection || {};
  const calm = matchMedia('(prefers-reduced-motion: reduce)');
  if (calm.matches || net.saveData || /2g/.test(net.effectiveType || '')) return;

  const LAST = 72, KEEP = 5;
  const small = Math.min(innerWidth, innerHeight) * Math.min(devicePixelRatio || 1, 2) < 1000 && innerWidth < 800;
  const src = i => `rig/${small ? 's' : 'l'}/${String(i).padStart(2, '0')}.avif`;
  const canvas = rig.querySelector('canvas'), ctx = canvas.getContext('2d', { alpha: false });
  const steps = [...rig.querySelectorAll('.rig-step')];
  const blobs = new Array(LAST + 1), maps = new Map(), busy = new Set();
  let cw = 0, ch = 0, shown = 0, target = 0, dir = 1, raf = 0, started = false, live = false;

  const ease = (a, b, t) => { t = Math.min(1, Math.max(0, (t - a) / (b - a))); return t * t * (3 - 2 * t); };

  async function decode(i) {
    if (!blobs[i] || maps.has(i) || busy.has(i)) return;
    busy.add(i);
    try { const m = await createImageBitmap(blobs[i]); maps.set(i, m); kick(); } catch (e) { blobs[i] = null; }
    busy.delete(i);
  }
  function tidy(at) {
    for (let k = 0; k <= KEEP; k++) for (const i of [at + k * dir, at - k * dir]) if (i >= 0 && i <= LAST && k <= (i === at + k * dir ? KEEP : 2)) decode(i);
    const hold = nearest(at); // on a slow connection the closest loaded frame can be far away: keep it on screen
    for (const [i, m] of maps) if (i !== hold && Math.abs(i - at) > KEEP + 3) { m.close(); maps.delete(i); }
  }
  function nearest(at) {
    let best = -1;
    for (const i of maps.keys()) if (best < 0 || Math.abs(i - at) < Math.abs(best - at)) best = i;
    return best;
  }
  function nearestBlob(at) {
    for (let d = 0; d <= LAST; d++) { if (blobs[at - d]) return at - d; if (blobs[at + d]) return at + d; }
    return -1;
  }
  function draw() {
    const at = Math.round(shown * LAST);
    tidy(at);
    if (!blobs[at]) { const b = nearestBlob(at); if (b >= 0) decode(b); }
    const i = nearest(at);
    if (i < 0) return;
    const m = maps.get(i), wide = cw > ch * 1.1;
    let h = wide ? ch * (1.02 + .16 * ease(.08, .25, shown) * (1 - ease(.74, .92, shown))) : cw * (1.06 - .3 * ease(.78, 1, shown));
    const w = h * 1.5;
    ctx.fillStyle = '#07080b'; ctx.fillRect(0, 0, cw, ch);
    const roomy = wide && cw > ch * 1.35;
    const x = roomy ? Math.max(cw - w, (cw - w) / 2 + cw * .1) : (cw - w) / 2, y = wide ? (ch - h) / 2 : ch * .02;
    ctx.drawImage(m, x, y, w, h);
    const fade = (x0, y0, x1, y1, rx, ry, rw, rh) => {
      const g = ctx.createLinearGradient(x0, y0, x1, y1);
      g.addColorStop(0, '#07080b'); g.addColorStop(1, 'rgba(7,8,11,0)');
      ctx.fillStyle = g; ctx.fillRect(rx, ry, rw, rh);
    };
    const s = Math.max(0, x), f = Math.min(cw * .16, w * .14);
    if (wide) { fade(s, 0, s + f, 0, s - 1, 0, f + 1, ch); const e = Math.min(cw, x + w); fade(e, 0, e - f, 0, e - f, 0, f + 1, ch); }
    if (wide) { const g = ctx.createLinearGradient(0, 0, cw * .5, 0); g.addColorStop(0, 'rgba(7,8,11,.94)'); g.addColorStop(.45, 'rgba(7,8,11,.72)'); g.addColorStop(1, 'rgba(7,8,11,0)'); ctx.fillStyle = g; ctx.fillRect(0, 0, cw * .5, ch); }
    const top = Math.max(0, y), bot = Math.min(ch, y + h), v = (bot - top) * .16;
    fade(0, top, 0, top + v * .7, 0, top - 1, cw, v * .7 + 1); fade(0, bot, 0, bot - v, 0, bot - v, cw, v + 1);
    if (!live) { live = true; rig.classList.add('drawn'); }
  }
  function captions() {
    for (const s of steps) s.classList.toggle('on', shown >= +s.dataset.from && shown < +s.dataset.to);
  }
  function tick() {
    raf = 0;
    const gap = target - shown;
    if (Math.abs(gap) > .0005) { dir = gap > 0 ? 1 : -1; shown += gap * .22; kick(); } else shown = target;
    draw(); captions();
  }
  function kick() { if (!raf) raf = requestAnimationFrame(tick); }
  function measure() {
    const r = rig.getBoundingClientRect(), run = r.height - canvas.parentElement.offsetHeight;
    const top = parseFloat(getComputedStyle(canvas.parentElement).top) || 0;
    target = Math.min(1, Math.max(0, (top - r.top) / run)); kick();
  }
  function size() {
    const b = canvas.getBoundingClientRect(), d = Math.min(devicePixelRatio || 1, small ? 2 : 1.5);
    const w = Math.round(b.width * d), h = Math.round(b.height * d);
    if (w !== cw || h !== ch) { cw = canvas.width = w; ch = canvas.height = h; }
    measure();
  }
  async function load() {
    if (started) return; started = true;
    const order = [];
    for (const st of [12, 6, 3, 1]) for (let i = 0; i <= LAST; i += st) if (!order.includes(i)) order.push(i);
    const worker = async () => {
      while (order.length) {
        const i = order.shift();
        try { const r = await fetch(src(i)); if (r.ok) { blobs[i] = await r.blob(); if (Math.abs(i - shown * LAST) < 12) kick(); } } catch (e) { /* the nearest loaded frame is shown */ }
      }
    };
    await Promise.all(Array.from({ length: 6 }, worker));
  }

  rig.classList.add('live');
  size(); captions();
  addEventListener('resize', size, { passive: true });
  let near = false;
  addEventListener('scroll', () => { if (near) measure(); }, { passive: true });
  new IntersectionObserver(e => { near = e[e.length - 1].isIntersecting; if (near) { load(); measure(); } }, { rootMargin: '80% 0px' }).observe(rig);
  calm.addEventListener('change', () => location.reload());
})();
