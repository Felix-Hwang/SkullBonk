const STEP = 0.6, FROM = 3;
const POP = [{ scale: 1.6, opacity: 0 }, { scale: 1, opacity: 1 }];

// 3-2-1 overlay shown after leaving the pause menu; onDone runs when it reaches zero.
export function createCountdown(el, onDone) {
  let left = 0, shown = 0;

  const show = n => {
    if (n === shown) return;
    shown = n;
    el.textContent = n;
    el.animate(POP, { duration: 220, easing: 'ease-out' });
  };

  return {
    get active() { return left > 0; },
    start() {
      left = STEP * FROM;
      shown = 0;
      el.classList.remove('hidden');
      show(FROM);
    },
    cancel() {
      left = 0;
      shown = 0;
      el.classList.add('hidden');
    },
    tick(dt) {
      if (left <= 0) return;
      left -= dt;
      if (left > 0) { show(Math.ceil(left / STEP)); return; }
      this.cancel();
      onDone();
    },
  };
}
