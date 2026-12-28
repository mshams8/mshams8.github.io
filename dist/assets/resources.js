'use strict';
(() => {
  const params = new URLSearchParams(location.search);
  const filter = document.querySelector('#filter');
  if (filter) {
    const cards = [...document.querySelectorAll('[data-topic]')];
    const update = () => {
      const {q, topic, type} = filter.elements;
      const words = q.value.toLowerCase().trim().split(/\s+/);
      let matches = 0;
      for (const card of cards) {
        card.hidden = Boolean((topic.value && topic.value !== card.dataset.topic)
          || (type.value && type.value !== card.dataset.type)
          || words.some(w => !card.textContent.toLowerCase().includes(w)));
        if (!card.hidden) matches++;
      }
      document.querySelector('#count').textContent = matches
        ? matches + ' of ' + cards.length + ' entries' : 'No matches. Try another keyword or reset the filters.';
    };
    filter.hidden = false;
    filter.addEventListener('submit', e => e.preventDefault());
    filter.addEventListener('input', update);
    filter.addEventListener('reset', () => setTimeout(update));
    update();
  }
  const picker = document.querySelector('#picker');
  if (picker) {
    const cases = [...document.querySelectorAll('.case')];
    const now = new Date();
    const featured = cases[(now.getUTCFullYear()*12 + now.getUTCMonth() + 1) % cases.length];
    const select = picker.querySelector('select');
    const show = id => {
      const current = cases.find(c => c.id === id) || featured;
      for (const c of cases) c.hidden = c !== current;
      select.value = current.id;
      document.querySelector('#featured').textContent = current === featured
        ? 'Featured in ' + now.toLocaleString('en',{month:'long',year:'numeric',timeZone:'UTC'})
        : 'Practice case';
    };
    picker.hidden = false;
    select.onchange = () => show(select.value);
    document.querySelector('#month').onclick = () => show(featured.id);
    picker.onsubmit = e => e.preventDefault();
    for (const c of cases) {
      const form = c.querySelector('form');
      const records = [...form.querySelectorAll('[data-record]')];
      const returned = c.querySelector('.returned');
      const decision = form.querySelectorAll('fieldset')[1];
      const solution = c.querySelector('details');
      const verdict = c.querySelector('.verdict');
      const again = c.querySelector('.again');
      let resolved = false;
      function reset() {
        form.reset();
        form.hidden = false;
        for (const r of records) r.disabled = false;
        solution.open = false;
        decision.hidden = solution.hidden = verdict.hidden = again.hidden = true;
        returned.textContent = '';
        resolved = false;
      }
      reset();
      again.onclick = () => { reset(); records[0].focus(); };
      for (const r of records) r.onclick = () => {
        resolved = r.dataset.record === c.dataset.key;
        returned.textContent = r.textContent + ' — ' + r.dataset.evidence;
        for (const other of records) other.disabled = true;
        decision.hidden = again.hidden = false;
        decision.querySelector('input').focus({preventScroll:true});
      };
      form.onsubmit = e => {
        e.preventDefault();
        if (decision.hidden) return;
        const choice = form.elements.answer.value;
        const insufficient = choice === 'unknown';
        const right = resolved ? choice === c.dataset.correct : insufficient;
        verdict.textContent = (right ? 'Supported. ' : 'Reconsider. ') + (resolved
          ? 'Your record supplies the missing evidence. Check the calculation below.'
          : 'This record cannot settle the decision. Request “' + records[Number(c.dataset.key)].textContent + '”.');
        verdict.hidden = solution.hidden = false;
        solution.open = true;
        verdict.focus();
      };
    }
    show(params.get('case'));
  }
  const form = document.querySelector('#draft');
  if (form) {
    form.hidden = false;
    const {topic, source, proposal} = form.elements;
    const note = form.querySelector('[role="status"]');
    const mail = document.querySelector('#mail');
    if ([...topic.options].some(o => o.value === params.get('topic'))) topic.value = params.get('topic');
    const subject = () => 'Data Center Grid Integration — ' + topic.selectedOptions[0].textContent;
    const body = () => proposal.value.trim() + (source.value ? '\n\nPublic reference\n' + source.value : '');
    form.oninput = () => {
      proposal.setCustomValidity(proposal.value.trim() ? '' : 'Please describe your proposal.');
      note.textContent = '';
      form.querySelector('textarea[readonly]').hidden = true;
    };
    form.onsubmit = e => {
      e.preventDefault();
      location.href = mail.href + '?subject=' + encodeURIComponent(subject()) + '&body=' + encodeURIComponent(body());
      note.textContent = 'If your email app did not open, copy the draft into your email service.';
    };
    document.querySelector('#copy').onclick = async () => {
      if (!form.reportValidity()) return;
      const draft = mail.textContent + '\n' + subject() + '\n\n' + body();
      try {
        await navigator.clipboard.writeText(draft);
        note.textContent = 'Draft copied. Paste it into your email app to review and send.';
      } catch {
        const field = form.querySelector('textarea[readonly]');
        field.value = draft;
        field.hidden = false;
        field.select();
        note.textContent = 'Select and copy the draft below.';
      }
    };
  }
})();
