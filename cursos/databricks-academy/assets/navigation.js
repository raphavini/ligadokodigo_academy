/* O HTML mantém toda a navegação disponível também sem JavaScript. */
(() => {
  const menu = document.querySelector('.course-navigation');
  if (!menu) return;
  const narrow = window.matchMedia('(max-width: 1000px)');
  const resize = () => { menu.open = !narrow.matches; };
  resize();
  narrow.addEventListener('change', resize);
})();
