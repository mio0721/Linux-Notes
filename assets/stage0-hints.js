(() => {
  if (!document.body.classList.contains('stage0-hints')) return;
  const hints = [...document.querySelectorAll('.explanation-hint')];
  const timers = new WeakMap();
  function close(hint) {
    clearTimeout(timers.get(hint));
    hint.classList.remove('is-previewing', 'is-open');
  }
  function place(hint) {
    const card = hint.querySelector('.explanation-hint-text');
    const button = hint.querySelector('button');
    if (!card || !button || getComputedStyle(card).display === 'none') return;
    const rect = button.getBoundingClientRect();
    const vw = document.documentElement.clientWidth;
    const vh = window.innerHeight;
    if (rect.bottom < 0 || rect.top > vh) { close(hint); return; }
    const margin = 12;
    card.style.maxHeight = `${Math.max(80, Math.min(480, vh - margin * 2))}px`;
    const box = card.getBoundingClientRect();
    const left = Math.max(margin, Math.min(rect.left - 8, vw - box.width - margin));
    let top = rect.top - box.height - 10;
    if (top < margin) top = rect.bottom + 10;
    top = Math.max(margin, Math.min(top, vh - box.height - margin));
    card.style.left = `${left}px`;
    card.style.top = `${top}px`;
  }
  function show(hint) {
    clearTimeout(timers.get(hint));
    hints.forEach(other => { if (other !== hint) close(other); });
    hint.classList.add('is-previewing');
    place(hint);
  }
  hints.forEach(hint => {
    hint.addEventListener('mouseenter', () => show(hint));
    hint.addEventListener('mouseleave', () => {
      timers.set(hint, setTimeout(() => {
        if (!hint.matches(':focus-within') && !hint.classList.contains('is-open')) close(hint);
      }, 150));
    });
    hint.addEventListener('focusin', () => show(hint));
    hint.addEventListener('focusout', event => {
      if (!hint.contains(event.relatedTarget)) close(hint);
    });
    hint.addEventListener('click', event => {
      if (event.target.closest('button[data-explain]')) close(hint);
      else requestAnimationFrame(() => place(hint));
    });
  });
  document.addEventListener('click', event => {
    if (!event.target.closest('.explanation-hint')) hints.forEach(close);
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape') hints.forEach(close);
  });
  let queued = false;
  function refresh() {
    if (queued) return;
    queued = true;
    requestAnimationFrame(() => {
      hints.forEach(place);
      queued = false;
    });
  }
  window.addEventListener('resize', refresh);
  window.addEventListener('scroll', refresh, { passive: true, capture: true });
})();
