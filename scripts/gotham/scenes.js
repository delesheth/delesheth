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
export const SCENES = {
  hero: { h: 560, L: 8, n: 80, q: 42, still: .2, wind: 1, type: (p) => dele(96, 158, 1.02, p)
    + '<text x="66" y="372" font-size="30" class="b" letter-spacing="7">QUANG ANH NGUYEN</text><text x="66" y="412" font-size="25" class="ash">AI agents, 3D offices, automation</text>' },
  avatar: { w: 1000, h: 1000, n: 1, still: .1, wind: .35, jpg: '../../avatar.jpg' },
};
