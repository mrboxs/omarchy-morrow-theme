// Morrow | 119 columns x 39 rows. 240 frames per seamless loop.
// Every visible mark, including the night sky, is a printable ASCII glyph.
function lunaWing() {
  const W = 119, H = 39, X = 59, Y = 119 * 9 / 16 / 39, TAU = 2 * Math.PI;
  const {max, min, abs, round, floor, sin, cos, exp, pow} = Math;
  const cycles = 240, ink = '#1F1A2F', night = '#141121';
  const white = '#FFFAEB', pearl = '#EDE6F2', gold = '#FFE2A7', amber = '#E5B263', lilac = '#DBC1FF',
        amethyst = '#BF9BFF', purple = '#976DDE', blue = '#B8D0FF';
  const clamp = x => min(1, max(0, x)), frac = x => x - floor(x);
  function smooth(a, b, x) {
    const q = clamp((x - a) / (b - a));
    return q * q * (3 - 2 * q)
  }
  function wave(x) {
    return .5 - .5 * cos(TAU * x)
  }
  function hash(i, j) {
    return frac(sin(i * 117.47 + j * 54.13 + 43.2) * 13412.017)
  }
  function bell(x, r) {
    return exp(-x * x / (r * r))
  }
  let grid = [], t = 0;
  function put(x, y, ch, c, a = 1, dx = 0, dy = 0) {
    const u = round(x) + X, v = round(y);
    if (u < 0 || v < 0 || u >= W || v >= H) return;
    const i = u + W * v;
    if (ch === ' ') {
      grid[i] = null;
      return
    }
    if (a < .018) return;
    grid[i] = [ch, c, clamp(a), dx, dy]
  }
  function free(x, y) {
    return !grid[round(y) * W + round(x) + X]
  }
  function mirror(c) {
    const i = '/\\()[]{}<>'.indexOf(c);
    return i < 0 ? c : '/\\()[]{}<>'[i ^ 1]
  }
  function both(x, y, ch, c, a = 1, dx = 0, dy = 0) {
    put(x, y, ch, c, a, dx, dy);
    if (x) put(-x, y, mirror(ch), c, a, -dx, dy)
  }
  function str(x, y, s, c, a = 1) {
    for (let i = 0; i < s.length; i++) put(x + i, y, s[i], c, a)
  }
  function flare(x, y, c, gain, wide = false) {
    if (gain <= .03) return;
    put(x, y, '*', gain > .8 ? white : c, gain);
    for (const s of [-1, 1]) {
      put(x + s, y, '-', c, .91 * gain);
      put(x, y + s, '|', c, .8 * gain);
      if (wide) {
        put(x + s * 2, y, '.', c, gain * .8);
        put(x, y + s * 2, s > 0 ? '\'' : '.', c, gain * .74)
      }
    }
  }
  function word() {
    const w = 'M  O  R  R  O  W', y = 35;
    for (const s of [-1, 1]) {
      put(s * 13, y, '+', gold, .92);
      put(s * 14, y, '-', lilac, .95);
      put(s * 12, y, '-', lilac, .95);
      put(s * 15, y, '-', amethyst, .74);
      put(s * 16, y, '.', amethyst, .7);
      put(s * 19, y, '.', gold, .6)
    }
    for (let i = 0; i < w.length; i++)
      if (w[i] !== ' ') put(-8 + i, y, w[i], pearl, 1, .5, 0)
  }
  function sky() {
    for (let i = 0; i < 154; i++) {
      const s = i % 2 ? 1 : -1, x = s * (4 + floor(53 * hash(i, 1))), y = 1 + floor(33 * hash(i, 2));
      if ((y >= 33 && abs(x) < 23) || (abs(x) < 41 && y < 33)) continue;
      const z = wave(t * (1 + i % 2) + hash(i, 9)), amp = (.13 + .64 * z) * (.45 + .54 * hash(i, 3));
      if (free(x, y))
        put(x, y,
            i % 7 === 0     ? '+' :
                i % 3 === 0 ? '\'' :
                              '.',
            i % 4 === 0     ? gold :
                i % 7 === 0 ? blue :
                              amethyst,
            amp)
    }
    for (const a of [[-49, 12, .05], [48, 23, .62], [53, 32, .28]]) {
      flare(a[0], a[1], a[2] > .5 ? gold : lilac, .17 + .7 * pow(wave(t + a[2]), 4))
    }
  }
  function dust(count, x0, x1, bottom, rise, amp) {
    for (let i = 0; i < count; i++) {
      const s = i % 2 ? 1 : -1, u = frac(t + hash(i, 4)), a = .22 + .77 * hash(i, 3), f = hash(i, 8);
      const x = s * (x0 + (x1 - x0) * hash(i, 1) + amp * sin(u * TAU + f * 8)),
            y = bottom - 5 * f - rise * u;
      if (free(x, y))
        put(x, y,
            i % 5 === 0     ? '+' :
                i % 2 === 0 ? '.' :
                              '*',
            i % 3 ? gold : lilac, wave(u) * a, x - round(x), y - round(y))
    }
  }
  function poly(s) {
    const parts = s.match(/[MCLQZ]|-?(?:\d+\.?\d*|\.\d+)/g);
    const p = [];
    let x = 0, y = 0;
    for (let k = 0; k < parts.length;) {
      const op = parts[k++];
      if (op === 'Z') {
        p.push(p[0]);
        continue
      }
      const a = +parts[k++], b = +parts[k++];
      if (op === 'M' || op === 'L') {
        p.push([x = a, y = b]);
        continue
      }
      const c = +parts[k++], d = +parts[k++], e = op === 'C' ? +parts[k++] : c,
            f = op === 'C' ? +parts[k++] : d;
      for (let i = 1; i <= 48; i++) {
        const q = i / 48, r = 1 - q;
        p.push(
            op === 'C' ?
                [
                  r * r * r * x + 3 * q * r * r * a + 3 * q * q * r * c + q * q * q * e,
                  r * r * r * y + 3 * q * r * r * b + 3 * q * q * r * d + q * q * q * f
                ] :
                [r * r * x + 2 * r * q * a + q * q * c, r * r * y + 2 * r * q * b + q * q * d])
      }
      x = e;
      y = f
    }
    return p
  }
  function inside(p, u, v) {
    let on = false;
    for (let i = 0, j = p.length - 1; i < p.length; j = i++) {
      const a = p[i], b = p[j];
      if ((a[1] > v) !== (b[1] > v) && u < (b[0] - a[0]) * (v - a[1]) / (b[1] - a[1]) + a[0]) on = !on
    }
    return on
  }
  function line(x1, y1, x2, y2, fn) {
    const count = max(1, Math.ceil(2 * max(abs(x2 - x1), abs(y2 - y1))));
    let lx, ly;
    for (let j = 0; j <= count; j++) {
      const q = j / count, x = round(x1 + (x2 - x1) * q), y = round(y1 + (y2 - y1) * q);
      if (x !== lx || y !== ly) fn(x, y, q);
      lx = x;
      ly = y
    }
  }
  function trace(d, fn) {
    const p = poly(d);
    for (let i = 1; i < p.length; i++) {
      const a = p[i - 1], b = p[i], dx = b[0] - a[0], dy = b[1] - a[1], m = dy / (dx || .00001);
      const glyph = abs(m) > .99 ? '|' : abs(m) < .18 ? '-' : abs(m) < .4 ? '~' : m > 0 ? '\\' : '/';
      line(a[0], a[1], b[0], b[1], (x, y, q) => fn(x, y, glyph, (i - 1 + q) / (p.length - 1)))
    }
  }

  function buildMoth() {
    const table = {}, to = (x, y, ch, c, alpha, zone) => {
      if (y >= 0 && x >= 0 && x <= 47) table[y * 50 + x] = [x, y, ch, c, alpha, zone];
    };
    const upper = 'M1 12 C6 8.5 20 6 33 5 Q39 4 42 3 C42 9 39 13 32 15.4 Q24 20 12 18 L2 17 Z';
    const lower =
        'M2 15 C14 15 23 13 29 17 C32 21.5 26 23.5 22 24 C16 25 15 28 18 30 Q20 32 25 32 Q15 34 12 29 C10 25 4 25 2 19 Z';
    const fronts = [poly(lower), poly(upper)];
    for (let l = 0; l < 2; l++) {
      const p = fronts[l];
      for (let y = 3; y <= 33; y++)
        for (let x = 1; x < 43; x++) {
          if (!inside(p, x, y)) continue;
          const r = hash(x, y), b = sin(x * .59 + y * .44),
                dense = l ? (y - 4 + .14 * x) / 12 : (y - 16) / 9;
          const ch = r < .14 ? '+' : r < .36 ? ':' : r < .58 ? '.' : r < .83 ? '\'' : '~';
          to(x, y, ch, b > .46 ? amethyst : purple, .32 + .26 * r + .17 * b + .18 * dense, l);
        }
      trace(l ? upper : lower, (x, y, g, u) => to(x, y, g, l ? lilac : amethyst, .94, l))
    }
    const lines = [
      ['M2 13 C12 9.4 31 8 41 4', gold, .94, 1],
      ['M1 14 Q11 14 18 10 C25 7 30 10 40 6', amethyst, .78, 1],
      ['M3 15 C13 15 20 16 26 14 Q33 12 40 7', purple, .94, 1], ['M7 13 Q16 13 27 16', lilac, .63, 1],
      ['M3 16 Q12 17 19 16.8 C25 16.8 29 15.7 35 13', gold, .73, 1],
      ['M3 17.4 C8 20 11 22 13 27 C16 31 18 32 24 32', lilac, .83, 0],
      ['M4 18 C9 22 16 22 19 20 Q23 19 28 19', amethyst, .85, 0], ['M4 19 Q11 19 18 25', purple, .94, 0],
      ['M6 23 C10 24 12 25 15 28 Q17 31 21 32', gold, .83, 0], ['M5 20 Q15 24.5 27 22', lilac, .83, 0],
      ['M25 6 C31 6 37 6 41 4', pearl, .91, 1], ['M12 10 Q20 8 30 7', gold, .92, 1]
    ];
    for (const [d, c, a, l] of lines) trace(d, (x, y, g) => to(x, y, g, c, a, l));
    for (const [x, y] of [
             [38, 9], [36, 11], [32, 13], [28, 15], [25, 16], [12, 17], [6, 12], [28, 20], [24, 23],
             [14, 28], [17, 31]]) {
      to(x, y, '+', gold, .92, y > 18 ? 0 : 1)
    }
    for (const [cx, cy, rx, ry, l] of [[23, 11, 4.7, 2.5, 1], [18, 20, 3.4, 2.05, 0]]) {
      for (let j = -3; j <= 3; j++)
        for (let i = -5; i <= 5; i++) {
          const r = Math.hypot(i / rx, j / ry);
          if (r > 1.1) continue;
          let ch = r > .91 ? (abs(j) === 0  ? (i > 0 ? ')' : '(') :
                                  i === 0   ? '-' :
                                  i * j < 0 ? '/' :
                                              '\\') :
              r > .67      ? '+' :
              r > .31      ? ' ' :
                             '*';
          if (j === 0 && abs(i) === 1) ch = '-';
          to(cx + i, cy + j, ch, r > .91 ? amethyst : r > .67 ? gold : white, 1, l);
        }
    }
    for (const [x, y, ch] of [
             [32, 5, '_'], [42, 3, '*'], [25, 32, '+'], [18, 20, '*'], [23, 11, '*'], [5, 14, '+'],
             [8, 16, '*']])
      to(x, y, ch, gold, 1, y > 18 ? 0 : 1);
    return Object.values(table)
  }
  let wings;
  function moth() {
    if (!wings) wings = buildMoth();
    // Three wing beats and two outward light sweeps in 12 seconds.
    const beat = wave(3 * t), arc = .5 - .5 * cos(TAU * t), glow = pow(wave(t * 2 + .21), 2),
          phase = frac(2 * t + .31);
    const f = sin(TAU * 3 * t);
    dust(36, 18, 53, 34, 24, 2.8);
    for (const v of wings) {
      const [x, y, ch, col, opacity, z] = v;
      if (x < 2) continue;
      const u = x / 42, tail = smooth(23, 32, y);
      const dx = -x * .14 * pow(beat, 1.7) + tail * (2.05 * sin(TAU * 2 * t + .38 * y) - .85);
      const dy = (z ? 1 : .42) * u * (beat * 1.65 - .56) + .33 * sin(TAU * 2 * t) - .28 * tail * f;
      const path = z ? .05 + .83 * u : .12 + .67 * (y - 15) / 17 + .26 * u;
      const ray = bell(path - phase, .13) * smooth(0, .12, phase) * smooth(1, .86, phase);
      const outline = opacity > .62;
      const c = ray > .76 ? (outline ? white : gold) : ray > .44 ? (outline ? gold : lilac) : col;
      const symbol = ch === ' ' ? ch : ray > .91 && ch === '+' ? '*' : ch;
      both(x, y, symbol, c, min(1, opacity * (.88 + .12 * arc) + ray * .49), dx, dy)
    }
    for (let s = 0; s < 2; s++) {
      const off = .33 * sin(TAU * 2 * t);
      trace(
          s ? 'M1 11 Q4 6 11 4 Q15 3 14 5' : 'M1 11 Q2 7 8 4 L10 3',
          (x, y, ch) => both(x, y, ch, s ? gold : lilac, s ? .86 : .66, .54 * f * x / 12, off))
    }
    const d = .33 * sin(TAU * 2 * t);
    for (const [i, s] of
             ['.', 'Y', '(_)', '/|\\', '\\|/', '<+>', ' | ', '(*)', '/|\\', ' : ', ' | ', ' : ', ' v ']
                 .entries())
      str(-floor(s.length / 2), 9 + i, s, gold, .91);
    for (let j = 0; j < 12; j++) {
      const w = 1 - abs(j - 5.5) / 6;
      if (j > 2 && j < 10) both(1, 10 + j, j % 2 ? '\\' : '/', j < 6 ? lilac : amethyst, .78, d * .18, d)
        put(0, 10 + j,
            j === 1         ? 'o' :
                j === 11    ? 'v' :
                j % 2 === 0 ? '|' :
                              '+',
            w > .5 ? gold : amber, .74 + .24 * w, 0, d)
    }
    flare(0, 15, white, .72 + .28 * glow, true);
    for (const x of [3, 4, 5, 6, 7]) {
      both(x, 15, x === 7 ? '.' : '-', gold, glow * (.94 - .09 * x))
    }
    both(1, 12, '\\', lilac, 1, 0, d);
    for (let u = 0; u < 13; u++) {
      const ph = frac(t + hash(u, 25)), x = (u % 2 ? 1 : -1) * (1 + u * .58 + ph * 3), y = 33 - ph * 10;
      if (free(x, y))
        put(x, y, u % 5 ? '.' : '+', u % 2 ? lilac : gold, wave(ph) * .74, x - round(x), y - round(y))
    }
    flare(0, 4, gold, .5 + .44 * glow)
  }

  function frame(num) {
    grid = new Array(W * H);
    t = ((num % cycles) + cycles) % cycles / cycles;
    sky();
    moth();
    word();
    return grid
  }
  function paint(ctx, w, h, n) {
    const cells = frame(n);
    const pitch = Math.min(w / W, h / (H * Y)), dy = pitch * Y, px = pitch * 1.6;
    const x0 = (w - (W - 1) * pitch) / 2, y0 = (h - (H - 1) * dy) / 2;
    ctx.globalAlpha = 1;
    ctx.fillStyle = night;
    ctx.fillRect(0, 0, w, h);
    const b = ctx.createRadialGradient(w * .5, h * .442, 1, w * .5, h * .442, w * .52);
    b.addColorStop(0, '#29203D');
    b.addColorStop(.53, ink);
    b.addColorStop(1, night);
    ctx.fillStyle = b;
    ctx.fillRect(0, 0, w, h);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font = 'bold ' + (Math.max(2, Math.round(px))) +
        'px \'JetBrainsMono Nerd Font\', \'JetBrains Mono\', \'DejaVu Sans Mono\', monospace';
    for (let i = 0; i < cells.length; i++) {
      const v = cells[i];
      if (!v || v[0] === ' ') continue;
      const x = x0 + (i % W + v[3]) * pitch, y = y0 + (floor(i / W) + v[4]) * dy;
      ctx.fillStyle = v[1];
      ctx.globalAlpha = v[2];
      ctx.fillText(v[0], x, y)
    }
    ctx.globalAlpha = 1
  }
  return {
    frame: frame, paint: paint, columns: W, rows: H, frames: cycles
  }
}
