(() => {
  const header = document.querySelector('.ms-header');
  const menu = header.querySelector('.ms-menu');
  const nav = header.querySelector('nav');
  const groups = [...nav.querySelectorAll('details')];
  const small = window.matchMedia('(max-width: 46rem)');
  const year = document.querySelector('#year');
  if (year) year.textContent = new Date().getFullYear();

  function collapse(except) {
    for (const group of groups) if (group !== except) group.open = false;
  }
  function close() {
    collapse();
    menu.setAttribute('aria-expanded', 'false');
    nav.scrollTop = 0;
  }
  menu.hidden = false;
  menu.addEventListener('click', () => {
    if (menu.getAttribute('aria-expanded') === 'true') close();
    else menu.setAttribute('aria-expanded', 'true');
  });
  for (const group of groups) {
    group.addEventListener('toggle', () => { if (group.open) collapse(group); });
  }
  document.addEventListener('click', event => {
    if (!header.contains(event.target) || event.target.closest('a')) close();
  });
  document.addEventListener('focusin', event => {
    if (!header.contains(event.target) || event.target.closest('.ms-book, .ms-name')) close();
    else if (!small.matches) collapse(event.target.closest('details'));
  });
  document.addEventListener('keydown', event => {
    if (event.key !== 'Escape') return;
    const expanded = groups.find(group => group.open);
    if (expanded) {
      expanded.open = false;
      expanded.querySelector('summary').focus();
    } else if (menu.getAttribute('aria-expanded') === 'true') {
      close();
      menu.focus();
    }
  });
  small.addEventListener('change', close);
  // Keep a menu opened while images are loading. Reset restored history entries only.
  window.addEventListener('pageshow', event => { if (event.persisted) close(); });

  // The home page contains several sections that have their own destinations.
  if (!document.getElementById('home')) return;
  const items = [...nav.children].map(el => el.querySelector('summary') || el);
  const links = Object.fromEntries(items.map(el => [el.textContent, el]));
  const sections = {book:'Learning','featured-paper':'Research',about:'About',
    research:'Research',publications:'Publications',downloads:'Contact',contact:'Contact'};
  function highlight() {
    const marker = 130;
    let current;
    for (const [id,label] of Object.entries(sections)) {
      if (document.getElementById(id)?.getBoundingClientRect().top <= marker) current = label;
    }
    if (window.scrollY > 0 && window.scrollY + innerHeight >= document.documentElement.scrollHeight - 3)
      current = 'Contact';
    for (const el of items) {
      if (el === links[current]) el.setAttribute('aria-current','location');
      else el.removeAttribute('aria-current');
    }
  }
  let pending = false;
  function schedule() {
    if (pending) return;
    pending = true;
    requestAnimationFrame(() => { highlight(); pending = false; });
  }
  window.addEventListener('scroll', schedule, {passive:true});
  window.addEventListener('resize', schedule);
  window.addEventListener('load', schedule);
  highlight();
})();

for (const button of document.querySelectorAll('.copy-cite')) {
 button.hidden=false;
 button.onclick=async()=>{
   const p=button.closest('.citation').querySelector('p');
   try {await navigator.clipboard.writeText([...p.parentElement.querySelectorAll(':scope > p')].map(el=>el.textContent.trim()).join(' '));button.textContent='Copied';}
   catch {getSelection().selectAllChildren(p); button.textContent='Selected · copy manually'}
   setTimeout(()=>button.textContent='Copy citation',3000);
 };
}
