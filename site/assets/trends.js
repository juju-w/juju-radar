(() => {
  const root = document.querySelector('main.trends');
  if (!root) return;
  const map = root.querySelector('[data-heatmap]');
  if (map) {
    map.scrollLeft = map.scrollWidth;
    return;
  }
  const chart = root.querySelector('.tr-chart');
  const picker = root.querySelector('select');
  picker.parentNode.hidden = false;
  picker.addEventListener('change', () => location.assign(picker.value));
  const points = Array.from(chart.querySelectorAll('.tr-pick'));
  const phases = Array.from(root.querySelectorAll('.tr-stage'));
  const notes = Array.from(root.querySelectorAll('[data-period]'));
  function selectPeriod() {
    const requested = new URLSearchParams(location.search).get('period');
    const current = points.find(el => el.dataset.start === requested) || points[Number(chart.dataset.selected)];
    const {start, end, stat} = current.dataset;
    root.querySelector('#tr-stat').textContent = stat;
    points.forEach(el => el.setAttribute('aria-current',el === current ? 'date' : 'false'));
    phases.forEach(el => {
      const match = el.dataset.start <= end && el.dataset.end >= start;
      el.setAttribute('aria-current',match ? 'step' : 'false');
    });
    notes.forEach(el => {
      el.hidden = el.dataset.period !== start;
      el.open = false;
    });
    const box = chart.parentNode;
    box.scrollLeft = current.offsetLeft - (box.clientWidth-current.offsetWidth) / 2;
  }
  points.forEach(el => el.addEventListener('click', e => {
    if(e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    e.preventDefault();
    if(el.href !== location.href) history.pushState(null, '', el.href);
    selectPeriod();
  }));
  window.addEventListener('popstate',selectPeriod);
  selectPeriod();
})();
