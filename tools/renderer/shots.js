// Plan-driven Paper Atlas renderer (v1). Reads src/plan.js, written by tools/build_from_plan.py.
import { ctx, W, H, TAU, clamp, lerp, seg, eo, eio, eob, rnd, circle, line } from './core/lib.js';
import { L } from './core/timing.js';
import * as K from './core/kit.js';
import PLAN from './plan.js';
const { P, cut, P_rr, P_poly, P_circ } = K;

const CX = 540, FONT = 'Caladea';
const pop = (lt, a, b) => eob(seg(lt, a, b));

function fitSize(txt, maxW, size) {
  ctx.font = `900 ${size}px ${FONT}`;
  const w = ctx.measureText(txt).width;
  return w > maxW ? Math.max(24, Math.floor(size * maxW / w)) : size;
}
function big(txt, x, y, size, col, a, rot = 0, maxW = 940) {
  if (!(a > 0)) return;
  txt = String(txt); const sz = fitSize(txt, maxW, size);
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(a, a);
  ctx.font = `900 ${sz}px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle';
  ctx.lineJoin = 'round'; ctx.lineWidth = sz * 0.06; ctx.strokeStyle = P.edge; ctx.strokeText(txt, 0, 0);
  ctx.fillStyle = col; ctx.fillText(txt, 0, 0); ctx.restore();
}
const slip = (txt, x, y, a, rot = -0.02, size = 56) => {
  if (!txt || !(a > 0)) return; txt = String(txt);
  K.slip(txt, x, y, a, rot, Math.max(22, Math.min(size, Math.floor(920 / (txt.length * 0.62)))));
};
const rib = (txt, x, y, a, size = 100) => {
  if (!txt || !(a > 0)) return; txt = String(txt);
  K.ribbon(txt, x, y, a, Math.max(26, Math.min(size, Math.floor(900 / (txt.length * 0.66)))));
};

function bg(name, seed, t) {
  if (name === 'night') {
    ctx.fillStyle = '#243049'; ctx.fillRect(-300, -300, W + 600, H + 600);
    for (let i = 0; i < 24; i++) circle(rnd(i + seed) * W, 60 + rnd(i + 9) * 1000, 3 + rnd(i + 3) * 5, '#F4EBCB');
    return;
  }
  if (name === 'sea') {
    ctx.fillStyle = '#8FC4C6'; ctx.fillRect(-300, -300, W + 600, H + 600);
    for (let k = 0; k < 4; k++) {
      const y0 = 160 + k * 300;
      cut(() => { ctx.beginPath(); ctx.moveTo(-300, y0); for (let x = -300; x <= W + 300; x += 60) ctx.lineTo(x, y0 + Math.sin(x * 0.012 + k * 2 + t * 0.8) * 26); ctx.lineTo(W + 300, y0 + 700); ctx.lineTo(-300, y0 + 700); ctx.closePath(); }, k % 2 ? '#8FC4C6' : '#7DB3B7', { shadow: 0.25, edge: 0 });
    }
    return;
  }
  K.parchment(seed);
  if (name === 'sky') { ctx.fillStyle = P.sky; ctx.fillRect(-300, -300, W + 600, 1250); cut(P_rr(-300, 950, W + 600, 1400, 0), P.sepia, { shadow: 0, edge: 0 }); }
  else if (name === 'warm') { ctx.fillStyle = 'rgba(214,150,90,0.35)'; ctx.fillRect(-300, -300, W + 600, H + 600); }
}

function icon(name, x, y, s, t, a) {
  if (!name || !(a > 0)) return;
  const o = { shadow: 0.5, edge: 4 };
  ctx.save(); ctx.translate(x, y); ctx.scale(s * a, s * a); ctx.lineCap = 'round';
  if (name === 'sun') {
    for (let i = 0; i < 10; i++) { const an = i / 10 * TAU + t * 0.4; line([[Math.cos(an) * 70, Math.sin(an) * 70], [Math.cos(an) * 105, Math.sin(an) * 105]], '#E9B64A', 14); }
    cut(P_circ(0, 0, 58), '#EFC66A', o);
  } else if (name === 'moon') {
    cut(P_circ(0, 0, 70), '#F2DFA0', o); circle(-20, -15, 14, '#D9C37E'); circle(24, 18, 10, '#D9C37E'); circle(10, -34, 8, '#D9C37E');
  } else if (name === 'cloud') {
    cut(P_circ(-42, 10, 40), '#C9D3E0', o); cut(P_circ(44, 10, 42), '#C9D3E0', o); cut(P_circ(0, -16, 52), '#DDE4EE', o); cut(P_rr(-82, 10, 170, 42, 20), '#DDE4EE', o);
  } else if (name === 'bolt') {
    cut(P_poly([[12, -100], [-50, 10], [-4, 10], [-26, 100], [56, -20], [8, -20]]), '#F2C14E', o);
  } else if (name === 'drop') {
    cut(P_circ(0, 25, 50), '#6FA8DC', o); cut(P_poly([[0, -90], [44, 5], [-44, 5]]), '#6FA8DC', { shadow: 0, edge: 0 });
  } else if (name === 'star') {
    const pts = []; for (let i = 0; i < 10; i++) { const r = i % 2 ? 40 : 90, an = -Math.PI / 2 + i * Math.PI / 5; pts.push([Math.cos(an) * r, Math.sin(an) * r]); }
    cut(P_poly(pts), '#F2C14E', o);
  } else if (name === 'check') {
    line([[-60, 0], [-15, 45], [65, -50]], P.forest, 28);
  } else if (name === 'cross') {
    line([[-55, -55], [55, 55]], P.crimson, 28); line([[55, -55], [-55, 55]], P.crimson, 28);
  } else if (name === 'arrow') {
    cut(P_poly([[-80, -25], [10, -25], [10, -70], [90, 0], [10, 70], [10, 25], [-80, 25]]), P.crimson, o);
  }
  ctx.restore();
}

const SC = {
  title(sc, lt) {
    rib(sc.text, CX, 520, pop(lt, 0.1, 0.5), 110);
    slip(sc.sub, CX, 720, pop(lt, 0.6, 0.9), 0.02, 54);
  },
  stat(sc, lt) {
    big(sc.value, CX, 620, 300, P.crimson, pop(lt, 0.15, 0.5), -0.03);
    slip(sc.label, CX, 900, pop(lt, 0.7, 1.0), 0.02, 56);
  },
  question(sc, lt, d, t) {
    big('?', CX, 560, 640, P.crimson, pop(lt, 0.1, 0.45), -0.08 + Math.sin(t * 5) * 0.03);
    slip(sc.text, CX, 1000, pop(lt, 0.5, 0.8), -0.03, 64);
  },
  seal(sc, lt, d) {
    const a = pop(lt, Math.max(0.3, d - 1.2), Math.max(0.6, d - 0.9));
    K.seal(CX, 620, a * 1.2, String(sc.text || 'W').slice(0, 2));
    slip(sc.label, CX, 900, pop(lt, 0.4, 0.7), 0.02, 56);
  },
  timeline(sc, lt, d) {
    const pts = (sc.points || ['0', '1']).map(String).slice(0, 5); const n = Math.max(2, pts.length);
    const p = eio(clamp((lt - 0.2) / Math.max(0.8, d * 0.75)));
    K.timeline(pts, 130, 760, 820, p, Math.min(n - 1, Math.floor(p * (n - 0.01))));
    slip(sc.label, CX, 420, pop(lt, 0.15, 0.45), -0.02, 52);
  },
  bars(sc, lt) {
    const it = (sc.items || []).slice(0, 4); const max = Math.max(1, ...it.map((x) => +x.value || 0));
    const cols = ['#B7714F', P.forest, '#7FB3D5', P.crimson];
    slip(sc.label, CX, 260, pop(lt, 0.1, 0.4), -0.02, 48);
    it.forEach((x, i) => {
      const a = eo(seg(lt, 0.3 + i * 0.5, 1.3 + i * 0.5)), y = 430 + i * 200;
      K.label(String(x.label), CX, y - 40, 44);
      cut(P_rr(130, y, 820, 100, 16), P.parchDark, { shadow: 0.3, edge: 3 });
      cut(P_rr(130, y, Math.max(40, 820 * ((+x.value || 0) / max) * a), 100, 16), cols[i % 4], { shadow: 0.6, edge: 4 });
      if (a > 0.9) K.label(`${x.value}${sc.unit ? ' ' + sc.unit : ''}`, CX, y + 52, 40, P.ink);
    });
  },
  dots(sc, lt, d) {
    const n = Math.max(0, Math.min(100, Math.round(+sc.crossed || 0)));
    const order = Array.from({ length: 100 }, (_, i) => i).sort((a, b) => rnd(a * 5 + 1) - rnd(b * 5 + 1));
    const rank = new Array(100); order.forEach((idx, r) => { rank[idx] = r; });
    slip(sc.label, CX, 250, pop(lt, 0.1, 0.4), -0.02, 50);
    const span = Math.min(2.2, Math.max(0.8, d - 1.6));
    for (let i = 0; i < 100; i++) {
      const x = 140 + (i % 10) * 88, y = 400 + Math.floor(i / 10) * 88;
      const gone = rank[i] < n && lt > 0.7 + (rank[i] / Math.max(1, n)) * span;
      circle(x, y, 32, gone ? '#8A8277' : '#E9B64A');
      if (gone) { line([[x - 14, y - 14], [x + 14, y + 14]], P.crimson, 6); line([[x + 14, y - 14], [x - 14, y + 14]], P.crimson, 6); }
    }
    slip(`${n} OUT OF 100`, CX, 335, pop(lt, 0.8 + span, 1.1 + span), 0.02, 46);
  },
  steps(sc, lt) {
    (sc.items || []).slice(0, 4).forEach((s, i) => {
      const a = pop(lt, 0.3 + i * 0.45, 0.6 + i * 0.45); if (!(a > 0)) return;
      ctx.save(); ctx.translate(CX, 480 + i * 190); ctx.scale(a, a);
      cut(P_rr(-420, -80, 840, 160, 26), '#F7EFDC', { shadow: 0.8, edge: 5 });
      circle(-330, 0, 52, P.crimson);
      ctx.font = `900 60px ${FONT}`; ctx.textAlign = 'center'; ctx.textBaseline = 'middle'; ctx.fillStyle = '#F7EFDC'; ctx.fillText(String(i + 1), -330, 4);
      const txt = String(s), sz = fitSize(txt, 600, 54);
      ctx.font = `900 ${sz}px ${FONT}`; ctx.textAlign = 'left'; ctx.fillStyle = P.ink; ctx.fillText(txt, -250, 4);
      ctx.restore();
    });
  },
  list(sc, lt) {
    (sc.items || []).slice(0, 4).forEach((s, i) => slip(s, CX, 430 + i * 190, pop(lt, 0.3 + i * 0.45, 0.6 + i * 0.45), i % 2 ? 0.03 : -0.03, 60));
  },
};

export function buildShots() {
  const S = [], CUES = [];
  const cue = (t, type, o = {}) => CUES.push({ t: +t.toFixed(3), type, ...o });
  const cutAt = (i) => (i === 0 ? 0 : L(i) - 0.08);
  PLAN.lines.forEach((ln, i) => {
    const sc = ln.scene || {}, st = cutAt(i);
    S.push({
      id: 'S' + String(i + 1).padStart(2, '0'), at: st, cam: [CX, 900], zoom: 0.08, note: sc.type || 'fallback',
      draw(lt, d, t) {
        const tf = ctx.getTransform();
        try {
          bg(sc.bg, i, t);
          if (sc.type === 'title') SC.title(sc, lt, d, t);
          else if (SC[sc.type]) SC[sc.type](sc, lt, d, t);
          else slip(ln.text, CX, 700, pop(lt, 0.1, 0.4), -0.02, 54);
          icon(sc.icon, 900, 210, 0.8, t, pop(lt, 0.2, 0.5));
        } catch (e) {
          ctx.setTransform(tf); ctx.globalAlpha = 1;
          console.log('scene error', i, sc.type, e && e.message);
          K.parchment(i); slip(ln.text, CX, 700, 1, -0.02, 50);
        }
      },
    });
    cue(st, 'whoosh');
    const n = Math.min(4, (sc.items || []).length);
    if (sc.type === 'steps' || sc.type === 'list') for (let k = 0; k < n; k++) cue(st + 0.3 + k * 0.45, 'pop', { gain: 0.5 });
    else if (sc.type === 'bars') for (let k = 0; k < n; k++) cue(st + 0.3 + k * 0.5, 'slide', { dur: 0.8, gain: 0.4 });
    else if (sc.type === 'dots') [0.8, 1.6, 2.4].forEach((x) => cue(st + x, 'tock'));
    else if (sc.type === 'timeline') cue(st + 0.2, 'slide', { dur: 2.5, gain: 0.4 });
    else cue(st + 0.15, 'pop', { gain: 0.6 });
  });
  return { shots: S, cues: CUES };
}
