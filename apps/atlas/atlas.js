'use strict';
(() => {
  const entries = Array.from(document.querySelectorAll('article'));
  const menu = document.querySelector('.chooser select');
  const links = document.querySelectorAll('nav a');
  const language = document.querySelector('#language');
  const alternate = language.getAttribute('href');
  const product = document.title;
  function openPlate(focus) {
    const plate = entries.find(el => '#' + el.id === location.hash) || entries[0];
    for (const entry of entries) entry.hidden = entry !== plate;
    for (const link of links) {
      if (link.hash === '#' + plate.id) link.setAttribute('aria-current', 'page');
      else link.removeAttribute('aria-current');
    }
    language.href = alternate + '#' + plate.id;
    menu.value = plate.id;
    const title = plate.querySelector('h2');
    document.title = title.textContent + ' · ' + product;
    if (focus) {
      title.focus({preventScroll:true});
      window.scrollTo(0,0);
    }
  }
  menu.addEventListener('change', () => {location.hash = menu.value;});
  window.addEventListener('hashchange', () => openPlate(true));
  window.addEventListener('pageshow', event => {if (event.persisted) openPlate(false);});
  document.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && link.hash === location.hash) {
      event.preventDefault();
      openPlate(true);
    }
  });
  openPlate(false);
  if (location.hash) window.addEventListener('load', () => requestAnimationFrame(() => window.scrollTo(0,0)));
  document.documentElement.classList.add('ready');
})();
