// Theme toggle with smooth transition
(function () {
  const root = document.documentElement;
  const saved = localStorage.getItem('theme') || 'dark';
  root.setAttribute('data-theme', saved);

  const btn = document.getElementById('themeToggle');
  if (btn) {
    btn.textContent = saved === 'dark' ? '🌙' : '☀️';
    btn.addEventListener('click', () => {
      const next = root.getAttribute('data-theme') === 'dark' ? 'light' : 'dark';
      root.setAttribute('data-theme', next);
      localStorage.setItem('theme', next);
      btn.textContent = next === 'dark' ? '🌙' : '☀️';
    });
  }

  // Animate CGPA ring
  document.querySelectorAll('.cgpa-ring').forEach(ring => {
    const value = parseFloat(ring.dataset.value || '0');
    const max = parseFloat(ring.dataset.max || '10');
    const fg = ring.querySelector('.ring-fg');
    if (!fg) return;
    const radius = 52;
    const circ = 2 * Math.PI * radius;
    const pct = Math.max(0, Math.min(1, value / max));
    const offset = circ * (1 - pct);
    fg.style.setProperty('--ring-offset', offset);
    fg.style.strokeDasharray = circ;
    // trigger animation
    requestAnimationFrame(() => { fg.style.strokeDashoffset = offset; });
  });

  // Auto-dismiss messages
  setTimeout(() => {
    document.querySelectorAll('.msg').forEach(m => {
      m.style.transition = 'opacity .5s ease';
      m.style.opacity = '0';
      setTimeout(() => m.remove(), 500);
    });
  }, 4000);
})();
