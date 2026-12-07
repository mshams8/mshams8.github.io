'use strict';

// Only send statistics to a dashboard whose ownership has been confirmed.
const dashboard = 'mshams8';
if (dashboard && location.hostname === 'mshams8.github.io') {
  for (const note of document.querySelectorAll('.stats-info')) note.hidden = false;
  if (!navigator.globalPrivacyControl && navigator.doNotTrack !== '1') {
    const counter = document.createElement('script');
    counter.src = 'https://gc.zgo.at/count.js';
    counter.async = true;
    counter.dataset.goatcounter = 'https://' + dashboard + '.goatcounter.com/count';
    counter.dataset.goatcounterSettings = JSON.stringify({path: location.pathname});
    document.head.appendChild(counter);
  }
}
