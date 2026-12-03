// Opens gallery pictures over the page; without it each picture opens on its own.
(function () {
  var tiles = Array.prototype.slice.call(document.querySelectorAll('.gallery-tile'));
  if (!tiles.length) return;
  var box = document.createElement('div');
  box.className = 'lightbox';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.hidden = true;
  box.innerHTML = '<button class="lightbox-close" type="button" aria-label="Close">&#215;</button>' +
    '<button class="lightbox-step lightbox-prev" type="button" aria-label="Previous picture">&#8249;</button>' +
    '<figure><img alt=""><figcaption></figcaption></figure>' +
    '<button class="lightbox-step lightbox-next" type="button" aria-label="Next picture">&#8250;</button>';
  document.body.appendChild(box);
  var img = box.querySelector('img'), caption = box.querySelector('figcaption'), shown = 0, opener = null;
  function show(i) {
    shown = (i + tiles.length) % tiles.length;
    img.src = tiles[shown].getAttribute('href');
    img.alt = tiles[shown].dataset.caption || '';
    caption.textContent = tiles[shown].dataset.caption || '';
  }
  function close() { box.hidden = true; document.body.classList.remove('lightbox-open'); if (opener) opener.focus(); }
  tiles.forEach(function (tile, i) {
    tile.addEventListener('click', function (e) {
      e.preventDefault(); opener = tile; show(i); box.hidden = false;
      document.body.classList.add('lightbox-open'); box.querySelector('.lightbox-close').focus();
    });
  });
  box.querySelector('.lightbox-close').addEventListener('click', close);
  box.querySelector('.lightbox-prev').addEventListener('click', function () { show(shown - 1); });
  box.querySelector('.lightbox-next').addEventListener('click', function () { show(shown + 1); });
  box.addEventListener('click', function (e) { if (e.target === box) close(); });
  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowLeft') show(shown - 1);
    else if (e.key === 'ArrowRight') show(shown + 1);
  });
})();
