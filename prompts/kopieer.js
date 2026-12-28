/* Kopieerknoppen op de themapagina's */
(function () {
  if (!navigator.clipboard) return;
  document.querySelectorAll('.copy').forEach(function (b) {
    b.hidden = false;
    b.addEventListener('click', function () {
      var uit = b.parentNode.querySelector('.copied');
      navigator.clipboard.writeText(b.dataset.copy).then(function () { uit.textContent = 'Gekopieerd'; }, function () { uit.textContent = 'Kopiëren lukt hier niet.'; });
    });
  });
})();
