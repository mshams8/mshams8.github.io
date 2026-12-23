'use strict';

// Only send statistics to a dashboard whose ownership has been confirmed.
const dashboard = 'mshams8';
if (dashboard && location.protocol === 'https:' && location.hostname === 'mshams8.github.io' &&
    !location.pathname.startsWith('/data-center-grid-integration/')) {
  for (const note of document.querySelectorAll('.stats-info')) note.hidden = false;
  if (!navigator.globalPrivacyControl && !navigator.webdriver &&
      ![navigator.doNotTrack, window.doNotTrack, navigator.msDoNotTrack].some(v => ['1', 'yes', 1].includes(v))) {
    // Fixed event names and public link text only. Never read forms or learner inputs.
    for (const link of document.querySelectorAll('a[data-goatcounter-click]')) {
      link.dataset.goatcounterTitle = link.textContent.trim().replace(/\s+/g, ' ').slice(0, 140);
    }
    const counter = document.createElement('script');
    counter.referrerPolicy = 'no-referrer';
    counter.src = 'https://gc.zgo.at/count.js';
    counter.async = true;
    counter.dataset.goatcounter = 'https://' + dashboard + '.goatcounter.com/count';
    counter.dataset.goatcounterSettings = JSON.stringify({path: location.pathname.replace(/\/index\.html$/, '/')});
    // Only count referrals from known HTTPS hosts. Exclude paths and queries.
    const assistantReferrer = (() => {
      const providers = new Map([
        ['chatgpt.com', 'chatgpt'], ['chat.openai.com', 'chatgpt'],
        ['perplexity.ai', 'perplexity'], ['www.perplexity.ai', 'perplexity'],
        ['claude.ai', 'claude'], ['gemini.google.com', 'gemini'],
        ['copilot.microsoft.com', 'copilot'], ['grok.com', 'grok']
      ]);
      try {
        const ref = new URL(document.referrer);
        return ref.protocol === 'https:' ? providers.get(ref.hostname) : null;
      } catch { return null; }
    })();
    if (assistantReferrer) {
      counter.addEventListener('load', () => window.goatcounter?.count?.({
        event: true, path: 'ai-referral-' + assistantReferrer + '-portfolio',
        title: 'AI referral to portfolio', referrer: new URL(document.referrer).origin
      }), {once: true});
    }
    document.head.appendChild(counter);
  }
}
