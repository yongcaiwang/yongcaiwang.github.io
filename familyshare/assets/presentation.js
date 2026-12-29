const slides = Array.from(document.querySelectorAll('.slide'));
const previous = document.querySelector('#previous');
const next = document.querySelector('#next');
const count = document.querySelector('#count');
const fullscreen = document.querySelector('#fullscreen');
const exit = document.querySelector('#exit');
let current = 0;
let starter;
let scrollBefore = 0;

function show(index) {
  current = Math.max(0, Math.min(slides.length - 1, index));
  slides.forEach((slide, i) => slide.classList.toggle('is-current', i === current));
  count.textContent = `${current + 1} / ${slides.length}`;
  previous.disabled = current === 0;
  next.disabled = current === slides.length - 1;
  window.scrollTo({top: 0, behavior: 'instant'});
}

document.querySelectorAll('[data-present]').forEach(button => {
  button.hidden = false;
  button.addEventListener('click', () => {
    starter = button;
    scrollBefore = window.scrollY;
    document.body.classList.add('presenting');
    show(0);
    next.focus();
  });
});

function stop() {
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  document.body.classList.remove('presenting');
  starter.focus({preventScroll: true});
  window.scrollTo({top: scrollBefore, behavior: 'instant'});
}

previous.addEventListener('click', () => show(current - 1));
next.addEventListener('click', () => show(current + 1));
exit.addEventListener('click', stop);
fullscreen.hidden = !document.fullscreenEnabled;
fullscreen.addEventListener('click', () => {
  if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
  else document.documentElement.requestFullscreen().catch(() => {});
});
document.addEventListener('fullscreenchange', () => {
  fullscreen.textContent = document.fullscreenElement ? '退出全屏' : '全屏';
});
document.addEventListener('keydown', event => {
  if (!document.body.classList.contains('presenting') || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key === 'Escape') stop();
  else if (['ArrowLeft', 'ArrowRight', 'PageUp', 'PageDown'].includes(event.key)) {
    event.preventDefault();
    show(current + (['ArrowRight', 'PageDown'].includes(event.key) ? 1 : -1));
  }
});
