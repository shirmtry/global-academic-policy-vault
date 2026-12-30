(() => {
  const root = document.documentElement;
  const system = matchMedia('(prefers-color-scheme: dark)');
  let chosen;
  try { chosen = localStorage.getItem('vault-theme'); } catch { /* Storage may be disabled. */ }
  function update() {
    root.dataset.theme = chosen || (system.matches ? 'dark' : 'light');
    const button = document.getElementById('theme');
    if (button) {
      button.title = root.dataset.theme === 'dark' ? 'Chuyển sang giao diện sáng' : 'Chuyển sang giao diện tối';
      button.setAttribute('aria-label', button.title);
    }
  }
  update();
  system.addEventListener('change', update);
  document.addEventListener('DOMContentLoaded', () => {
    update();
    document.getElementById('theme').addEventListener('click', () => {
      chosen = root.dataset.theme === 'dark' ? 'light' : 'dark';
      try { localStorage.setItem('vault-theme', chosen); } catch { /* Keep this tab working. */ }
      update();
    });
  });
})();
