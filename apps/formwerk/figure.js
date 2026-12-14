/* Formwerk – animierte Übungsfigur.
   Welt-Koordinaten: x nach vorne, y nach oben, Boden bei y = 0.
   Winkel: 0 = nach oben, 90 = nach vorne (+x), 180 = nach unten, -90 = nach hinten. */
{
  const FW = (window.FW = window.FW || {});
  const L = { torso: 48, sh: 45, neck: 6, head: 10, ua: 28, fa: 27, th: 43, shin: 42, ft: 14 };
  const SW = 14; // halbe Schulterbreite (Frontansicht)
  const HW = 8;  // halbe Hüftbreite (Frontansicht)
  const R = Math.PI / 180;
  const dir = a => [Math.sin(a * R), Math.cos(a * R)];
  const add = (p, v, s = 1) => [p[0] + v[0] * s, p[1] + v[1] * s];
  const ease = t => 0.5 - 0.5 * Math.cos(Math.PI * t);

  // Zwei-Knochen-IK: Gelenk auf der Seite, in die der Hinweis zeigt
  function ik(a, t, l1, l2, hint) {
    const dx = t[0] - a[0], dy = t[1] - a[1];
    const d = Math.hypot(dx, dy) || 1e-6;
    const dd = Math.min(Math.max(d, Math.abs(l1 - l2) + 0.01), l1 + l2 - 0.01);
    const base = Math.atan2(dy, dx);
    const off = Math.acos(Math.max(-1, Math.min(1, (l1 * l1 + dd * dd - l2 * l2) / (2 * l1 * dd))));
    const j1 = [a[0] + l1 * Math.cos(base + off), a[1] + l1 * Math.sin(base + off)];
    const j2 = [a[0] + l1 * Math.cos(base - off), a[1] + l1 * Math.sin(base - off)];
    const m = [(a[0] + t[0]) / 2, (a[1] + t[1]) / 2];
    const s1 = (j1[0] - m[0]) * hint[0] + (j1[1] - m[1]) * hint[1];
    const s2 = (j2[0] - m[0]) * hint[0] + (j2[1] - m[1]) * hint[1];
    return [s1 >= s2 ? j1 : j2, [a[0] + dd * Math.cos(base), a[1] + dd * Math.sin(base)]];
  }

  // Schulter so auf die Linie Schulter–Knöchel legen, dass der Körper gerade ist
  FW.plank = (S, A) => {
    const d = Math.hypot(A[0] - S[0], A[1] - S[1]);
    return { hip: add(S, [(A[0] - S[0]) / d, (A[1] - S[1]) / d], L.sh), sh: S, fn: A, ff: A };
  };
  FW.L = L;

  // Schlüsselbilder auffüllen: jedes erbt die Werte des vorigen
  function fill(keys) {
    const out = [];
    let prev = {};
    for (const k of keys) {
      const c = Object.assign({}, prev, k);
      if (k.t !== undefined && k.sh === undefined) delete c.sh;
      if (k.sh !== undefined && k.t === undefined) delete c.t;
      out.push(c);
      prev = c;
    }
    return out;
  }

  const lerp = (a, b, u) => {
    if (typeof a === 'number' && typeof b === 'number') return a + (b - a) * u;
    if (Array.isArray(a) && Array.isArray(b)) return a.map((v, i) => v + (b[i] - v) * u);
    return u < 0.5 ? a : b;
  };

  function torsoAngle(k) {
    if (k.sh) return Math.atan2(k.sh[0] - k.hip[0], k.sh[1] - k.hip[1]) / R;
    return k.t || 0;
  }

  function sample(keys, p) {
    const n = keys.length;
    if (n === 1) return keys[0];
    let i = n - 1;
    for (let j = 0; j < n; j++) if (keys[j].at <= p) i = j;
    const a = keys[i], b = keys[(i + 1) % n];
    const t0 = a.at, t1 = i + 1 < n ? b.at : 1 + keys[0].at;
    const pp = p < t0 ? p + 1 : p;
    const u = ease(Math.max(0, Math.min(1, (pp - t0) / ((t1 - t0) || 1))));
    const k = {};
    const names = new Set([...Object.keys(a), ...Object.keys(b)]);
    for (const f of names) if (f !== 'at' && f !== 'sh' && f !== 't') k[f] = lerp(a[f] ?? b[f], b[f] ?? a[f], u);
    k.t = lerp(torsoAngle(a), torsoAngle(b), u);
    return k;
  }

  // Gelenkpositionen für ein Schlüsselbild
  function solve(k, front) {
    const hip = k.hip, t = k.t;
    const td = dir(t);
    const top = add(hip, td, L.torso);
    const sh = add(hip, td, L.sh);
    const head = add(top, dir(k.h ?? t), L.neck + L.head);
    const perp = [td[1], -td[0]];
    const back = [-td[1], td[0]];
    const sN = front ? add(sh, perp, -SW) : sh, sF = front ? add(sh, perp, SW) : sh;
    const hN = front ? add(hip, [1, 0], -HW) : hip, hF = front ? add(hip, [1, 0], HW) : hip;
    const eb = k.eb || [-1, 0], kb = k.kb || [1, 0];
    const [eN, wN] = ik(sN, k.hn, L.ua, L.fa, k.ebn || eb);
    const [eF, wF] = ik(sF, k.hf || k.hn, L.ua, L.fa, k.ebf || eb);
    const [kN, aN] = ik(hN, k.fn, L.th, L.shin, k.kbn || kb);
    const [kF, aF] = ik(hF, k.ff || k.fn, L.th, L.shin, k.kbf || kb);
    const tN = add(aN, dir(k.tn ?? 90), L.ft), tF = add(aF, dir(k.tf ?? k.tn ?? 90), L.ft);
    const ctrl = add([(hip[0] + top[0]) / 2, (hip[1] + top[1]) / 2], back, k.arch || 0);
    return { hip, top, sh, head, ctrl, sN, sF, hN, hF, eN, wN, eF, wF, kN, aN, kF, aF, tN, tF };
  }

  const NS = 'http://www.w3.org/2000/svg';
  const mk = (tag, attrs, parent) => {
    const e = document.createElementNS(NS, tag);
    for (const a in attrs) e.setAttribute(a, attrs[a]);
    if (parent) parent.appendChild(e);
    return e;
  };
  const f1 = v => Math.round(v * 10) / 10;
  const P = p => f1(p[0]) + ' ' + f1(-p[1]);
  const line = (a, b) => 'M' + P(a) + 'L' + P(b);
  const poly = (...ps) => 'M' + ps.map(P).join('L');

  // Begrenzungsrahmen über die ganze Bewegung
  function bounds(ex) {
    const keys = ex._keys;
    let x0 = 1e9, x1 = -1e9, y1 = -1e9;
    const front = ex.view === 'front';
    for (let i = 0; i < 40; i++) {
      const j = solve(sample(keys, i / 40), front);
      for (const n in j) {
        const p = j[n];
        x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y1 = Math.max(y1, p[1]);
      }
      y1 = Math.max(y1, j.head[1] + L.head);
    }
    for (const pr of ex.props || []) {
      if (pr.type === 'chair') { x0 = Math.min(x0, pr.x); x1 = Math.max(x1, pr.x + pr.w); y1 = Math.max(y1, pr.y + (pr.back || 0)); }
      if (pr.type === 'wall') { x0 = Math.min(x0, pr.x - 6); }
    }
    return { x0: x0 - 14, x1: x1 + 14, y0: -10, y1: y1 + 14 };
  }

  function prep(ex) {
    if (!ex._keys) ex._keys = fill(ex.keys);
    if (!ex._b) ex._b = bounds(ex);
    return ex;
  }

  // Figur in ein <svg> zeichnen; gibt ein Objekt mit set(p) zurück
  FW.figure = (svg, ex, aspect = 1.25) => {
    prep(ex);
    const b = ex._b;
    let w = b.x1 - b.x0, h = b.y1 - b.y0;
    let cx = (b.x0 + b.x1) / 2;
    if (w / h < aspect) w = h * aspect; else h = w / aspect;
    const extra = h - (b.y1 - b.y0); // Freiraum: 55 % oben, 45 % unten
    const vx = cx - w / 2, vy = -(b.y0 - extra * 0.45 + h);
    svg.setAttribute('viewBox', [f1(vx), f1(vy), f1(w), f1(h)].join(' '));
    svg.setAttribute('preserveAspectRatio', 'xMidYMid meet');
    svg.textContent = '';
    const front = ex.view === 'front';
    const g = mk('g', { 'stroke-linecap': 'round', 'stroke-linejoin': 'round', fill: 'none' }, svg);
    mk('line', { x1: f1(vx - 2000), x2: f1(vx + w + 2000), y1: 0, y2: 0, class: 'fw-floor' }, g);
    const shadow = mk('ellipse', { cy: 1, ry: 3, class: 'fw-shadow' }, g);
    for (const pr of ex.props || []) {
      if (pr.type === 'wall') mk('line', { x1: pr.x, x2: pr.x, y1: 0, y2: f1(vy - 2000), class: 'fw-prop', 'stroke-width': 4 }, g);
      if (pr.type === 'mat') mk('line', { x1: pr.x0, x2: pr.x1, y1: -1.5, y2: -1.5, class: 'fw-mat', 'stroke-width': 3 }, g);
      if (pr.type === 'chair') {
        const { x, y, w: cw } = pr;
        mk('path', { d: line([x, y], [x + cw, y]), class: 'fw-prop', 'stroke-width': 5 }, g);
        mk('path', { d: line([x + 3, y], [x + 3, 0]) + line([x + cw - 3, y], [x + cw - 3, 0]), class: 'fw-prop', 'stroke-width': 3 }, g);
        if (pr.back) mk('path', { d: line([x + 2, y], [x + 2, y + pr.back]), class: 'fw-prop', 'stroke-width': 4 }, g);
      }
    }
    const hi = new Set(ex.hi || []);
    const farOp = front ? 1 : 0.34;
    const seg = (cls, sw, op) => mk('path', { class: cls, 'stroke-width': sw, opacity: op }, g);
    // Reihenfolge: hinten → vorne
    const far = { th: seg('fw-b', 10, farOp), shin: seg('fw-b', 9, farOp), ft: seg('fw-b', 7, farOp), ua: seg('fw-b', 9, farOp), fa: seg('fw-b', 8, farOp) };
    const farHi = { th: seg('fw-hi', 10, farOp), shin: seg('fw-hi', 9, farOp), ua: seg('fw-hi', 9, farOp), fa: seg('fw-hi', 8, farOp) };
    const dbF = ex.db ? mk('g', { opacity: farOp }, g) : null;
    // Beine wahlweise hinter dem Oberkörper (z. B. Kindhaltung)
    const legs = () => ({ th: seg('fw-b', 10, 1), shin: seg('fw-b', 9, 1), ft: seg('fw-b', 7, 1) });
    const legsHi = () => ({ th: seg('fw-hi', 10, 1), shin: seg('fw-hi', 9, 1) });
    let nl = ex.legsBack ? legs() : null, nlh = ex.legsBack ? legsHi() : null;
    const torso = seg(hi.has('torso') ? 'fw-hi' : 'fw-b', front ? 24 : 15, 1);
    const neck = seg('fw-b', 7, 1);
    const head = mk('circle', { r: L.head, class: 'fw-head' }, g);
    if (!nl) { nl = legs(); nlh = legsHi(); }
    const near = Object.assign(nl, { ua: seg('fw-b', 9, 1), fa: seg('fw-b', 8, 1) });
    const nearHi = Object.assign(nlh, { ua: seg('fw-hi', 9, 1), fa: seg('fw-hi', 8, 1) });
    const dbN = ex.db ? mk('g', {}, g) : null;
    const dumb = (grp) => {
      if (!grp) return null;
      return front
        ? { bar: mk('path', { class: 'fw-db', 'stroke-width': 3 }, grp), p1: mk('path', { class: 'fw-db', 'stroke-width': 7 }, grp), p2: mk('path', { class: 'fw-db', 'stroke-width': 7 }, grp) }
        : { c: mk('circle', { r: 6.5, class: 'fw-dbc' }, grp) };
    };
    const dN = dumb(dbN), dF = dumb(dbF);
    const setDb = (d, w, e) => {
      if (!d) return;
      if (d.c) { d.c.setAttribute('cx', f1(w[0])); d.c.setAttribute('cy', f1(-w[1])); return; }
      // Frontansicht: Hantel quer zum Unterarm
      const v = [w[0] - e[0], w[1] - e[1]], n = Math.hypot(v[0], v[1]) || 1;
      const q = [-v[1] / n, v[0] / n];
      d.bar.setAttribute('d', line(add(w, q, -9), add(w, q, 9)));
      d.p1.setAttribute('d', line(add(w, q, -9), add(w, q, -6)));
      d.p2.setAttribute('d', line(add(w, q, 6), add(w, q, 9)));
    };
    const parts = (o, oh, j, s) => {
      const k = j['k' + s], a = j['a' + s], t = j['t' + s], h = j['h' + s], sh = j['s' + s], e = j['e' + s], w = j['w' + s];
      o.th.setAttribute('d', line(h, k)); o.shin.setAttribute('d', line(k, a));
      o.ft.setAttribute('d', line(a, t)); o.ua.setAttribute('d', line(sh, e)); o.fa.setAttribute('d', line(e, w));
      for (const n of ['th', 'shin', 'ua', 'fa']) oh[n].setAttribute('d', hi.has(n) || hi.has(n + s) ? o[n].getAttribute('d') : '');
    };
    const api = {
      set(p) {
        const k = sample(ex._keys, ((p % 1) + 1) % 1);
        const j = solve(k, front);
        parts(far, farHi, j, 'F');
        parts(near, nearHi, j, 'N');
        torso.setAttribute('d', 'M' + P(j.hip) + 'Q' + P(j.ctrl) + ' ' + P(j.top));
        neck.setAttribute('d', line(j.top, add(j.top, dir(k.h ?? k.t), L.neck)));
        head.setAttribute('cx', f1(j.head[0])); head.setAttribute('cy', f1(-j.head[1]));
        setDb(dN, j.wN, j.eN); setDb(dF, j.wF, j.eF);
        const gx = (Math.min(j.aN[0], j.aF[0], j.hip[0]) + Math.max(j.aN[0], j.aF[0], j.hip[0])) / 2;
        const lift = Math.min(j.aN[1], j.aF[1], j.hip[1]);
        const rx = Math.max(18, Math.abs(j.aN[0] - j.aF[0]) / 2 + 16, Math.abs(j.top[0] - j.hip[0]) / 2 + 18);
        shadow.setAttribute('cx', f1(gx)); shadow.setAttribute('rx', f1(rx));
        shadow.setAttribute('opacity', f1(Math.max(0.25, 1 - lift / 60)));
        return api;
      }
    };
    return api.set(ex.thumb ?? 0);
  };

  // Abspielen mit requestAnimationFrame
  FW.player = (svg, ex, opts = {}) => {
    const fig = FW.figure(svg, ex, opts.aspect);
    const dur = (ex.dur || 3) * 1000;
    let on = false, raf = 0, t0 = 0, acc = (ex.thumb ?? 0) * dur, speed = 1;
    const tick = now => {
      if (!on) return;
      const p = (acc + (now - t0) * speed) / dur;
      fig.set(p);
      raf = requestAnimationFrame(tick);
    };
    const ctl = {
      play() { if (on) return; on = true; t0 = performance.now(); raf = requestAnimationFrame(tick); },
      pause() { if (!on) return; acc += (performance.now() - t0) * speed; on = false; cancelAnimationFrame(raf); },
      toggle() { on ? ctl.pause() : ctl.play(); return on; },
      speed(s) { if (on) { acc += (performance.now() - t0) * speed; t0 = performance.now(); } speed = s; },
      get playing() { return on; },
      stop() { ctl.pause(); }
    };
    return ctl;
  };
}
