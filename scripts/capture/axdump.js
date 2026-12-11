// osascript -l JavaScript axdump.js <process> [maxDepth]
function run(argv) {
  const se = Application('System Events');
  const proc = se.processes.byName(argv[0]);
  const maxDepth = parseInt(argv[1] || '6', 10);
  const out = [];
  function attr(el, name) { try { return el.attributes.byName(name).value(); } catch (e) { return null; } }
  function walk(el, depth) {
    const role = attr(el, 'AXRole'), sub = attr(el, 'AXSubrole');
    const bits = [role + (sub ? '/' + sub : '')];
    for (const n of ['AXTitle', 'AXDescription', 'AXIdentifier', 'AXValue', 'AXHelp']) {
      const v = attr(el, n);
      if (v !== null && v !== '' && typeof v !== 'object') bits.push(n.slice(2) + '=' + JSON.stringify(String(v).slice(0, 60)));
    }
    const p = attr(el, 'AXPosition'), s = attr(el, 'AXSize');
    if (p && s) bits.push('@' + p.join(',') + ' ' + s.join('x'));
    out.push('  '.repeat(depth) + bits.join(' '));
    if (depth >= maxDepth) return;
    let kids = [];
    try { kids = el.uiElements(); } catch (e) {}
    for (const k of kids) walk(k, depth + 1);
  }
  for (const w of proc.windows()) walk(w, 0);
  return out.join('\n');
}
