'use strict';

const menu = document.querySelector('.toggle');
const nav = document.querySelector('#nav');
const narrow = matchMedia('(max-width: 760px)');

function setMenu(open) {
  menu.setAttribute('aria-expanded', String(open));
  nav.hidden = narrow.matches && !open;
}

menu.hidden = false;
setMenu(false);
menu.addEventListener('click', () => setMenu(nav.hidden));
narrow.addEventListener('change', () => setMenu(false));
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && narrow.matches && !nav.hidden) {
    setMenu(false);
    menu.focus();
  }
});

const form = document.getElementById('filters');
if (form) {
  const query = document.getElementById('query');
  const year = document.getElementById('year');
  const type = document.getElementById('type');
  const clear = form.querySelector('button');
  const results = document.getElementById('results');
  const empty = document.querySelector('.empty');
  const normalize = s => s.normalize('NFKD').replace(/[\u0300-\u036f]/g, '')
    .toLowerCase().replace(/ß/g, 'ss').replace(/[‐‑‒–—-]+/g, ' ');

  const groups = Array.from(document.querySelectorAll('.year-block'), group => ({
    group,
    papers: Array.from(group.querySelectorAll('.paper'), paper => ({
      paper,
      text: normalize([paper.querySelector('.citation').textContent, group.dataset.year,
                       paper.querySelector('h3 a')?.href ?? ''].join(' '))
    }))
  }));

  function filter() {
    const terms = normalize(query.value).trim().split(/\s+/);
    let count = 0;
    for (const {group, papers} of groups) {
      let matches = 0;
      const rightYear = !year.value || year.value === group.dataset.year;
      for (const {paper, text} of papers) {
        paper.hidden = !(rightYear && (!type.value || paper.dataset.type === type.value)
          && terms.every(term => text.includes(term)));
        if (!paper.hidden) matches++;
      }
      group.hidden = matches === 0;
      count += matches;
    }
    clear.hidden = !(query.value || year.value || type.value);
    empty.hidden = count !== 0;
    results.textContent = count + (count === 1 ? ' result' : ' results');
  }

  form.hidden = false;
  form.addEventListener('input', filter);
  form.addEventListener('change', filter);
  form.addEventListener('submit', event => event.preventDefault());
  form.addEventListener('reset', () => {
    requestAnimationFrame(() => { filter(); query.focus(); });
  });
  window.addEventListener('pageshow', filter);
  filter();

  // Create a copy button on demand. The underlying BibTeX is always selectable.
  document.addEventListener('toggle', event => {
    const details = event.target;
    if (!details.matches('details[open]') || details.querySelector('button')) return;
    const copy = document.createElement('button');
    copy.type = 'button';
    copy.textContent = 'Copy BibTeX';
    copy.setAttribute('aria-live', 'polite');
    copy.addEventListener('click', async () => {
      const code = details.querySelector('code');
      try {
        await navigator.clipboard.writeText(code.textContent);
        copy.textContent = 'Copied';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        window.getSelection().removeAllRanges();
        window.getSelection().addRange(range);
        copy.textContent = 'Selected for manual copying';
      }
      setTimeout(() => { copy.textContent = 'Copy BibTeX'; }, 2600);
    });
    details.appendChild(copy);
  }, true);
}

// Local previews need an explicit file. On GitHub Pages all Home links use /.
if (window.location?.protocol === 'file:') {
  document.querySelectorAll('a[href="./"]').forEach(a => a.href = 'index.html');
}

// This site's worker revalidates only the two homepage paths. No polling,
// query strings, redirects, separate response caches or forced page reloads.
if (window.location?.origin === 'https://denbel.github.io' && 'serviceWorker' in navigator) {
  navigator.serviceWorker.register('/home-navigation.js').catch(() => {
    // When workers are disabled the site still uses normal HTTP caching.
  });
}
