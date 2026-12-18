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
    const clip = owner.closest('.scroll,.content')?.getBoundingClientRect();
    if (clip && (box.bottom <= clip.top || box.top >= clip.bottom)) return hide();
    const toast = document.querySelector('#toast:not(:empty)');
    const edgeTop = toast?.classList.contains('above') ? toast.getBoundingClientRect().bottom + gap : edge;
    const bottom = (toast && !toast.classList.contains('above') ? toast.getBoundingClientRect().top : viewport) - edge;
    // Leave the entire set of related controls accessible while a hint is open.
    const filters = owner.closest('.quick,[data-group=extra]');
    const group = (filters || owner.closest('.actions'))?.getBoundingClientRect() || box;
    const above = group.top - height - (filters ? 3 : gap);
    const sideFilter = filters && owner.closest('#dock') && (filters.matches('details') || above < edgeTop);
    // The vertical patch label sits between the sidebar and the expand button.
    const side = owner.matches('.urgency') ? owner.closest('.it').querySelector('.copy').getBoundingClientRect().left :
      sideFilter ? box.right + gap : null;
    if (side != null && side + width <= right) {
      tip.style.left = Math.round(side) + 'px';
      tip.style.top = Math.round(Math.max(edgeTop, Math.min(bottom - height, box.top + (box.height - height)/2))) + 'px';
      return;
    }
    const below = group.bottom + gap;
    const fitsBelow = below + height <= bottom;
    let top = above;
    if (fitsBelow && (above < edgeTop || (!filters && box.top - group.top > group.bottom - box.bottom))) top = below;
    if (top < edgeTop) top = box.top - height - gap;
    if (top < edgeTop) top = box.bottom + gap;
    if (top + height > bottom) return hide();
    const left = filters ? box.left : box.left + (box.width - width)/2;
    tip.style.left = Math.round(Math.max(edge, Math.min(right - width, left))) + 'px';
    tip.style.top = Math.round(top) + 'px';
  }

  function show(el, keyboard) {
    if (!el || (el === owner && (!keyboard || !tip.hidden))) return;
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
