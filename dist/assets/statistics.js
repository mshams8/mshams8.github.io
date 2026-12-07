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
    document.head.appendChild(counter);
  }
}
