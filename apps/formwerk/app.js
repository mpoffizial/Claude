/* Formwerk – App-Logik */
{
  const FW = window.FW;
  const $ = s => document.querySelector(s);
  const $$ = s => [...document.querySelectorAll(s)];
  const EX = Object.fromEntries(FW.exercises.map(e => [e.id, e]));
  const VID = FW.videos || {};
  const WK = FW.workouts;
  const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const esc = s => String(s).replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const LV = ['', 'Anfänger', 'Mittel', 'Fortgeschritten'];
  const lvl = n => `<span class="lvl" title="${LV[n]}">${[1, 2, 3].map(i => `<i class="${i <= n ? 'on' : ''}"></i>`).join('')}</span>`;
  const IC = {
    play: '<svg class="ic" viewBox="0 0 24 24"><path d="M8 5l11 7-11 7z" fill="currentColor"/></svg>',
    pause: '<svg class="ic" viewBox="0 0 24 24"><path d="M8 5v14M16 5v14"/></svg>',
    check: '<svg class="ic" viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg>',
    x: '<svg class="ic" viewBox="0 0 24 24"><path d="M7 7l10 10M17 7L7 17"/></svg>',
    chev: '<svg class="ic" viewBox="0 0 24 24"><path d="M9 5l7 7-7 7"/></svg>'
  };
  const asp = el => { const r = el.getBoundingClientRect(); return r.width > 10 && r.height > 10 ? r.width / r.height : 1.35; };
  const valText = (m, v) => (m === 'r' ? v + ' Wdh.' : v + ' s');

  // ---------- Daten speichern ----------
  const S = { sessions: [], prefs: { rest: 20, voice: true, sound: true, view: 'vid' } };
  const LS = 'formwerk.v1';
  let db = null, base = '';
  try {
    const d = JSON.parse(localStorage.getItem(LS) || '{}');
    if (Array.isArray(d.sessions)) S.sessions = d.sessions;
    if (d.prefs) Object.assign(S.prefs, d.prefs);
  } catch (e) { /* kein localStorage */ }
  const saveLocal = () => { try { localStorage.setItem(LS, JSON.stringify(S)); } catch (e) { /* egal */ } };
  const timeout = (p, ms) => Promise.race([p, new Promise((_, rej) => setTimeout(() => rej(new Error('timeout')), ms))]);

  async function connect() {
    const C = window.claude;
    if (!C || !C.use) { $('#store-note').hidden = false; return; }
    try {
      const [d, user] = await Promise.all([C.use('db'), C.use('user')]);
      const id = d && user ? await user.id() : null;
      if (!id) { $('#store-note').hidden = false; return; }
      const snap = await timeout(d.collection('data/users/' + id).get(), 10000);
      db = d; base = 'data/users/' + id + '/';
      const all = new Map(S.sessions.map(s => [s.id, s]));
      const remote = new Set();
      for (const doc of snap.docs) {
        const v = doc.data();
        if (v && v.kind === 'prefs') Object.assign(S.prefs, { rest: v.rest, voice: v.voice, sound: v.sound, view: v.view === 'fig' ? 'fig' : 'vid' });
        else if (v && v.kind === 'session' && v.id) { all.set(v.id, Object.assign({}, v)); remote.add(v.id); }
      }
      // Lokal gespeicherte Einheiten nachtragen
      for (const s of all.values()) if (!remote.has(s.id)) db.doc(base + s.id).set(s).catch(() => {});
      S.sessions = [...all.values()].sort((a, b) => b.start - a.start);
      saveLocal();
      renderStats(); renderHistory(); renderHero(); syncSettings();
    } catch (e) {
      db = null; $('#store-note').hidden = false;
    }
  }
  let prefTimer = 0;
  function savePrefs() {
    saveLocal();
    clearTimeout(prefTimer);
    prefTimer = setTimeout(() => { if (db) db.doc(base + 'prefs').set(Object.assign({ kind: 'prefs' }, S.prefs)).catch(() => {}); }, 600);
  }
  function saveSession(s) {
    S.sessions.unshift(s);
    saveLocal();
    if (db) db.doc(base + s.id).set(s).catch(() => {});
  }

  // ---------- Datum & Statistik ----------
  const dkey = d => `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, '0')}-${String(d.getDate()).padStart(2, '0')}`;
  const monday = d => { const x = new Date(d.getFullYear(), d.getMonth(), d.getDate()); x.setDate(x.getDate() - ((x.getDay() + 6) % 7)); return x; };
  const fmtLong = new Intl.DateTimeFormat('de-DE', { weekday: 'long', day: 'numeric', month: 'long' });
  const fmtShort = new Intl.DateTimeFormat('de-DE', { weekday: 'short', day: 'numeric', month: 'short' });
  function streak() {
    const days = new Set(S.sessions.map(s => s.day));
    const d = new Date();
    if (!days.has(dkey(d))) d.setDate(d.getDate() - 1);
    let n = 0;
    while (days.has(dkey(d))) { n++; d.setDate(d.getDate() - 1); }
    return n;
  }
  const mins = list => Math.round(list.reduce((a, s) => a + (s.dur || 0), 0) / 60);

  // ---------- Workouts ----------
  function plan(w) {
    const rest = w.rest || S.prefs.rest, steps = [];
    for (let r = 1; r <= w.rounds; r++) {
      w.items.forEach(([id, m, v], i) => {
        steps.push({ kind: 'ex', ex: EX[id], m, v, round: r });
        if (!(r === w.rounds && i === w.items.length - 1)) steps.push({ kind: 'rest', sec: rest, round: r });
      });
    }
    return steps;
  }
  function estMin(w) {
    const rest = w.rest || S.prefs.rest;
    let s = 0;
    for (const [, m, v] of w.items) s += m === 't' ? v : v * 3.2;
    return Math.max(1, Math.round((s * w.rounds + rest * (w.items.length * w.rounds - 1) + 5) / 60));
  }
  const gear = w => [...new Set(w.items.map(([id]) => EX[id].eq).filter(e => e !== 'Ohne Geräte'))];
  const todays = () => {
    const d = new Date(), start = new Date(d.getFullYear(), 0, 0);
    return WK[Math.floor((d - start) / 864e5) % WK.length];
  };

  // ---------- Animationen & Videos ----------
  const anim = {};
  const failed = new Set();
  const hasVid = ex => !!VID[ex.id] && !failed.has(ex.id);
  // Detailansicht und Player zeigen das Video, wenn es eines gibt und «Figur» nicht gewählt ist.
  function setAnim(key, svg, ex) {
    if (anim[key]) anim[key].stop();
    const st = svg.parentNode, useVid = (key === 'ex' || key === 'p') && hasVid(ex) && S.prefs.view !== 'fig';
    st.classList.toggle('has-vid', useVid);
    svg.toggleAttribute('hidden', useVid);
    const old = st.querySelector('video');
    if (useVid) anim[key] = vidPlayer(key, st, svg, ex);
    else {
      if (old) { old.pause(); old.hidden = true; }
      anim[key] = FW.player(svg, ex, { aspect: asp(svg) });
    }
    anim[key].ex = ex;
  }
  function vidPlayer(key, st, svg, ex) {
    const v = VID[ex.id];
    let el = st.querySelector('video');
    if (!el) {
      el = document.createElement('video');
      el.muted = el.defaultMuted = el.loop = el.playsInline = true;
      el.setAttribute('playsinline', ''); el.setAttribute('muted', '');
      el.preload = 'auto'; el.disablePictureInPicture = true;
      st.insertBefore(el, st.firstChild);
    }
    el.hidden = false;
    el.setAttribute('aria-label', 'Video: ' + ex.name);
    st.style.setProperty('--vt', v.bg[0]); st.style.setProperty('--vb', v.bg[1]);
    if (el.dataset.src !== v.src) { el.dataset.src = v.src; el.poster = v.poster; el.src = v.src; }
    let rate = 1;
    const pl = {
      play() { el.playbackRate = rate; const r = el.play(); if (r) r.catch(() => {}); },
      pause() { el.pause(); },
      stop() { el.pause(); },
      speed(x) { rate = x; el.playbackRate = x; }
    };
    // Lädt das Video nicht, springt die animierte Figur ein.
    el.onerror = () => {
      if (anim[key] !== pl) return;
      failed.add(ex.id); delete el.dataset.src;
      setAnim(key, svg, ex);
      if (key === 'ex') { anim.ex.speed(speed); viewBtn(ex); }
      refreshAnim();
    };
    return pl;
  }
  let exPaused = reduce;
  function refreshAnim() {
    const hidden = document.hidden, pl = $('#player').classList.contains('on');
    const exOn = $('#ex-sheet').classList.contains('on'), wkOn = $('#wk-sheet').classList.contains('on');
    const want = {
      hero: !hidden && !pl && !exOn && !wkOn && tab === 'heute' && !reduce,
      ex: !hidden && !pl && exOn && !exPaused,
      wk: !hidden && !pl && wkOn && !exOn && !reduce,
      p: !hidden && pl && P && !P.paused && P.phase !== 'done',
      done: !hidden && pl && P && P.phase === 'done'
    };
    for (const k in want) if (anim[k]) want[k] ? anim[k].play() : anim[k].pause();
  }
  document.addEventListener('visibilitychange', refreshAnim);

  // Vorschau wechselt alle paar Sekunden zur nächsten Übung des Workouts
  const cyc = { hero: 0, wk: 0 };
  let curWk = null;
  setInterval(() => {
    if (reduce || document.hidden) return;
    if (anim.hero && tab === 'heute' && !$('#ex-sheet').classList.contains('on') && !$('#wk-sheet').classList.contains('on') && !$('#player').classList.contains('on')) {
      const w = todays(); cyc.hero = (cyc.hero + 1) % w.items.length;
      setAnim('hero', $('#hero-svg'), EX[w.items[cyc.hero][0]]);
    }
    if (anim.wk && curWk && $('#wk-sheet').classList.contains('on') && !$('#ex-sheet').classList.contains('on')) {
      cyc.wk = (cyc.wk + 1) % curWk.items.length;
      setAnim('wk', $('#wk-svg'), EX[curWk.items[cyc.wk][0]]);
    }
    refreshAnim();
  }, 6400);

  // ---------- Heute ----------
  function renderHero() {
    const w = todays(), now = new Date(), h = now.getHours();
    $('#today-date').textContent = fmtLong.format(now);
    $('#greet').textContent = h < 11 ? 'Guten Morgen' : h < 18 ? 'Guten Tag' : 'Guten Abend';
    $('#hero-name').textContent = w.name;
    $('#hero-meta').innerHTML = `<span>${estMin(w)} Min.</span><span>${w.items.length} Übungen</span><span>${lvl(w.level)} ${LV[w.level]}</span>`;
    if (!anim.hero || anim.hero.ex !== EX[w.items[cyc.hero][0]]) setAnim('hero', $('#hero-svg'), EX[w.items[cyc.hero][0]]);
    $('#rail').innerHTML = WK.filter(x => x !== w).map(x => `
      <button class="mini" data-wk="${x.id}"><div class="stage"><svg data-thumb="${x.items[0][0]}" aria-hidden="true"></svg></div>
      <div><h3>${esc(x.name)}</h3><div class="meta"><span>${estMin(x)} Min.</span><span>${lvl(x.level)}</span></div></div></button>`).join('');
    thumbs($('#rail'));
  }
  function renderStats() {
    const mon = monday(new Date()), today = dkey(new Date());
    const wk = S.sessions.filter(s => s.start >= +mon);
    const days = new Set(wk.map(s => s.day));
    $('#week').innerHTML = ['Mo', 'Di', 'Mi', 'Do', 'Fr', 'Sa', 'So'].map((n, i) => {
      const d = new Date(mon); d.setDate(d.getDate() + i);
      const k = dkey(d);
      return `<div class="${days.has(k) ? 'done' : ''} ${k === today ? 'today' : ''}">${n}<i></i></div>`;
    }).join('');
    $('#stats').innerHTML = `<div><b>${wk.length}</b><span>Workouts</span></div><div><b>${mins(wk)}</b><span>Minuten</span></div><div><b>${streak()}</b><span>Tage Serie</span></div>`;
  }

  // ---------- Listen ----------
  function thumbs(root) {
    // Übungen mit Video zeigen ein Foto daraus; sonst (oder wenn das Foto nicht lädt) die Figur.
    for (const svg of root.querySelectorAll('svg[data-thumb]')) {
      const ex = EX[svg.dataset.thumb], v = VID[ex.id];
      if (!v || !v.thumb || failed.has(ex.id)) { FW.figure(svg, ex, asp(svg)); continue; }
      const img = new Image();
      img.className = 'ph'; img.alt = ''; img.decoding = 'async';
      img.onerror = () => { img.replaceWith(svg); FW.figure(svg, ex, asp(svg)); };
      img.src = v.thumb;
      svg.replaceWith(img);
    }
  }
  function renderWorkouts() {
    $('#wk-list').innerHTML = WK.map(w => `
      <button class="wk" data-wk="${w.id}"><div class="stage"><svg data-thumb="${w.items[0][0]}" aria-hidden="true"></svg></div>
      <div><h3>${esc(w.name)}</h3><p class="meta"><span>${estMin(w)} Min.</span><span>${esc(w.focus)}</span><span>${lvl(w.level)}</span></p></div></button>`).join('');
    thumbs($('#wk-list'));
  }
  const groups = ['Alle', ...new Set(FW.exercises.map(e => e.group))];
  let grp = 'Alle';
  $('#chips').innerHTML = groups.map(g => `<button class="chip" data-g="${esc(g)}" aria-pressed="${g === grp}">${esc(g)}</button>`).join('');
  $('#ex-count').textContent = FW.exercises.length + ' Übungen';
  function renderExercises() {
    const q = $('#q').value.trim().toLowerCase();
    const list = FW.exercises.filter(e => (grp === 'Alle' || e.group === grp) &&
      (!q || [e.name, e.group, ...e.primary, ...e.secondary].join(' ').toLowerCase().includes(q)));
    $('#ex-grid').innerHTML = list.map(e => `
      <button class="mini" data-ex="${e.id}"><div class="stage"><svg data-thumb="${e.id}" aria-hidden="true"></svg>${VID[e.id] ? `<span class="vb">${IC.play}Video</span>` : ''}</div>
      <div><h3>${esc(e.name)}</h3><div class="meta"><span>${esc(e.group)}</span><span>${lvl(e.level)}</span></div></div></button>`).join('');
    $('#ex-empty').hidden = list.length > 0;
    thumbs($('#ex-grid'));
  }
  $('#q').addEventListener('input', renderExercises);
  $('#chips').addEventListener('click', e => {
    const b = e.target.closest('.chip'); if (!b) return;
    grp = b.dataset.g;
    $$('#chips .chip').forEach(c => c.setAttribute('aria-pressed', c === b));
    renderExercises();
  });

  // ---------- Verlauf ----------
  function renderHistory() {
    const all = S.sessions;
    $('#tot').innerHTML = `<div><b>${all.length}</b><span>Workouts</span></div><div><b>${mins(all)}</b><span>Minuten</span></div><div><b>${streak()}</b><span>Tage Serie</span></div>`;
    const mon = monday(new Date()), weeks = [];
    for (let i = 7; i >= 0; i--) {
      const a = new Date(mon); a.setDate(a.getDate() - i * 7);
      const b = new Date(a); b.setDate(b.getDate() + 7);
      weeks.push({ a, m: mins(all.filter(s => s.start >= +a && s.start < +b)), now: i === 0 });
    }
    const max = Math.max(30, ...weeks.map(w => w.m));
    $('#bars').innerHTML = weeks.map(w => `<div class="${w.now ? 'now' : ''}"><span>${w.m || ''}</span><i style="height:${Math.round(w.m / max * 100)}%"></i>${w.a.getDate()}.${w.a.getMonth() + 1}.</div>`).join('');
    $('#hist').innerHTML = all.slice(0, 30).map(s => `
      <div class="row"><span class="dot">${IC.check}</span><div><h3>${esc(s.name)}</h3><p class="meta"><span>${esc(fmtShort.format(new Date(s.start)))}</span><span>${Math.max(1, Math.round(s.dur / 60))} Min.</span><span>${s.ex} Übungen</span></p></div></div>`).join('');
    $('#hist-empty').hidden = all.length > 0;
  }

  // ---------- Navigation ----------
  const TABS = ['heute', 'workouts', 'uebungen', 'verlauf'];
  let tab = 'heute', stack = [];
  function go(h) { stack.push(location.hash || '#' + tab); location.hash = h; }
  function back() { location.hash = stack.pop() || '#' + tab; }
  function route() {
    const h = decodeURIComponent(location.hash.slice(1));
    if (h.startsWith('uebung-') && EX[h.slice(7)]) { openEx(EX[h.slice(7)]); return refreshAnim(); }
    const w = h.startsWith('workout-') && WK.find(x => x.id === h.slice(8));
    $('#ex-sheet').classList.remove('on');
    if (w) { openWk(w); return refreshAnim(); }
    $('#wk-sheet').classList.remove('on');
    const nt = TABS.includes(h) ? h : 'heute';
    if (nt !== tab) $('#views').scrollTop = 0;
    tab = nt;
    if (!TABS.includes(h)) stack = [];
    for (const t of TABS) $('#v-' + t).classList.toggle('on', t === tab);
    $$('#tabs button').forEach(b => { if (b.dataset.tab === tab) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
    if (tab === 'heute' && anim.hero) setAnim('hero', $('#hero-svg'), anim.hero.ex);
    refreshAnim();
  }
  window.addEventListener('hashchange', route);
  $('#tabs').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    stack = [];
    if (location.hash === '#' + b.dataset.tab) $('#views').scrollTo({ top: 0, behavior: 'smooth' });
    location.hash = b.dataset.tab;
  });
  $$('.sheet .back').forEach(b => b.addEventListener('click', back));
  document.addEventListener('click', e => {
    const wk = e.target.closest('[data-wk]'), ex = e.target.closest('[data-ex]');
    if (wk) go('#workout-' + wk.dataset.wk);
    else if (ex) go('#uebung-' + ex.dataset.ex);
  });
  $('#hero').addEventListener('click', () => go('#workout-' + todays().id));
  $('#hero-go').addEventListener('click', () => startWorkout(todays()));
  $('#hist-start').addEventListener('click', () => startWorkout(todays()));

  // ---------- Übung im Detail ----------
  let speed = 1;
  function openEx(ex) {
    const sh = $('#ex-sheet');
    sh.classList.add('on'); sh.scrollTop = 0;
    $('#ex-name').textContent = ex.name;
    $('#ex-short').textContent = ex.short;
    $('#ex-pills').innerHTML = [
      ...ex.primary.map(m => `<span class="pill acc">${esc(m)}</span>`),
      ...ex.secondary.map(m => `<span class="pill">${esc(m)}</span>`),
      `<span class="pill">${LV[ex.level]}</span>`, `<span class="pill">${esc(ex.eq)}</span>`
    ].join('');
    $('#ex-steps').innerHTML = ex.steps.map(s => `<li><span>${esc(s)}</span></li>`).join('');
    $('#ex-breath').textContent = ex.breath;
    $('#ex-bad').innerHTML = ex.mistakes.map(m => `<li>${IC.x}<span>${esc(m)}</span></li>`).join('');
    $('#ex-easy').textContent = ex.easier;
    $('#ex-hard').textContent = ex.harder;
    setAnim('ex', $('#ex-svg'), ex);
    anim.ex.speed(speed);
    playBtn(); viewBtn(ex);
  }
  function viewBtn(ex) {
    $('#ex-view').hidden = !hasVid(ex);
    $$('#ex-view button').forEach(b => b.setAttribute('aria-pressed', b.dataset.v === (S.prefs.view === 'fig' ? 'fig' : 'vid')));
  }
  $('#ex-view').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b || !anim.ex) return;
    S.prefs.view = b.dataset.v; savePrefs();
    const ex = anim.ex.ex;
    setAnim('ex', $('#ex-svg'), ex);
    anim.ex.speed(speed);
    viewBtn(ex); refreshAnim();
  });
  function playBtn() {
    $('#ex-play').innerHTML = exPaused ? IC.play : IC.pause;
    $('#ex-play').setAttribute('aria-label', exPaused ? 'Abspielen' : 'Pause');
  }
  $('#ex-play').addEventListener('click', () => { exPaused = !exPaused; playBtn(); refreshAnim(); });
  $('#ex-speed').addEventListener('click', () => {
    speed = speed === 1 ? 0.5 : 1;
    $('#ex-speed').textContent = speed === 1 ? '1×' : '0,5×';
    if (anim.ex) anim.ex.speed(speed);
  });

  // ---------- Workout im Detail ----------
  function openWk(w) {
    const sh = $('#wk-sheet');
    if (curWk !== w || !sh.classList.contains('on')) sh.scrollTop = 0;
    sh.classList.add('on');
    curWk = w; cyc.wk = 0;
    $('#wk-name').textContent = w.name;
    $('#wk-text').textContent = w.text;
    $('#wk-pills').innerHTML = [`≈ ${estMin(w)} Min.`, `${w.rounds} ${w.rounds > 1 ? 'Runden' : 'Runde'}`, LV[w.level], w.focus, ...gear(w)]
      .map((t, i) => `<span class="pill ${i === 0 ? 'acc' : ''}">${esc(t)}</span>`).join('');
    $('#wk-items').innerHTML = w.items.map(([id, m, v]) => `
      <button class="row" data-ex="${id}"><div class="stage"><svg data-thumb="${id}" aria-hidden="true"></svg></div>
      <div><h3>${esc(EX[id].name)}</h3><p class="meta">${valText(m, v)}</p></div>${IC.chev}</button>`).join('');
    thumbs($('#wk-items'));
    setAnim('wk', $('#wk-svg'), EX[w.items[0][0]]);
  }
  $('#wk-start').addEventListener('click', () => curWk && startWorkout(curWk));

  // ---------- Ton & Sprache ----------
  let ac = null;
  function beep(f = 880, d = 0.12) {
    if (!S.prefs.sound || !ac) return;
    try {
      const o = ac.createOscillator(), g = ac.createGain();
      o.frequency.value = f; o.connect(g); g.connect(ac.destination);
      g.gain.setValueAtTime(0.0001, ac.currentTime);
      g.gain.exponentialRampToValueAtTime(0.25, ac.currentTime + 0.01);
      g.gain.exponentialRampToValueAtTime(0.0001, ac.currentTime + d);
      o.start(); o.stop(ac.currentTime + d + 0.02);
    } catch (e) { /* kein Audio */ }
  }
  function say(t) {
    if (!S.prefs.voice || !window.speechSynthesis) return;
    try {
      speechSynthesis.cancel();
      const u = new SpeechSynthesisUtterance(t);
      u.lang = 'de-DE';
      const v = speechSynthesis.getVoices().find(x => /^de/i.test(x.lang));
      if (v) u.voice = v;
      speechSynthesis.speak(u);
    } catch (e) { /* keine Sprachausgabe */ }
  }

  // ---------- Trainings-Player ----------
  let P = null, tick = 0, lock = null;
  const ring = $('#p-ring'), RC = 377;
  function startWorkout(w) {
    try { ac = ac || new (window.AudioContext || window.webkitAudioContext)(); ac.resume(); } catch (e) { ac = null; }
    try { navigator.wakeLock && navigator.wakeLock.request('screen').then(l => { lock = l; }).catch(() => {}); } catch (e) { /* egal */ }
    const steps = plan(w);
    P = { w, steps, i: -1, phase: 'prep', start: Date.now(), paused: false, end: 0, left: 0, total: 5, said: 0, nEx: steps.filter(s => s.kind === 'ex').length };
    $('#p-prog').innerHTML = steps.filter(s => s.kind === 'ex').map(() => '<i></i>').join('');
    $('#player').classList.add('on');
    $('#p-run').style.display = 'contents';
    $('#p-done').hidden = true;
    enter();
    clearInterval(tick);
    tick = setInterval(update, 200);
  }
  const cur = () => (P.i < 0 ? null : P.steps[P.i]);
  const nextEx = () => P.steps.slice(P.i + 1).find(s => s.kind === 'ex');
  function enter() {
    const s = cur(), now = Date.now();
    const exStep = s && s.kind === 'ex' ? s : nextEx();
    const idx = exStep ? P.steps.filter(x => x.kind === 'ex').indexOf(exStep) : P.nEx - 1;
    $$('#p-prog i').forEach((el, i) => { el.className = i < idx ? 'd' : i === idx ? 'c' : ''; });
    $('#p-round').textContent = P.w.rounds > 1 ? `Runde ${(s || exStep).round} von ${P.w.rounds}` : '';
    $('#pstage').style.opacity = s && s.kind === 'ex' ? 1 : 0.55;
    if (!anim.p || anim.p.ex !== exStep.ex) setAnim('p', $('#p-svg'), exStep.ex);
    P.said = 0;
    if (!s) {
      P.phase = 'prep'; P.total = 5; P.end = now + 5000;
      $('#p-phase').textContent = 'Mach dich bereit';
      $('#p-name').textContent = exStep.ex.name;
      $('#p-cue').textContent = 'Erste Übung · ' + valText(exStep.m, exStep.v);
      say(`${P.w.name}. Los geht es mit ${exStep.ex.name}.`);
    } else if (s.kind === 'rest') {
      P.phase = 'rest'; P.total = s.sec; P.end = now + s.sec * 1000;
      $('#p-phase').textContent = 'Pause';
      $('#p-name').textContent = 'Pause';
      $('#p-cue').textContent = `Als Nächstes: ${exStep.ex.name} · ${valText(exStep.m, exStep.v)}`;
      say(`Pause. Als Nächstes: ${exStep.ex.name}.`);
    } else {
      P.phase = 'ex';
      $('#p-phase').textContent = `Übung ${idx + 1} von ${P.nEx}`;
      $('#p-name').textContent = s.ex.name;
      $('#p-cue').textContent = s.ex.short;
      if (s.m === 't') { P.total = s.v; P.end = now + s.v * 1000; } else { P.total = 0; }
      say(`${s.ex.name}. ${s.m === 'r' ? s.v + ' Wiederholungen' : s.v + ' Sekunden'}.`);
      beep(1175, 0.18);
    }
    P.paused = false;
    drawTimer();
    mainBtn();
    refreshAnim();
  }
  function remaining() { return P.paused ? P.left : Math.max(0, (P.end - Date.now()) / 1000); }
  function drawTimer() {
    const s = cur();
    if (P.phase === 'ex' && s.m === 'r') {
      $('#p-time').textContent = s.v; $('#p-unit').textContent = 'Wdh.';
      ring.style.strokeDashoffset = 0;
      return;
    }
    const r = remaining();
    $('#p-time').textContent = Math.ceil(r);
    $('#p-unit').textContent = 'Sek.';
    ring.style.strokeDashoffset = String(RC * (1 - r / (P.total || 1)));
  }
  function update() {
    if (!P || P.paused || P.phase === 'done') return;
    const s = cur();
    if (P.phase === 'ex' && s.m === 'r') return;
    const r = remaining(), c = Math.ceil(r);
    drawTimer();
    if (c <= 3 && c >= 1 && P.said !== c) { P.said = c; beep(c === 1 ? 990 : 660); }
    if (P.phase === 'ex' && P.total >= 30 && !P.half && r <= P.total / 2) { P.half = true; say('Halbzeit'); }
    if (r <= 0) next();
  }
  function next() {
    P.half = false;
    if (P.i + 1 >= P.steps.length) return finish();
    P.i++; enter();
  }
  function prev() {
    let j = P.i - 1;
    while (j >= 0 && P.steps[j].kind !== 'ex') j--;
    P.i = Math.max(-1, j); P.half = false; enter();
  }
  function mainBtn() {
    const s = cur(), reps = P.phase === 'ex' && s.m === 'r';
    $('#p-main').innerHTML = reps ? IC.check : P.paused ? IC.play : IC.pause;
    $('#p-main').setAttribute('aria-label', reps ? 'Erledigt' : P.paused ? 'Weiter' : 'Pause');
  }
  $('#p-main').addEventListener('click', () => {
    if (!P) return;
    const s = cur();
    if (P.phase === 'ex' && s.m === 'r') return next();
    if (P.paused) { P.end = Date.now() + P.left * 1000; P.paused = false; }
    else { P.left = remaining(); P.paused = true; }
    mainBtn(); refreshAnim();
  });
  $('#p-skip').addEventListener('click', () => P && next());
  $('#p-prev').addEventListener('click', () => P && prev());
  function finish() {
    clearInterval(tick);
    const dur = Math.round((Date.now() - P.start) / 1000);
    P.phase = 'done';
    const s = { kind: 'session', id: 's' + P.start, wid: P.w.id, name: P.w.name, start: P.start, day: dkey(new Date(P.start)), dur, ex: P.nEx, rounds: P.w.rounds };
    saveSession(s);
    $('#p-run').style.display = 'none';
    $('#p-done').hidden = false;
    $('#p-phase').textContent = ''; $('#p-round').textContent = '';
    $$('#p-prog i').forEach(el => { el.className = 'd'; });
    $('#p-done-text').textContent = `${P.w.name} abgeschlossen. Stark!`;
    $('#p-done-stats').innerHTML = `<div><b>${Math.floor(dur / 60)}:${String(dur % 60).padStart(2, '0')}</b><span>Dauer</span></div><div><b>${P.nEx}</b><span>Übungen</span></div><div><b>${streak()}</b><span>Tage Serie</span></div>`;
    setAnim('done', $('#p-done-svg'), EX.hampelmann);
    say('Geschafft! Starkes Training.');
    beep(1320, 0.3);
    renderStats(); renderHistory();
    refreshAnim();
  }
  function closePlayer() {
    clearInterval(tick);
    try { speechSynthesis.cancel(); } catch (e) { /* egal */ }
    if (lock) { lock.release().catch(() => {}); lock = null; }
    $('#player').classList.remove('on');
    P = null;
    refreshAnim();
  }
  $('#p-finish').addEventListener('click', () => { closePlayer(); stack = []; location.hash = 'heute'; $('#views').scrollTo(0, 0); });
  $('#p-close').addEventListener('click', () => {
    if (!P || P.phase === 'done') return closePlayer();
    const s = cur();
    if (!P.paused && !(P.phase === 'ex' && s && s.m === 'r')) { P.left = remaining(); P.paused = true; mainBtn(); refreshAnim(); }
    dialog('quit');
  });

  // ---------- Dialoge & Einstellungen ----------
  function dialog(which) {
    $('#dlg').classList.add('on');
    $('#dlg-settings').hidden = which !== 'settings';
    $('#dlg-quit').hidden = which !== 'quit';
    const f = $(which === 'settings' ? '#set-close' : '#quit-no');
    setTimeout(() => f.focus(), 30);
  }
  const closeDlg = () => $('#dlg').classList.remove('on');
  $('#dlg').addEventListener('click', e => { if (e.target.id === 'dlg') closeDlg(); });
  document.addEventListener('keydown', e => { if (e.key === 'Escape' && $('#dlg').classList.contains('on')) closeDlg(); });
  $('#quit-no').addEventListener('click', closeDlg);
  $('#quit-yes').addEventListener('click', () => { closeDlg(); closePlayer(); });
  $('#open-settings').addEventListener('click', () => { syncSettings(); dialog('settings'); });
  $('#set-close').addEventListener('click', closeDlg);
  function syncSettings() {
    $$('#set-rest button').forEach(b => b.setAttribute('aria-pressed', +b.dataset.v === S.prefs.rest));
    $('#set-voice').setAttribute('aria-checked', !!S.prefs.voice);
    $('#set-sound').setAttribute('aria-checked', !!S.prefs.sound);
  }
  $('#set-rest').addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    S.prefs.rest = +b.dataset.v; syncSettings(); savePrefs(); renderHero(); renderWorkouts();
  });
  $('#set-voice').addEventListener('click', () => { S.prefs.voice = !S.prefs.voice; syncSettings(); savePrefs(); });
  $('#set-sound').addEventListener('click', () => { S.prefs.sound = !S.prefs.sound; syncSettings(); savePrefs(); });

  // ---------- Start ----------
  renderHero(); renderStats(); renderWorkouts(); renderExercises(); renderHistory(); syncSettings();
  route();
  setTimeout(connect, 0);
}
