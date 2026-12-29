const language = document.documentElement.lang;
document.querySelectorAll('[data-capability-link]').forEach(link => {
  link.href = language + '/capabilities/' + link.dataset.capabilityLink + '.html';
});

const slides = [...document.querySelectorAll('.gallery figure')];
const gallery = document.querySelector('.gallery');
gallery.setAttribute('aria-live', 'polite');
let current = 0;
function step(direction) {
  slides[current].hidden = true;
  current = (current + direction + slides.length) % slides.length;
  slides[current].hidden = false;
}
document.querySelector('#prev').onclick = () => step(-1);
document.querySelector('#next').onclick = () => step(1);

const menu = document.querySelector('#toggle');
const nav = document.querySelector('#nav');
function setMenu(open) {
  nav.classList.toggle('open', open);
  menu.setAttribute('aria-expanded', String(open));
}
menu.onclick = () => setMenu(!nav.classList.contains('open'));
document.addEventListener('click', e => {
  if (!menu.contains(e.target)) setMenu(false);
});
document.addEventListener('keydown', e => {
  if (e.key === 'Escape' && nav.classList.contains('open')) {
    setMenu(false);
    menu.focus();
  }
});

// Older landing pages deep-link to individual operating topics.
function revealTopic() {
  const target = document.getElementById(location.hash.slice(1));
  const topic = target?.matches('details') ? target : target?.querySelector(':scope > details');
  if (topic) {
    topic.open = true;
    target.scrollIntoView();
  }
}
window.addEventListener('hashchange', revealTopic);
revealTopic();
