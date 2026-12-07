'use strict';
(() => {
  const el = id => document.getElementById(id);
  const slider = el('relief');
  if (slider) {
    const years = [...document.querySelectorAll('[data-need]')];
    function update() {
      const guarantee = Number(slider.value);
      el('mw').value = guarantee + ' MW';
      slider.setAttribute('aria-valuetext', guarantee + ' megawatts');
      const gaps = years.map(row => {
        const need = Number(row.dataset.need);
        const gap = Math.max(0, need - guarantee);
        row.querySelector('i').style.width = (need - gap) * 2.5 + '%';
        row.querySelector('b').style.width = gap * 2.5 + '%';
        row.querySelector('strong').textContent = gap + ' MW';
        row.classList.toggle('short', gap > 0);
        return gap;
      });
      const first = gaps.findIndex(gap => gap > 0);
      el('outcome').textContent = first < 0 ?
        'All four years fit this line limit. Confirm the timing and enforceability of the reduction before offering conditional service.' :
        'With ' + guarantee + ' MW guaranteed, the first gap is ' + gaps[first] + ' MW ' +
        (first ? 'in Year ' + first : 'at opening') + '. More relief or an earlier upgrade is needed.';
    }
    slider.addEventListener('input', update);
    el('reset-case').addEventListener('click', () => { slider.value = '25'; update(); });
    window.addEventListener('pageshow', update);
    update();
    document.querySelector('.case-control').hidden = false;
  }
  const filters = document.querySelector('.topic-filter');
  if (filters) {
    const buttons = [...filters.querySelectorAll('button')];
    const cards = [...document.querySelectorAll('.video')];
    function select(button) {
      for (const option of buttons) option.setAttribute('aria-pressed',String(option === button));
      for (const card of cards) card.hidden = button !== buttons[0] && button.textContent !== card.dataset.topic;
      const count = cards.filter(card => !card.hidden).length;
      el('video-count').textContent = count + (count === 1 ? ' video' : ' videos');
    }
    for (const button of buttons) button.addEventListener('click', () => select(button));
    select(buttons[0]);
    filters.hidden = false;
  }
})();
