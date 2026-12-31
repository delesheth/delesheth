// w, h: size. L: loop seconds. n: frames. q: WebP quality. still: phase kept for reduced motion. type(p): text layer at phase p
const G = { D: 'M0,0H70L100,30V120L70,150H0ZM32,32V118H57L68,107V43L57,32Z', E: 'M0,0H104L92,32H32V59H84L73,91H32V118H104L92,150H0Z', L: 'M0,0H32V118H104L92,150H0Z',
  D1: 'M-46,0H70L100,30V120L70,150H0V34ZM32,32V118H57L68,107V43L57,32Z', E2: 'M0,0H104L92,32H32V59H84L73,91H32V118H100L158,150H0Z' };
function dele(x, y, k, p) {
  const d = ['D1', 'E', 'L', 'E2'].map((c, i) => `<path transform="translate(${i * 116},0)" d="${G[c]}"/>`).join('');
  const on = (p > .555 && p < .57) || (p > .585 && p < .6) ? .3 : 1;
  return `<defs><filter id="gl" x="-20%" y="-40%" width="140%" height="180%"><feGaussianBlur stdDeviation="9"/></filter>
  <linearGradient id="fc" x2="0" y2="1"><stop stop-color="#2b060c"/><stop offset="1" stop-color="#0a0204"/></linearGradient></defs>
  <g transform="translate(${x},${y}) scale(${k})" fill-rule="evenodd"><g fill="none" stroke="#ff1a35" stroke-width="9" filter="url(#gl)" opacity="${.85 * on}">${d}</g>
  <g fill="url(#fc)" stroke="#ff1a35" stroke-width="4" opacity="${.35 + .65 * on}">${d}</g><g fill="none" stroke="#ffb3bb" stroke-width="1.1" opacity="${on}">${d}</g></g>`;
}
const t = (x, y, s, size = 25, cls = '', more = '') => `<text x="${x}" y="${y}" font-size="${size}" class="${cls}" ${more}>${s.replace(/&/g, '&amp;')}</text>`;
const width = (s, size) => { const c = document.createElement('canvas').getContext('2d'); c.font = `500 ${size}px Chakra`; return c.measureText(s).width; };
function card(no, role, name, line, points, tags) {
  let x = 48;
  return t(48, 56, no, 24, 'b red', 'letter-spacing="2"') + '<path d="M90,48H128" stroke="#ff1a35" stroke-width="3"/>' + t(142, 56, role, 22, 'b ash', 'letter-spacing="2"')
    + t(46, 118, name, 62, 'b') + t(48, 156, line, 26, 'red')
    + points.map((s, i) => `<path d="M49,${182 + i * 31}l9,6.5l-9,6.5z" fill="#ff1a35"/>` + t(70, 197 + i * 31, s, 23)).join('')
    + tags.map((s) => { const b = width(s, 21) + 28, o = `<path d="M${x + 9},279H${x + b}V${304}L${x + b - 9},313H${x}V288Z" fill="#111116" stroke="#4a4a52" stroke-width="1.5"/>` + t(x + 14, 303, s, 21); x += b + 12; return o; }).join('');
}
export const STACK = [['Frontend', [['typescript', 'TypeScript'], ['react', 'React'], ['threedotjs', 'Three.js'], ['vite', 'Vite']]],
  ['Backend', [['nodedotjs', 'Node.js'], ['hono', 'Hono'], ['sqlite', 'SQLite'], ['drizzle', 'Drizzle']]],
  ['AI', [['claude', 'Claude Code'], ['googlegemini', 'Gemini'], ['modelcontextprotocol', 'MCP'], ['meta', 'Meta Graph']]],
  ['Tooling', [['pnpm', 'pnpm'], ['vitest', 'Vitest'], ['git', 'Git'], ['githubactions', 'Actions']]]];
const windows = (p, icons) => STACK.map(([group, items], r) => t(44, 142 + r * 78, group, 28, 'b') + items.map(([icon, label], i) => {
  const x = 236 + i * 236, y = 100 + r * 78;
  return `<path transform="translate(${x + 20},${y + 19}) scale(1.17)" d="${icons[icon]}" fill="#e4e4e8"/>` + t(x + 60, y + 42, label, 25);
}).join('')).join('');
export const SCENES = {
  hero: { h: 560, L: 8, n: 80, q: 42, still: .2, wind: 1, type: (p) => dele(96, 158, 1.02, p)
    + '<text x="66" y="372" font-size="30" class="b" letter-spacing="7">QUANG ANH NGUYEN</text><text x="66" y="412" font-size="25" class="ash">AI agents, 3D offices, automation</text>' },
  signal: { h: 440, L: 8, n: 72, q: 42, still: .5, wind: .9, type: () => t(66, 196, 'Building AI teams', 42, 'b') + t(66, 246, 'you can watch at work.', 42, 'b red') },
  dive: { h: 440, L: 6, n: 66, q: 34, still: .15 },
  chase: { h: 360, L: 6, n: 66, q: 36, still: .1 },
  delebanana: { h: 330, L: 7, n: 60, q: 42, still: .2, type: () => card('01', 'CREATOR', 'delebanana', 'A marketing agency staffed by AI',
    ['Eight-room 3D office, live agent state', 'Research, scripts, short video, publishing', 'Reels to Facebook and Instagram'], ['TypeScript', 'React Three Fiber', 'Hono', 'SQLite']) },
  bflow: { h: 330, L: 7, n: 70, q: 40, still: .2, type: () => card('02', 'CONTRIBUTOR / BY QXBAO', 'bflow', 'Multi-agent software delivery',
    ['Built its 3D office and staff behaviors', 'Built the Director chat and launcher', 'Specs, tests and approvals at every step'], ['TypeScript', 'Three.js', 'SQLite']) },
  bint: { h: 330, L: 7, n: 64, q: 34, still: .2, type: () => card('03', 'CONTRIBUTOR / BY QXBAO', 'bint', 'Meta-harness for coding agents',
    ['Set up CI: lint, race tests, builds', 'One layer over Claude Code, Codex and more', 'Task manager with human review gates'], ['Go', 'GitHub Actions']) },
  stack: { h: 420, L: 8, n: 64, q: 42, still: .3, wind: .8, type: windows },
  dawn: { h: 300, L: 7, n: 56, q: 42, still: .2, wind: .7, type: () => t(66, 140, 'The night is over.', 42, 'b') + t(66, 190, "The work isn't.", 42, 'b') },
  avatar: { w: 1000, h: 1000, n: 1, still: .1, wind: .35, jpg: '../../avatar.jpg' },
};
