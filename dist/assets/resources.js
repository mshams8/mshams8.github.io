'use strict';
(() => {
  const params = new URLSearchParams(location.search);
  const filter = document.querySelector('#filter');
  if (filter) {
    const cards = [...document.querySelectorAll('[data-topic]')];
    const normalize = text => text.toLowerCase()
      .replace(/pss[®/\s-]*e\b/g, 'psse')
      .replace(/perc[\s-]*([12])\b/g, 'perc$1')
      .replace(/[^a-z0-9]+/g, ' ').trim();
    const index = new Map(cards.map(c => [c, normalize(c.innerText)]));
    const update = () => {
      const {q, topic, type} = filter.elements;
      const words = normalize(q.value).split(/\s+/);
      let matches = 0;
      for (const card of cards) {
        card.hidden = Boolean((topic.value && topic.value !== card.dataset.topic)
          || (type.value && type.value !== card.dataset.type)
          || words.some(w => !index.get(card).includes(w)));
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
    const focus = el => {
      el.focus({preventScroll:true});
      el.scrollIntoView({block:'start'});
    };
    function show(id, move=false) {
      const current = cases.find(c => c.id === id) || featured;
      for (const c of cases) c.hidden = c !== current;
      select.value = current.id;
      document.querySelector('#featured').textContent = current === featured
        ? 'Featured in ' + now.toLocaleString('en',{month:'long',year:'numeric',timeZone:'UTC'})
        : 'Practice case';
      if (move) focus(current.querySelector('h2'));
    }
    picker.hidden = false;
    const choose = id => {
      if (id !== select.value || document.querySelector('.case:not([hidden])').id !== id) {
        const url = new URL(location.href);
        url.searchParams.set('case', id);
        url.hash = '';
        if (location.protocol !== 'file:') history.pushState(null, '', url);
      }
      show(id,true);
    };
    select.onchange = () => choose(select.value);
    document.querySelector('#month').onclick = () => choose(featured.id);
    picker.onsubmit = e => e.preventDefault();
    window.addEventListener('popstate', () => show(new URLSearchParams(location.search).get('case')));
    for (const c of cases) {
      const form = c.querySelector('form');
      const records = [...form.querySelectorAll('[data-record]')];
      const returned = c.querySelector('.returned');
      const options = form.querySelectorAll('fieldset')[1];
      const solution = c.querySelector('.solution');
      const decision = c.querySelector('.decision');
      const verdict = c.querySelector('.verdict');
      const request = c.querySelector('.request');
      const actions = c.querySelector('.case-actions');
      let resolved = false;
      function clearFeedback() {
        decision.hidden = solution.hidden = verdict.hidden = request.hidden = true;
        solution.open = false;
      }
      function reset() {
        form.reset();
        form.hidden = false;
        for (const r of records) r.disabled = false;
        clearFeedback();
        options.hidden = actions.hidden = true;
        returned.replaceChildren();
        decision.querySelector('textarea').value = '';
        resolved = false;
      }
      reset();
      c.querySelector('.again').onclick = () => { reset(); focus(records[0]); };
      c.querySelector('.choose').onclick = () => focus(select);
      c.querySelector('.next').onclick = e => choose(e.currentTarget.dataset.next);
      function receive(record) {
        resolved = record.dataset.record === c.dataset.key;
        const entry = document.createElement('p');
        const name = document.createElement('strong');
        name.textContent = record.textContent;
        entry.append(name,' — '+record.dataset.evidence);
        returned.append(entry);
        for (const r of records) r.disabled = true;
        for (const radio of options.querySelectorAll('input')) radio.checked = false;
        options.hidden = actions.hidden = false;
        clearFeedback();
        focus(returned);
      }
      for (const r of records) r.onclick = () => receive(r);
      request.onclick = () => receive(records[Number(c.dataset.key)]);
      options.onchange = clearFeedback;
      form.onsubmit = e => {
        e.preventDefault();
        if (options.hidden) return;
        const choice = form.elements.answer.value;
        if (!resolved) {
          verdict.textContent = (choice === 'unknown' ? 'Correct. You need another record. ' : 'This record cannot support that conclusion. ') + c.dataset.gap;
          request.hidden = false;
        } else {
          verdict.textContent = choice === c.dataset.correct
            ? 'Correct. What would you recommend with this evidence?'
            : 'Check the figures again. You have the evidence needed to decide. Revise your answer or compare it with the worked solution.';
          decision.hidden = solution.hidden = false;
        }
        verdict.hidden = false;
        focus(verdict);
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
