// One tooltip for the reader, including controls rendered later inside the dialog.
(() => {
  const tip = document.createElement('div');
  tip.id = 'tooltip';
  tip.role = 'tooltip';
  tip.hidden = true;
  let owner, timer;

  function hide() {
    clearTimeout(timer);
    if (owner?.getAttribute('aria-describedby') === tip.id) owner.removeAttribute('aria-describedby');
    owner = null;
    tip.hidden = true;
  }

  function position() {
    if (!owner || tip.hidden) return;
    const anchor = owner.matches('.urgency') ? owner.firstElementChild : owner;
    const box = anchor.getBoundingClientRect();
    const { width, height } = tip.getBoundingClientRect();
    const edge = 8, gap = 9;
    const right = document.documentElement.clientWidth - edge;
    const viewport = document.documentElement.clientHeight;
    if (!box.width || box.bottom <= 0 || box.top >= viewport) return hide();
    const toast = document.querySelector('#toast:not(:empty):not(.above)');
    const bottom = (toast?.getBoundingClientRect().top || viewport) - edge;
    // Keep adjacent rows of actions readable. Fall back to the trigger itself
    // when the group extends past both edges of a short viewport.
    const group = owner.closest('.actions')?.getBoundingClientRect() || box;
    const above = group.top - height - gap;
    const below = group.bottom + gap;
    const fitsBelow = below + height <= bottom;
    let top = above;
    if (fitsBelow && (above < edge || box.top - group.top > group.bottom - box.bottom)) top = below;
    if (top < edge) top = box.top - height - gap;
    if (top < edge) top = box.bottom + gap;
    if (top + height > bottom) return hide();
    tip.style.left = Math.round(Math.max(edge, Math.min(right - width, box.left + (box.width - width)/2))) + 'px';
    tip.style.top = Math.round(top) + 'px';
  }

  function show(el, keyboard) {
    if (!el || (el === owner && !tip.hidden)) return;
    hide();
    owner = el;
    function reveal() {
      if (!el.isConnected) return hide();
      const label = el.getAttribute('aria-label');
      tip.textContent = el.dataset.tip || label;
      // A modal makes everything outside it inert, including a body-level tooltip.
      (el.closest('dialog') || document.body).append(tip);
      if (tip.textContent !== label) el.setAttribute('aria-describedby', tip.id);
      tip.hidden = false;
      position();
    }
    if (keyboard) reveal();
    else timer = setTimeout(reveal, 300);
  }

  document.addEventListener('pointerover', e => {
    if (e.pointerType === 'mouse' && !e.buttons) show(e.target.closest('[data-tip]'), false);
  });
  document.addEventListener('pointerout', e => {
    if (owner?.contains(e.target) && !owner.contains(e.relatedTarget)) hide();
  });
  document.addEventListener('focusin', e => {
    if (e.target.matches('[data-tip]:focus-visible')) show(e.target, true);
  });
  document.addEventListener('focusout', e => { if (owner === e.target) hide(); });
  document.addEventListener('keydown', e => {
    if (e.key !== 'Escape') return;
    if (!tip.hidden) {
      e.preventDefault();
      e.stopPropagation();
    }
    hide();
  }, true);
  document.addEventListener('pointerdown', hide, true);
  document.addEventListener('click', hide, true);
  document.addEventListener('scroll', position, true);
  document.addEventListener('input', hide);
  window.addEventListener('resize', position);
  window.addEventListener('popstate', hide);
  window.addEventListener('blur', hide);
})();
