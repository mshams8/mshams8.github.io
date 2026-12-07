'use strict';
(() => {
  const el = id => document.getElementById(id);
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
