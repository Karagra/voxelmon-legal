(() => {
  const header = document.querySelector('.site-header');
  const toggle = document.querySelector('.menu-toggle');
  const nav = document.querySelector('.nav');
  if (!header || !toggle || !nav) return;
  const setOpen = (open) => {
    header.classList.toggle('menu-open', open);
    toggle.setAttribute('aria-expanded', String(open));
    toggle.setAttribute('aria-label', open ? 'Close navigation' : 'Open navigation');
    toggle.querySelector('span').textContent = open ? 'Close' : 'Menu';
  };
  toggle.addEventListener('click', () => setOpen(toggle.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', (event) => { if (event.target.closest('a')) setOpen(false); });
  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') {
      setOpen(false); toggle.focus();
    }
  });
  document.addEventListener('click', (event) => { if (!header.contains(event.target)) setOpen(false); });
  const media = matchMedia('(min-width: 1101px)');
  media.addEventListener('change', () => { if (media.matches) setOpen(false); });
  const updateScroll = () => document.documentElement.classList.toggle('is-scrolled', window.scrollY > 30);
  window.addEventListener('scroll', updateScroll, {passive: true});
  updateScroll();
})();
