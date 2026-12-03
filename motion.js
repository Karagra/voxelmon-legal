(() => {
  const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
  if (preference.matches || !('IntersectionObserver' in window)) return;

  const rows = [...document.querySelectorAll('.journal-entry')];
  const reveal = (row, animate = true) => {
    if (!animate) row.classList.remove('reveal-visible');
    if (!row.classList.contains('reveal-pending')) return;
    row.classList.remove('reveal-pending');
    if (animate) row.classList.add('reveal-visible');
    revealObserver.unobserve(row);
  };
  const revealObserver = new IntersectionObserver((entries) => {
    entries.forEach(({target, isIntersecting}) => {
      if (isIntersecting) reveal(target);
    });
  }, {threshold: 0, rootMargin: '0px 0px -24px 0px'});

  rows.forEach((row) => {
    // Already-visible stories and no-JavaScript pages remain immediately readable.
    if (row.getBoundingClientRect().top < window.innerHeight) return;
    row.classList.add('reveal-pending');
    revealObserver.observe(row);
    row.addEventListener('focusin', () => reveal(row, false), {once: true});
    row.addEventListener('animationend', () => row.classList.remove('reveal-visible'), {once: true});
  });

  const ambient = [...document.querySelectorAll('.splash, .section-cube')];
  const ambientObserver = new IntersectionObserver((entries) => {
    entries.forEach(({target, isIntersecting}) => target.classList.toggle('motion-paused', !isIntersecting));
  });
  ambient.forEach((element) => ambientObserver.observe(element));
  const onVisibility = () => document.documentElement.classList.toggle('page-inactive', document.hidden);
  document.addEventListener('visibilitychange', onVisibility);
  onVisibility();

  preference.addEventListener('change', () => {
    if (!preference.matches) return;
    rows.forEach((row) => {
      reveal(row, false);
      row.classList.remove('reveal-visible');
    });
    revealObserver.disconnect();
  });
})();
