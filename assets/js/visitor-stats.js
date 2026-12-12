(() => {
  const widget = document.querySelector('[data-visitor-stats]');
  if (!widget || location.hostname !== widget.dataset.visitorHost) return;
  const endpoint = widget.dataset.visitorSource;
  if (!endpoint) return;
  fetch(endpoint, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ path: location.pathname }),
    keepalive: true,
  })
    .then((res) => (res.ok ? res.json() : null))
    .then((data) => {
      if (!data || typeof data !== 'object') return;
      for (const key of ['page_pv', 'page_uv', 'today_pv', 'today_uv', 'site_pv', 'site_uv']) {
        if (typeof data[key] !== 'number') continue;
        document.querySelectorAll('#visitor_' + key).forEach((node) => {
          node.textContent = String(data[key]);
        });
        document.querySelectorAll('[data-visitor-stat="' + key + '"]').forEach((node) => {
          node.textContent = data[key].toLocaleString();
        });
      }
    })
    .catch(() => {});
})();
