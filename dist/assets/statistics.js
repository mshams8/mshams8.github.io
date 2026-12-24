'use strict';

// Only send statistics to a dashboard whose ownership has been confirmed.
const dashboard = 'mshams8';
if (dashboard && location.protocol === 'https:' && location.hostname === 'mshams8.github.io' &&
    !location.pathname.startsWith('/data-center-grid-integration/')) {
  for (const note of document.querySelectorAll('.stats-info')) note.hidden = false;
  // The portfolio and course share an origin. Keep this guard identical in both.
  function excludeStudyTraffic() {
    const mode = new URLSearchParams(location.search).get('qa');
    const key = 'dcgi:qa';
    try {
      if (mode === 'all') localStorage.setItem(key, '1');
      if (mode === '1') sessionStorage.setItem(key, '1');
      if (mode === '0') {
        localStorage.removeItem(key);
        sessionStorage.removeItem(key);
        sessionStorage.removeItem(key + ':burst');
      }
      if (localStorage.getItem(key) || sessionStorage.getItem(key)) return true;
    } catch {} // The explicit URL switch also works without storage.
    if (mode === '1' || mode === 'all' || window.top !== window.self ||
        navigator.webdriver || navigator.globalPrivacyControl ||
        [navigator.doNotTrack, window.doNotTrack, navigator.msDoNotTrack].some(v => ['1','yes',1].includes(v)) ||
        /bot\b|crawler|spider|headless|playwright|puppeteer|lighthouse|pagespeed|prerender|selenium|phantomjs/i.test(navigator.userAgent)) return true;
    // A fallback for unmarked scripted sweeps. Keep only timing in this tab.
    // Suppress from the sixth rapid load until a minute of inactivity.
    try {
      const now = Date.now(), burst = key + ':burst';
      const times = JSON.parse(sessionStorage.getItem(burst) || '[]');
      const recent = times.filter(t => now >= t && now - t <= 8000);
      const sweeping = (times.length === 6 && now - times[5] < 60000) || recent.length >= 5;
      sessionStorage.setItem(burst, JSON.stringify(sweeping ? Array(6).fill(now) : [...recent, now]));
      return sweeping;
    } catch { return false; }
  }
  if (!excludeStudyTraffic()) {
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
        ['copilot.microsoft.com', 'copilot'], ['grok.com', 'grok'],
        ['deepseek.com', 'deepseek'], ['chat.deepseek.com', 'deepseek'],
        ['kagi.com', 'kagi'], ['you.com', 'you'],
        ['notebooklm.google.com', 'notebooklm'], ['phind.com', 'phind'], ['meta.ai', 'metaai']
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
