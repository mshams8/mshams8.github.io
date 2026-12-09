const controls = document.querySelector('[data-search]');
if (controls) {
  const input = document.querySelector('#topic-search');
  const status = document.querySelector('#search-count');
  const entries = Array.from(document.querySelectorAll('[data-resource]'));
  function filter() {
    const words = input.value.trim().toLocaleLowerCase().split(/\s+/).filter(Boolean);
    let count = 0;
    for (const entry of entries) {
      const text = entry.textContent.toLocaleLowerCase();
      entry.hidden = !words.every(word => text.includes(word));
      if (!entry.hidden) count += 1;
    }
    status.textContent = count === 1 ? '1 result' : count + ' results';
  }
  input.addEventListener('input', filter);
  controls.hidden = false;
  filter();
}
