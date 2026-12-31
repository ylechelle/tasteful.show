/* TASTE stage: follow spot, photo to pixels, speaking buttons, and the score.
   No library, no recording: the music is played by the browser, and only once someone asks for it. */
(() => {
  const here = document.currentScript.src.replace(/[^/]*$/, "");
  const fr = document.documentElement.lang === "fr";
  const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const BAYER = [0, 8, 2, 10, 12, 4, 14, 6, 3, 11, 1, 9, 15, 7, 13, 5].map(v => (v + .5) / 16);
  const bayer = (x, y) => BAYER[(y & 3) * 4 + (x & 3)];

  /* ---------- Follow spot ---------- */
  const spot = document.createElement("div");
  spot.className = "spotlight";
  document.querySelector(".stagebg").after(spot);
  if (matchMedia("(hover: hover)").matches) {
    addEventListener("pointermove", e => {
      if (e.pointerType === "touch") return;
      spot.classList.add("on");
      spot.style.setProperty("--x", e.clientX + "px");
      spot.style.setProperty("--y", e.clientY + "px");
    }, { passive: true });
    document.documentElement.addEventListener("pointerleave", () => spot.classList.remove("on"));
  }

  /* ---------- The opening photo breaks into pixels as it leaves ---------- */
  const hero = document.querySelector("header.hero");
  let dissolve = () => {};
  if (hero && !still) {
    const phone = matchMedia("(max-width: 640px)").matches;
    const [W, H] = phone ? [240, 300] : [480, 251];
    const cv = document.createElement("canvas"), g = cv.getContext("2d"), img = new Image();
    cv.className = "pixels"; cv.width = W; cv.height = H; cv.setAttribute("aria-hidden", "true");
    hero.prepend(cv);
    const mask = g.createImageData(W, H);
    let last = 0;
    dissolve = () => {
      if (!img.complete || !img.naturalWidth) return;
      const p = Math.min(1, Math.max(0, scrollY / (hero.offsetHeight * .75)));
      if (p === last) return;
      last = p;
      hero.style.setProperty("--p", p);
      for (let i = 0, k = 3; k < mask.data.length; i++, k += 4) {
        const y = (i / W) | 0;
        mask.data[k] = bayer(i % W, y) * .75 + (1 - y / H) * .25 < p ? 255 : 0;
      }
      g.globalCompositeOperation = "source-over";
      g.putImageData(mask, 0, 0);
      g.globalCompositeOperation = "source-in";
      g.drawImage(img, 0, 0, W, H);
    };
    img.onload = dissolve;
    img.src = here + (phone ? "stage-lit-portrait.png" : "stage-lit.png");
  }

  /* ---------- Buttons: red ones speak in pixels, the others are said aloud ---------- */
  /* Loudness of an imaginary voice: syllables, and a breath now and then */
  const voice = t => {
    if (t < 0) return 0;
    const breath = Math.min(1, Math.max(0, Math.sin(t * 1.9 + .9) * 2.2 + .9));
    return breath * (.3 + .7 * Math.abs(Math.sin(t * 7.3) * Math.sin(t * 3.1 + 1)));
  };
  const PAD = 12, live = new Set();
  let raf = 0;
  const pill = (g, x, y, w, h) => {
    const r = h / 2;
    g.beginPath(); g.moveTo(x + r, y);
    g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
    g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
  };
  const draw = (s, t) => {
    const { c, g, e } = s, W = c.clientWidth, H = c.clientHeight, d = Math.min(2, devicePixelRatio || 1);
    const w = W - 2 * PAD, h = H - 2 * PAD, q = 4;
    if (c.width !== Math.round(W * d) || c.height !== Math.round(H * d)) { c.width = Math.round(W * d); c.height = Math.round(H * d); }
    g.setTransform(d, 0, 0, d, 0, 0);
    g.clearRect(0, 0, W, H);
    if (s.red) {
      if (!e) return;
      g.save(); pill(g, PAD, PAD, w, h); g.clip();
      for (let y = 0; y < h / q; y++) for (let x = 0; x < w / q; x++) {
        const dx = Math.abs(x * q / w - s.x) * w / h;
        const l = voice(t - dx * .09) * (1.15 - Math.min(.75, dx * .16)) * (1 - Math.abs(y * q / h - .5) * .7) * e, k = bayer(x, y) * .95;
        if (l > k) { g.fillStyle = l > k + .45 ? "#5A0E16" : "#8E1712"; g.fillRect(PAD + x * q, PAD + y * q, q, q); }
      }
      g.restore();
      const v = voice(t);
      g.fillStyle = "#C9A45C";
      for (let i = 0; i < 14; i++) if (v * e > .55 + BAYER[i] * .4)
        g.fillRect(PAD + Math.round(((i * .618 + t * .05) % 1) * w / q) * q, i % 2 ? PAD - q * (1 + i % 2) : PAD + h + q * (i % 3) / 2, q, q);
      return;
    }
    const n = s.words.length;
    s.b.classList.toggle("speaking", s.to > 0);
    if (!s.to || !n) return;
    const at = still ? n : (t % (n * .34 + 1.3)) / .34;
    s.words.forEach((x, i) => x.classList.toggle("on", at > i));
    if (at >= n) return;
    const box = s.words[Math.floor(at)].getBoundingClientRect(), left = box.left - c.getBoundingClientRect().left, v = voice(t);
    g.fillStyle = s.b.closest(".light") ? "#B81E16" : "#FFE9C7";
    for (let i = 0; i < box.width; i += 5) {
      const a = 2 + v * 6 * Math.abs(Math.sin(i * .9 + t * 9));
      g.fillRect(left + i, PAD + h - 6 - a / 2, 3, a);
    }
  };
  const tick = now => {
    raf = 0;
    for (const s of live) {
      s.e += (s.to - s.e) * (s.to ? .16 : .1);
      if (still) s.e = s.to;
      if (!s.to && s.e < .02) { s.e = 0; live.delete(s); }
      draw(s, still ? .5 : Math.max(0, now - s.t0) / 1000);
    }
    if (live.size && !still) raf = requestAnimationFrame(tick); else live.clear();
  };
  document.querySelectorAll(".btn").forEach((b, n) => {
    const red = b.matches(".btn-red, .btn-light"), c = document.createElement("canvas");
    c.setAttribute("aria-hidden", "true");
    if (!red) {
      const say = document.createElement("span");
      say.className = "say";
      say.innerHTML = [...b.childNodes].map(x => x.nodeType === 3 ? x.nodeValue.trim().replace(/[&<>]/g, m => "&#" + m.charCodeAt(0) + ";").replace(/[^ ]+/g, "<i>$&</i>") : x.outerHTML || "").join("");
      b.replaceChildren(say);
    }
    b.append(c);
    const s = { b, c, g: c.getContext("2d"), red, words: [...b.querySelectorAll(".say i")], e: 0, to: 0, t0: 0, x: .5 };
    const kick = () => { live.add(s); if (!raf) raf = requestAnimationFrame(tick); };
    const on = ev => {
      if (s.to) return;
      const r = b.getBoundingClientRect();
      s.x = ev.clientX ? (ev.clientX - r.left) / r.width : .1;
      s.to = 1; s.t0 = performance.now(); score.thump(n); kick();
    };
    const off = () => { s.to = 0; kick(); };
    b.addEventListener("pointerenter", e => { if (e.pointerType !== "touch") on(e); });
    b.addEventListener("pointerdown", e => { if (e.pointerType === "touch") { on(e); setTimeout(off, 1400); } });
    b.addEventListener("pointerleave", e => { if (e.pointerType !== "touch") off(); });
    b.addEventListener("pointermove", e => { const r = b.getBoundingClientRect(); s.x = (e.clientX - r.left) / r.width; });
    b.addEventListener("focus", e => { if (b.matches(":focus-visible")) on(e); });
    b.addEventListener("blur", off);
  });

  /* ---------- The score ----------
     Two moods on one clock and one chord progression, so each can fade into the other at any moment:
     Overture (strings, plucks, bells) and Backstage (heartbeat, bass, a few low notes).
     A section, or a whole page, asks for Backstage with data-score="backstage". */
  const TICK = .125, BAR = 64;                      /* a chord lasts 64 ticks: 8 seconds */
  const CHORDS = [[50, 57, 62, 65, 69], [46, 53, 58, 62, 69], [53, 57, 60, 65, 72], [48, 55, 60, 64, 67]];
  const ROOTS = [38, 34, 41, 36];                   /* D, B flat, F, C, down low */
  const hz = m => 440 * 2 ** ((m - 69) / 12);

  function makeScore(ac, dest, from) {
    const gain = (v, ...to) => { const g = ac.createGain(); g.gain.value = v; to.forEach(x => g.connect(x)); return g; };
    const comp = ac.createDynamicsCompressor(); comp.threshold.value = -14; comp.ratio.value = 4; comp.connect(dest);
    const master = gain(0, comp), rev = ac.createConvolver();
    const len = Math.round(ac.sampleRate * 3), ir = ac.createBuffer(2, len, ac.sampleRate);
    for (let k = 0; k < 2; k++) { const a = ir.getChannelData(k); for (let i = 0; i < len; i++) a[i] = (Math.random() * 2 - 1) * (1 - i / len) ** 3; }
    rev.buffer = ir; rev.connect(gain(.45, master));
    const duck = gain(1, master, rev);              /* the music makes room for each thump */
    const over = gain(1, duck), back = gain(0, duck);
    const lp = ac.createBiquadFilter(); lp.type = "lowpass"; lp.frequency.value = 420;
    const strings = gain(.6, duck); lp.connect(strings);   /* strings stay under both moods: they carry the transition */
    const plucks = gain(0, over), bells = gain(0, over), lows = gain(.34, over);
    const heart = gain(.8, back), bass = gain(.3, back), keys = gain(.26, back), clock = gain(.05, back);
    /* soft saturation gives the thump overtones that laptop speakers can play */
    const sat = ac.createWaveShaper(), curve = new Float32Array(1025);
    for (let i = 0; i < 1025; i++) curve[i] = Math.tanh((i / 512 - 1) * 2.6);
    sat.curve = curve; sat.connect(gain(.42, master));
    const note = (m, at, dur, vol, type, to, atk = .01) => {
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = type; o.frequency.value = hz(m);
      g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + atk); g.gain.exponentialRampToValueAtTime(.0001, at + dur);
      o.connect(g).connect(to); o.start(at); o.stop(at + dur + .05);
    };
    const drop = (f0, f1, at, dur, vol, to) => {
      const o = ac.createOscillator(), g = ac.createGain();
      o.frequency.setValueAtTime(f0, at); o.frequency.exponentialRampToValueAtTime(f1, at + Math.min(.12, dur));
      g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(vol, at + .004); g.gain.exponentialRampToValueAtTime(.0001, at + dur);
      o.connect(g).connect(to); o.start(at); o.stop(at + dur + .05);
    };
    const chordAt = i => ((i / BAR) | 0) % 4;
    /* strings: rise, hold, and fade under the next chord */
    const swell = (at, c, atk, hold = 8) => CHORDS[c].forEach(m => [-.06, .06].forEach(k => {
      const o = ac.createOscillator(), g = ac.createGain();
      o.type = "sawtooth"; o.frequency.value = hz(m + k);
      g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(.04, at + atk);
      g.gain.setValueAtTime(.04, at + hold); g.gain.linearRampToValueAtTime(0, at + hold + 2.4);
      o.connect(g).connect(lp); o.start(at); o.stop(at + hold + 2.5);
    }));
    const t0 = ac.currentTime + .08;
    let step = from, backstage = false;
    if (from % BAR) swell(t0, chordAt(from), 1, Math.max(1, (BAR - from % BAR) * TICK));    /* picked up mid-chord after a change of page */
    const plan = until => {
      for (; t0 + (step - from) * TICK < until; step++) {
        const at = t0 + (step - from) * TICK, i = step, c = chordAt(i), ch = CHORDS[c], b = i % BAR;
        if (at < ac.currentTime) continue;
        if (b === 0) { swell(at, c, 2.4); note(ROOTS[c], at, 9, .5, "sine", lows, 1.4); }
        if (i % 8 === 0) note(ch[1 + (i / 8 * 3) % 4] + 12, at, 1.6, .3, "triangle", plucks);
        if (i % 32 === 20) note(ch[3] + 24, at, 3, .35, "sine", bells);
        if (i % 8 === 0) drop(92, 42, at, .28, .75, heart);
        if (i % 8 === 2) drop(74, 40, at, .24, .4, heart);
        if (b % 32 === 0) note(ROOTS[c] + 12, at, 4, .5, "triangle", bass, .3);
        if (i % 24 === 12) note(ch[1 + (i / 12 * 2 | 0) % 4], at, 2.6, .42, "triangle", keys);
        if (i % 4 === 2) note(98, at, .05, .3, "square", clock);
      }
    };
    return {
      plan, master,
      now: () => Math.max(from, from + Math.floor((ac.currentTime - t0) / TICK)),
      set(mood, act) {
        const T = ac.currentTime, to = (p, v, k) => p.setTargetAtTime(v, T, k);
        backstage = mood === "backstage";
        to(over.gain, backstage ? 0 : 1, 1.3); to(back.gain, backstage ? 1 : 0, 1.3);
        to(strings.gain, backstage ? .5 : .6, 1.6);
        to(lp.frequency, backstage ? 380 : 480 + act * 420, 1.8);
        to(plucks.gain, act >= 1 ? .32 : .1, 1.4); to(bells.gain, act >= 2 ? .13 : 0, 1.4);
      },
      /* A thump on the next tick: the root of the chord being played, and one note of that chord for this button */
      thump(n) {
        const i = Math.ceil((ac.currentTime + .012 - t0) / TICK), at = t0 + i * TICK, c = chordAt(from + i), root = hz(ROOTS[c]);
        if (i < 0) return;
        drop(root * 2.6, root, at, .55, .9, sat);
        note(ROOTS[c] + 12, at, .5, .32, "triangle", sat, .006);
        note(CHORDS[c][1 + n % 4] + 12, at, 1.1, .1, "triangle", master, .006);
        duck.gain.cancelScheduledValues(at); duck.gain.setTargetAtTime(.55, at, .015); duck.gain.setTargetAtTime(1, at + .1, .16);
      }
    };
  }

  const score = (() => {
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return { thump() {}, follow() {} };
    const mem = { get(k) { try { return sessionStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { sessionStorage.setItem(k, v); } catch (e) {} } };
    const btn = document.createElement("button"), cv = document.createElement("canvas"), label = document.createElement("span"), g = cv.getContext("2d");
    btn.type = "button"; btn.className = "sound"; cv.width = 14; cv.height = 10; cv.setAttribute("aria-hidden", "true");
    btn.append(cv, label); document.body.append(btn);
    let ac, an, bins, eng, timer = 0, want = false, mood = "", act = -1, off = 0;
    const face = () => {
      const on = want && ac && ac.state === "running";
      label.textContent = fr ? (on ? "Couper le son" : "Activer le son") : (on ? "Sound off" : "Sound on");
      btn.setAttribute("aria-label", label.textContent);
      if (!on || still) meter();
    };
    const meter = () => {
      const on = want && ac && ac.state === "running";
      if (on) an.getByteFrequencyData(bins);
      g.clearRect(0, 0, 14, 10);
      let sum = 0;
      for (let x = 0; x < 14; x++) {
        const v = on ? bins[2 + x * 2] / 255 : .1 + .22 * Math.abs(Math.sin(x * .9)); sum += v;
        for (let y = 0; y < 10; y++) if (v * 1.5 - Math.abs(y - 4.5) / 4.5 > bayer(x, y) * .25) { g.fillStyle = on ? "#E8352A" : "#C9A45C"; g.fillRect(x, y, 1, 1); }
      }
      spot.style.setProperty("--glow", on ? Math.min(1, .55 + sum / 14 * .8) : .9);
      if (on && !still) requestAnimationFrame(meter);
    };
    const start = () => {
      clearTimeout(off);
      if (!ac) {
        ac = new AC(); an = ac.createAnalyser(); an.fftSize = 512; an.smoothingTimeConstant = .8; bins = new Uint8Array(an.frequencyBinCount);
        an.connect(ac.destination);
        ac.onstatechange = () => { face(); if (ac.state === "running" && want && !still) requestAnimationFrame(meter); };
      }
      ac.resume();
      if (!eng) {
        eng = makeScore(ac, an, +mem.get("taste-tick") || 0);
        eng.set(mood || "overture", Math.max(0, act));
        timer = setInterval(() => eng.plan(ac.currentTime + 1.2), 200); eng.plan(ac.currentTime + 1.2);
      }
      eng.master.gain.cancelScheduledValues(ac.currentTime);
      eng.master.gain.setTargetAtTime(.8, ac.currentTime, .7);
    };
    const halt = () => {
      if (!eng) return;
      eng.master.gain.cancelScheduledValues(ac.currentTime);
      eng.master.gain.setTargetAtTime(0, ac.currentTime, .15);
      off = setTimeout(() => ac.suspend(), 900);
    };
    const wake = e => { if (want && ac && ac.state !== "running" && !(e.target.closest && e.target.closest(".sound"))) ac.resume(); };
    btn.addEventListener("click", () => {
      want = !(want && ac && ac.state === "running");
      mem.set("taste-sound", want ? "on" : "off");
      want ? start() : halt(); face();
    });
    /* Which mood does the section in the middle of the screen ask for, and how far into the page are we? */
    const follow = () => {
      const bands = [...document.querySelectorAll(".band")];
      const cur = bands.filter(b => b.getBoundingClientRect().top < innerHeight * .55).pop() || bands[0];
      const from = cur && cur.closest("[data-score]"), m = from ? from.dataset.score : "overture";
      const far = scrollY / Math.max(1, document.documentElement.scrollHeight - innerHeight), a = far > .5 ? 2 : far > .08 ? 1 : 0;
      if (m !== mood || a !== act) { mood = m; act = a; if (eng) eng.set(m, a); }
    };
    follow();
    if (mem.get("taste-sound") === "on") { want = true; start(); }
    ["pointerdown", "keydown"].forEach(k => addEventListener(k, wake));
    addEventListener("pagehide", () => { if (eng) { mem.set("taste-tick", eng.now() % (BAR * 4)); ac.suspend(); } });
    addEventListener("pageshow", e => { if (e.persisted && want && ac) ac.resume(); });
    document.addEventListener("visibilitychange", () => { if (want && ac) document.hidden ? ac.suspend() : ac.resume(); });
    face();
    return { follow, thump(n) { if (want && eng && ac.state === "running") eng.thump(n); } };
  })();

  let queued = false;
  const onScroll = () => { if (queued) return; queued = true; requestAnimationFrame(() => { queued = false; dissolve(); score.follow(); }); };
  addEventListener("scroll", onScroll, { passive: true });
  addEventListener("resize", onScroll);
  dissolve();
})();
