// Accessibility helper for capture/xcode.py, run as: osascript -l JavaScript ax.js <command> <process> [args...]
//   windows <process>                         JSON list of {title, role, subrole, frame}
//   dump <process> <depth> [window index]     the element tree, one line per element
//   find <process> <role> <text> [depth]      JSON frame of the first element with this role whose
//                                             title, description, value or identifier is <text>
//   press <process> <role> <text> [depth]     AXPress on that element
//   focus <process> <role> <text> [depth]     AXFocused on that element
// Searches run through every window of the process, front first, depth first.
function run(argv) {
  const [cmd, procName] = argv;
  const proc = Application('System Events').processes.byName(procName);
  function attr(el, name) { try { return el.attributes.byName(name).value(); } catch (e) { return null; } }
  function frame(el) {
    const p = attr(el, 'AXPosition'), s = attr(el, 'AXSize');
    return p && s ? { x: p[0], y: p[1], w: s[0], h: s[1] } : null;
  }
  function kids(el) { try { return el.uiElements(); } catch (e) { return []; } }
  function texts(el) {
    return ['AXTitle', 'AXDescription', 'AXValue', 'AXIdentifier'].map(n => attr(el, n))
      .filter(v => v !== null && typeof v !== 'object').map(String);
  }
  function search(role, text, depth) {
    let found = null;
    function walk(el, d) {
      if (found) return;
      if (attr(el, 'AXRole') === role && texts(el).includes(text)) { found = el; return; }
      if (d >= depth) return;
      for (const k of kids(el)) walk(k, d + 1);
    }
    for (const w of proc.windows()) walk(w, 0);
    if (!found) throw new Error(`no ${role} "${text}" in ${procName}`);
    return found;
  }
  if (cmd === 'windows') {
    return JSON.stringify(proc.windows().map(w => ({ title: attr(w, 'AXTitle'), role: attr(w, 'AXRole'),
      subrole: attr(w, 'AXSubrole'), frame: frame(w) })));
  }
  if (cmd === 'dump') {
    const max = parseInt(argv[2] || '6', 10), out = [];
    function walk(el, d) {
      const bits = [attr(el, 'AXRole') + (attr(el, 'AXSubrole') ? '/' + attr(el, 'AXSubrole') : '')];
      for (const n of ['AXTitle', 'AXDescription', 'AXIdentifier', 'AXValue']) {
        const v = attr(el, n);
        if (v !== null && v !== '' && typeof v !== 'object') bits.push(n.slice(2) + '=' + JSON.stringify(String(v).slice(0, 60)));
      }
      const f = frame(el);
      if (f) bits.push(`@${f.x},${f.y} ${f.w}x${f.h}`);
      out.push('  '.repeat(d) + bits.join(' '));
      if (d < max) for (const k of kids(el)) walk(k, d + 1);
    }
    const ws = proc.windows();
    (argv[3] !== undefined ? [ws[parseInt(argv[3], 10)]] : ws).forEach(w => walk(w, 0));
    return out.join('\n');
  }
  if (cmd === 'pressdefault') {
    // the bottom-right button of the front window: the default choice of Xcode's onboarding dialogs
    const buttons = [];
    function walk(el, d) {
      if (attr(el, 'AXRole') === 'AXButton' && !attr(el, 'AXSubrole')) buttons.push(el);
      if (d < 3) for (const k of kids(el)) walk(k, d + 1);
    }
    walk(proc.windows()[0], 0);
    const best = buttons.map(b => [b, frame(b)]).filter(([, f]) => f).sort((a, b) => (b[1].x + b[1].y) - (a[1].x + a[1].y))[0];
    if (!best) throw new Error('no button in the front window');
    best[0].actions.byName('AXPress').perform();
    return 'ok';
  }
  const [role, text, depth] = argv.slice(2);
  const el = search(role, text, parseInt(depth || '12', 10));
  if (cmd === 'find') return JSON.stringify(frame(el));
  if (cmd === 'press') { el.actions.byName('AXPress').perform(); return 'ok'; }
  if (cmd === 'focus') { el.attributes.byName('AXFocused').value = true; return 'ok'; }
  throw new Error('unknown command ' + cmd);
}
