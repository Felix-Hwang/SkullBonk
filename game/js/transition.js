// Iris wipe between full screens: the colour circle grows to cover, `mid` runs hidden, then it shrinks away.
const reduced = matchMedia('(prefers-reduced-motion: reduce)');
let busy = false;

// The timer is a fallback for throttled tabs, where animations may never report finished.
async function play(el, frames, duration) {
  const anim = el.animate(frames, { duration, easing: 'cubic-bezier(.65, 0, .35, 1)', fill: 'forwards' });
  await Promise.race([anim.finished, new Promise(r => setTimeout(r, duration + 120))]);
  anim.finish();
}

export async function wipe(mid) {
  if (busy) { mid(); return; }
  busy = true;
  const el = document.getElementById('wipe');
  const cover = reduced.matches
    ? [{ opacity: 0, clipPath: 'circle(150% at 50% 50%)' }, { opacity: 1, clipPath: 'circle(150% at 50% 50%)' }]
    : [{ clipPath: 'circle(0% at 50% 50%)' }, { clipPath: 'circle(75% at 50% 50%)' }];
  await play(el, cover, 380);
  mid();
  await new Promise(r => setTimeout(r, 60));
  await play(el, [...cover].reverse(), 380);
  busy = false;
}
