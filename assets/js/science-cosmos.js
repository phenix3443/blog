(() => {
  if (typeof window === 'undefined' || !document.body) return;

  const DISCIPLINES = [
    { hue: 196, serif: false, items: ['0101', '10110', '0xFF', 'O(n log n)', 'λx.x', 'Q·Kᵀ/√d', 'SHA-256', '001011'] },
    { hue: 262, serif: false, items: ['e^{iπ}+1=0', '∑', '∫', '∇f(x)', '∀x∈S', 'ζ(s)', 'φ=1.618', 'det(A)'] },
    { hue: 42,  serif: false, items: ['E=mc²', 'iħ∂ψ/∂t=Ĥψ', 'Δx·Δp≥ħ/2', 'S=k·ln W', '∇×B=μ₀J', 'F=Gm₁m₂/r²'] },
    { hue: 156, serif: false, items: ['C₆H₆', 'ΔG=ΔH-TΔS', 'PV=nRT', 'H₂O', 'pH=-lg[H⁺]', 'ATP→ADP', 'CO₂'] },
    { hue: 346, serif: false, items: ['A-T / G-C', "5'→3'", 'DNA→RNA', 'mRNA', 'CRISPR', 'α-helix', 'tRNA'] },
    {
      hue: 28,
      serif: true,
      items: [
        '星垂平野阔', '月涌大江流', '满船清梦压星河', '手可摘星辰',
        '卧看牵牛织女星', '长风破浪会有时', '寄蜉蝣于天地', '渺沧海之一粟',
        '行到水穷处', '坐看云起时', '醉后不知天在水', '格物致知', '道法自然',
      ],
    },
  ];

  const ARMS = 3;
  const STAR_HUES = [196, 262, 42, 156, 346, 215];
  const isArticle = Boolean(document.querySelector('.page.single'));
  const layerScale = isArticle ? 0.52 : 1;
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  const canvas = document.createElement('canvas');
  canvas.className = 'science-cosmos-canvas';
  canvas.setAttribute('aria-hidden', 'true');
  document.body.prepend(canvas);

  const ctx = canvas.getContext('2d');
  if (!ctx) return;

  let width = 0;
  let height = 0;
  let cx = 0;
  let cy = 0;
  let maxR = 600;
  let dpr = 1;
  let stars = [];
  let glyphs = [];
  let constellations = [];
  let molecules = [];
  let helices = [];
  let t = 0;
  let rafId = null;

  const rand = (n) => Math.random() * n;

  function isDarkMode() {
    const mode = document.documentElement.dataset.themeMode;
    if (mode === 'dark') return true;
    if (mode === 'light') return false;
    return window.matchMedia('(prefers-color-scheme: dark)').matches;
  }

  // 按天文星等分布生成大小不一的光点（70% 细星、22% 中星、8% 亮星）
  function pickStarRadius() {
    const roll = Math.random();
    if (roll < 0.70) return 0.55 + Math.random() * 0.75;
    if (roll < 0.92) return 1.45 + Math.random() * 1.15;
    return 2.8 + Math.random() * 1.5;
  }

  function createStar() {
    const arm = Math.floor(rand(ARMS));
    const rNorm = Math.pow(Math.random(), 0.72);
    const r = 24 + rNorm * maxR;
    const baseAngle =
      (arm / ARMS) * Math.PI * 2 +
      rNorm * 3.1 +
      (Math.random() - 0.5) * (0.45 + rNorm * 0.65);
    const radius = pickStarRadius();
    return {
      r,
      rNorm,
      angle: baseAngle,
      omega: 0.00048 + (1 - rNorm) * 0.00115,
      radius,
      bright: radius >= 2.8,
      hue: STAR_HUES[Math.floor(rand(STAR_HUES.length))],
      phase: rand(Math.PI * 2),
      twinkle: 0.014 + rand(0.026),
    };
  }

  function createGlyph() {
    const arm = Math.floor(rand(ARMS));
    const rNorm = 0.14 + Math.pow(Math.random(), 0.78) * 0.86;
    const r = rNorm * maxR;
    const baseAngle =
      (arm / ARMS) * Math.PI * 2 +
      rNorm * 3.0 +
      (Math.random() - 0.5) * (0.55 + rNorm * 0.55);
    const d = DISCIPLINES[Math.floor(rand(DISCIPLINES.length))];
    return {
      r,
      rNorm,
      angle: baseAngle,
      omega: 0.00034 + (1 - rNorm) * 0.00085,
      size: (d.serif ? 12 : 11) + Math.floor(rand(6)),
      hue: d.hue,
      serif: d.serif,
      text: d.items[Math.floor(rand(d.items.length))],
      phase: rand(Math.PI * 2),
      blinkSpeed: 0.012 + rand(0.028),
    };
  }

  function createMolecule() {
    const kinds = ['benzene', 'naphthalene', 'tri', 'chain'];
    return {
      x: rand(width),
      y: rand(height),
      vx: (Math.random() - 0.5) * 0.24,
      vy: (Math.random() - 0.5) * 0.22,
      rot: rand(Math.PI * 2),
      vrot: (Math.random() - 0.5) * 0.0022,
      r: 18 + rand(14),
      kind: kinds[Math.floor(rand(kinds.length))],
      phase: rand(Math.PI * 2),
      blinkSpeed: 0.008 + rand(0.012),
    };
  }

  function createHelix() {
    return {
      x: rand(width),
      y: rand(height),
      vx: (Math.random() - 0.5) * 0.22,
      vy: (Math.random() - 0.5) * 0.18,
      rot: (Math.random() - 0.5) * 1.1,
      vrot: (Math.random() - 0.5) * 0.0009,
      len: 140 + rand(90),
      amp: 13 + rand(7),
      phase: rand(Math.PI * 2),
      blinkSpeed: 0.009 + rand(0.012),
    };
  }

  function buildConstellations() {
    const count = width < 640 ? 2 : 3;
    constellations = Array.from({ length: count }, () => ({
      x: rand(width),
      y: rand(height),
      vx: (Math.random() - 0.5) * 0.2,
      vy: (Math.random() - 0.5) * 0.16,
      rot: rand(Math.PI * 2),
      vrot: (Math.random() - 0.5) * 0.001,
      phase: rand(Math.PI * 2),
      blinkSpeed: 0.009 + rand(0.012),
      pts: Array.from({ length: 5 }, (_, idx) => ({
        x: (idx - 2) * 32 + (Math.random() - 0.5) * 28,
        y: (Math.random() - 0.5) * 68,
        r: 1.4 + Math.random() * 2.2,
      })),
    }));
  }

  function drawScientificBackdrop(dark) {
    const lineStroke = dark
      ? `rgba(148, 163, 184, ${(0.13 * layerScale).toFixed(3)})`
      : `rgba(71, 85, 105, ${(0.11 * layerScale).toFixed(3)})`;
    const accentStroke = dark
      ? `rgba(125, 211, 252, ${(0.16 * layerScale).toFixed(3)})`
      : `rgba(79, 70, 229, ${(0.12 * layerScale).toFixed(3)})`;

    ctx.save();
    ctx.lineWidth = 1;

    // 1. 缓缓旋动的残缺天文星轨弧线 + 端点短刻度 + 游标星点
    const minDim = Math.min(width, height);
    const arcs = [
      { rx: minDim * 0.44, ry: minDim * 0.27, rot: -0.22, rotSpeed: 0.00028, start: -0.55, end: 0.95, dash: [3, 6], node: 2.0, speed: 0.0022 },
      { rx: minDim * 0.64, ry: minDim * 0.39, rot: -0.17, rotSpeed: -0.0002, start: 2.35, end: 3.95, dash: [], node: 3.1, speed: -0.0015 },
      { rx: minDim * 0.84, ry: minDim * 0.51, rot: -0.13, rotSpeed: 0.00015, start: 0.35, end: 1.55, dash: [2, 9], node: 0, speed: 0 },
      { rx: minDim * 0.84, ry: minDim * 0.51, rot: -0.13, rotSpeed: 0.00015, start: 3.55, end: 4.65, dash: [2, 9], node: 0, speed: 0 },
    ];
    for (const a of arcs) {
      ctx.save();
      ctx.translate(cx, cy);
      ctx.rotate(a.rot + t * a.rotSpeed);
      ctx.setLineDash(a.dash);
      ctx.strokeStyle = lineStroke;
      ctx.beginPath();
      ctx.ellipse(0, 0, a.rx, a.ry, 0, a.start, a.end);
      ctx.stroke();
      ctx.setLineDash([]);
      for (const ang of [a.start, a.end]) {
        ctx.beginPath();
        ctx.moveTo(Math.cos(ang) * (a.rx - 4), Math.sin(ang) * (a.ry - 4));
        ctx.lineTo(Math.cos(ang) * (a.rx + 4), Math.sin(ang) * (a.ry + 4));
        ctx.stroke();
      }
      if (a.node > 0) {
        const prog = (0.5 + 0.5 * Math.sin(t * a.speed)) * (a.end - a.start);
        const ang = a.start + prog;
        ctx.beginPath();
        ctx.arc(Math.cos(ang) * a.rx, Math.sin(ang) * a.ry, a.node, 0, Math.PI * 2);
        ctx.fillStyle = accentStroke;
        ctx.fill();
      }
      ctx.restore();
    }
    ctx.setLineDash([]);

    // 2. 漂移自转的化学有机分子式（苯环 / 萘双环 / 三环 / 支链）
    const drawHex = (hx, hy, r, withInner) => {
      ctx.beginPath();
      for (let k = 0; k < 6; k++) {
        const ang = (Math.PI / 3) * k - Math.PI / 6;
        const px = hx + Math.cos(ang) * r;
        const py = hy + Math.sin(ang) * r;
        if (k === 0) ctx.moveTo(px, py);
        else ctx.lineTo(px, py);
      }
      ctx.closePath();
      ctx.stroke();
      if (withInner) {
        ctx.beginPath();
        ctx.arc(hx, hy, r * 0.56, 0, Math.PI * 2);
        ctx.stroke();
      }
    };
    for (const m of molecules) {
      if (!reducedMotion) {
        m.x += m.vx;
        m.y += m.vy;
        m.rot += m.vrot;
        if (m.x < -120) m.x = width + 120;
        if (m.x > width + 120) m.x = -120;
        if (m.y < -120) m.y = height + 120;
        if (m.y > height + 120) m.y = -120;
      }
      const wave = 0.45 + 0.55 * Math.sin(t * m.blinkSpeed + m.phase);
      const ma = (dark ? 0.22 : 0.17) * layerScale * wave;
      ctx.save();
      ctx.translate(m.x, m.y);
      ctx.rotate(m.rot);
      ctx.strokeStyle = dark
        ? `rgba(52, 211, 153, ${ma.toFixed(3)})`
        : `rgba(16, 185, 129, ${ma.toFixed(3)})`;
      const s = m.r * Math.sqrt(3);
      drawHex(0, 0, m.r, true);
      if (m.kind === 'naphthalene' || m.kind === 'tri') {
        drawHex(s, 0, m.r, false);
      }
      if (m.kind === 'tri') {
        drawHex(s * 0.5, -m.r * 1.5, m.r, false);
      }
      if (m.kind === 'chain') {
        ctx.beginPath();
        ctx.moveTo(m.r * 0.87, -m.r * 0.5);
        ctx.lineTo(m.r * 1.65, -m.r * 0.95);
        ctx.lineTo(m.r * 2.35, -m.r * 0.45);
        ctx.stroke();
      }
      ctx.restore();
    }

    // 3. 漂移游动的生物 DNA 双螺旋与碱基对横梯
    for (const h of helices) {
      if (!reducedMotion) {
        h.x += h.vx;
        h.y += h.vy;
        h.rot += h.vrot;
        if (h.x < -160) h.x = width + 160;
        if (h.x > width + 160) h.x = -160;
        if (h.y < -160) h.y = height + 160;
        if (h.y > height + 160) h.y = -160;
      }
      const wave = 0.42 + 0.58 * Math.sin(t * h.blinkSpeed + h.phase);
      const ha = (dark ? 0.22 : 0.16) * layerScale * wave;
      ctx.save();
      ctx.translate(h.x, h.y);
      ctx.rotate(h.rot);
      ctx.strokeStyle = dark
        ? `rgba(251, 113, 133, ${ha.toFixed(3)})`
        : `rgba(225, 29, 72, ${ha.toFixed(3)})`;
      const half = h.len * 0.5;
      for (let strand = 0; strand < 2; strand++) {
        ctx.beginPath();
        for (let y = -half; y <= half; y += 6) {
          const ph = y * 0.032 + t * 0.016 + h.phase + strand * Math.PI;
          const x = Math.sin(ph) * h.amp;
          if (y === -half) ctx.moveTo(x, y);
          else ctx.lineTo(x, y);
        }
        ctx.stroke();
      }
      for (let y = -half + 12; y < half - 8; y += 18) {
        const ph = y * 0.032 + t * 0.016 + h.phase;
        ctx.beginPath();
        ctx.moveTo(Math.sin(ph) * h.amp, y);
        ctx.lineTo(Math.sin(ph + Math.PI) * h.amp, y);
        ctx.stroke();
      }
      ctx.restore();
    }

    // 4. 缓缓漂移自转的星座连线与大小错落节点
    for (const c of constellations) {
      if (!reducedMotion) {
        c.x += c.vx;
        c.y += c.vy;
        c.rot += c.vrot;
        if (c.x < -140) c.x = width + 140;
        if (c.x > width + 140) c.x = -140;
        if (c.y < -140) c.y = height + 140;
        if (c.y > height + 140) c.y = -140;
      }
      const wave = 0.45 + 0.55 * Math.sin(t * c.blinkSpeed + c.phase);
      const ca = (dark ? 0.22 : 0.16) * layerScale * wave;
      const cColor = dark
        ? `rgba(125, 211, 252, ${ca.toFixed(3)})`
        : `rgba(79, 70, 229, ${ca.toFixed(3)})`;
      ctx.save();
      ctx.translate(c.x, c.y);
      ctx.rotate(c.rot);
      ctx.strokeStyle = cColor;
      ctx.fillStyle = cColor;
      ctx.beginPath();
      c.pts.forEach((p, idx) => (idx === 0 ? ctx.moveTo(p.x, p.y) : ctx.lineTo(p.x, p.y)));
      ctx.stroke();
      for (const p of c.pts) {
        ctx.beginPath();
        ctx.arc(p.x, p.y, p.r, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.restore();
    }

    ctx.restore();
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    cx = width * 0.5;
    cy = height * 0.46;
    maxR = Math.hypot(width, height) * 0.56;
    canvas.width = width * dpr;
    canvas.height = height * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);

    const starCount = width < 640 ? 90 : 165;
    const glyphCount = width < 640 ? 34 : 68;
    const molCount = width < 640 ? 2 : 4;
    const helixCount = width < 640 ? 1 : 3;
    stars = Array.from({ length: starCount }, createStar);
    glyphs = Array.from({ length: glyphCount }, createGlyph);
    molecules = Array.from({ length: molCount }, createMolecule);
    helices = Array.from({ length: helixCount }, createHelix);
    buildConstellations();
  }

  function renderFrame() {
    const dark = isDarkMode();
    if (!reducedMotion) t += 1;
    ctx.clearRect(0, 0, width, height);

    drawScientificBackdrop(dark);

    const tiltY = 0.64;

    for (const s of stars) {
      if (!reducedMotion) s.angle += s.omega * 0.6;
      const x = cx + Math.cos(s.angle) * s.r;
      const y = cy + Math.sin(s.angle) * s.r * tiltY;
      const tw = 0.42 + 0.58 * Math.sin(t * s.twinkle + s.phase);
      const a = (dark ? 0.64 : 0.36) * layerScale * tw * (1 - s.rNorm * 0.32);
      const color = `hsla(${s.hue}, 78%, ${dark ? 82 : 44}%, ${a.toFixed(3)})`;
      ctx.beginPath();
      ctx.arc(x, y, s.radius, 0, Math.PI * 2);
      ctx.fillStyle = color;
      ctx.fill();
      // 亮星峰值时叠加极细十字星芒
      if (s.bright && tw > 0.78) {
        const arm = s.radius * 2.1;
        ctx.strokeStyle = color;
        ctx.lineWidth = 0.8;
        ctx.beginPath();
        ctx.moveTo(x - arm, y);
        ctx.lineTo(x + arm, y);
        ctx.moveTo(x, y - arm);
        ctx.lineTo(x, y + arm);
        ctx.stroke();
      }
    }

    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    for (const g of glyphs) {
      if (!reducedMotion) g.angle += g.omega * 0.6;
      const x = cx + Math.cos(g.angle) * g.r;
      const y = cy + Math.sin(g.angle) * g.r * tiltY;
      const wave = 0.5 + 0.5 * Math.sin(t * g.blinkSpeed + g.phase);
      const blink = Math.pow(wave, 2.2);
      const a = 0.38 * layerScale * blink * (1 - g.rNorm * 0.2);
      if (a < 0.015) continue;
      const fontFamily = g.serif
        ? '"Songti SC", "Noto Serif SC", "STSong", Georgia, serif'
        : 'ui-monospace, SFMono-Regular, Menlo, Consolas, monospace';
      ctx.font = `500 ${g.size}px ${fontFamily}`;
      ctx.fillStyle = `hsla(${g.hue}, ${dark ? 82 : 72}%, ${dark ? 74 : 42}%, ${Math.min(0.82, a).toFixed(3)})`;
      ctx.fillText(g.text, Math.round(x), Math.round(y));
    }
  }

  function loop() {
    if (document.hidden) {
      rafId = null;
      return;
    }
    renderFrame();
    if (!reducedMotion) {
      rafId = requestAnimationFrame(loop);
    }
  }

  resize();
  loop();

  window.addEventListener('resize', () => {
    resize();
    if (reducedMotion) renderFrame();
  });

  document.addEventListener('visibilitychange', () => {
    if (!document.hidden && !reducedMotion && rafId === null) {
      rafId = requestAnimationFrame(loop);
    }
  });
})();
