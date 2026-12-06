import { fmt } from './hud.js';
import { runlog } from './runlog.js';

const W = 300, H = 90, TOP = 8, BASE = H - 6;

const xOf = (t, total) => (t / Math.max(1, total) * W).toFixed(1);
const yOf = f => (BASE - f * (BASE - TOP)).toFixed(1);

// HP over the run as a faceted area chart: markers for boss arrivals, the closest call and the end of the run.
export function dangerChart(S, outcome) {
  const total = S.t;
  const pts = [...runlog.timeline, [total, Math.max(0, S.hp / S.maxHp)]].sort((a, b) => a[0] - b[0]);
  const line = pts.map(([t, f]) => `${xOf(t, total)},${yOf(f)}`).join(' ');
  const area = `0,${BASE} ${line} ${xOf(total, total)},${BASE}`;
  const bosses = runlog.marks.filter(m => m.kind === 'boss')
    .map(m => `<path class="boss" d="M${xOf(m.t, total)} ${TOP - 4}l5 8h-10z"/>`).join('');
  const { closest } = runlog;
  const call = closest.src
    ? `<circle class="call" cx="${xOf(closest.t, total)}" cy="${yOf(closest.f)}" r="4"><title>${fmt(closest.t)}</title></circle>` : '';
  const end = outcome === 'lose' ? `<path class="end" d="M${W - 6} ${BASE - 10}l6 6-6 6-6-6z"/>` : '';
  return `<svg viewBox="0 0 ${W} ${H}" preserveAspectRatio="none" role="img">
    <polygon class="area" points="${area}"/><polyline class="line" points="${line}"/>
    <line class="floor" x1="0" x2="${W}" y1="${BASE}" y2="${BASE}"/>${bosses}${call}${end}</svg>`;
}
