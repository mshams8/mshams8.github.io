'use strict';
const query = document.querySelector('#query');
const category = document.querySelector('#kind');
const result = document.querySelector('#matches');
const sections = document.querySelectorAll('.collection');

function filterPublications() {
  const terms = query.value.trim().toLowerCase().split(/\s+/);
  let total = 0;
  for (const section of sections) {
    const selected = !category.value || category.value === section.querySelector('h2').textContent;
    let count = 0;
    for (const row of section.querySelectorAll('li')) {
      const content = (row.textContent + ' ' + row.dataset.keywords).toLowerCase();
      row.hidden = !selected || !terms.every(term => content.includes(term));
      if (!row.hidden) count++;
    }
    section.hidden = count === 0;
    total += count;
  }
  result.textContent = total ? total + (total === 1 ? ' record' : ' records') :
    'No matches. Try a shorter search or choose All types.';
}

document.querySelector('#filters').hidden = false;
query.addEventListener('input', filterPublications);
category.addEventListener('change', filterPublications);
window.addEventListener('pageshow', filterPublications);
filterPublications();
