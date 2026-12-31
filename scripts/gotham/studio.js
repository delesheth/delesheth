// One scene on one page. window.at(phase) draws the frame: scene in HDR, bloom, tone map, then the text layer.
import { SCENES } from './scenes.js';
const name = new URLSearchParams(location.search).get('s'), S = { w: 1200, L: 6, wind: 0, bloom: .4, ...SCENES[name] };
const SS = 2, W = S.w * SS, H = S.h * SS, frame = document.querySelector('#frame'), cv = document.querySelector('canvas'), svg = document.querySelector('svg');
frame.style.cssText = `width:${S.w}px;height:${S.h}px`; svg.setAttribute('viewBox', `0 0 ${S.w} ${S.h}`); cv.width = W; cv.height = H;
const gl = cv.getContext('webgl2', { preserveDrawingBuffer: true, alpha: false }); gl.getExtension('EXT_color_buffer_float'); gl.getExtension('OES_texture_float_linear');
const src = async (f) => { const r = await fetch(`glsl/${f}.glsl`); if (!r.ok) throw Error('missing shader ' + f); return r.text(); };
const VS = '#version 300 es\nvoid main(){vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(p*2.-1.,0,1);}';
function program(fs) {
  const p = gl.createProgram();
  for (const [t, s] of [[gl.VERTEX_SHADER, VS], [gl.FRAGMENT_SHADER, fs]]) {
    const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o);
    if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw Error(name + ': ' + gl.getShaderInfoLog(o)); gl.attachShader(p, o);
  }
  gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); return p;
}
function target(w, h) {
  const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA16F, w, h);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h };
}
const HEAD = '#version 300 es\nprecision highp float;uniform vec2 uR;out vec4 O;uniform sampler2D a,b,c;uniform vec2 uD;uniform float uB;\n';
const BLUR = HEAD + `void main(){vec2 u=gl_FragCoord.xy/uR;vec3 s=vec3(0);float w=0.;for(int i=-12;i<=12;i++){float f=float(i),g=exp(-f*f/50.);vec3 k=texture(a,u+uD*f/uR).rgb;s+=g*(uB>0.?min(max(k-uB,0.),4.):k);w+=g;}O=vec4(s/w,1);}`;
const POST = HEAD + `float n(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec2 u=gl_FragCoord.xy/uR;vec3 k=texture(a,u).rgb+uB*(texture(b,u).rgb*.9+texture(c,u).rgb*1.1);
vec2 q=u-.5;k*=1.-.75*dot(q,q);k*=1.7;k=clamp(k*(2.51*k+.03)/(k*(2.43*k+.59)+.14),0.,1.);k=pow(k,vec3(1./2.2));O=vec4(k+(n(gl_FragCoord.xy)-.5)/255.,1);}`;
const draw = (p, to, set, tex = []) => {
  gl.bindFramebuffer(gl.FRAMEBUFFER, to ? to.f : null); gl.viewport(0, 0, to ? to.w : W, to ? to.h : H); gl.useProgram(p);
  const at = (n) => gl.getUniformLocation(p, n); gl.uniform2f(at('uR'), to ? to.w : W, to ? to.h : H); set(at);
  tex.forEach((x, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, x.t); gl.uniform1i(at('abc'[i]), i); }); gl.drawArrays(gl.TRIANGLES, 0, 3);
};
const main = program((await Promise.all(['common', 'batman', 'figure', name].map(src))).join('\n')), blur = program(BLUR), post = program(POST);
const icons = await (await fetch('assets/icons.json')).json();
const A = target(W, H), q = [4, 16].map((d) => [0, 1].map(() => target(Math.ceil(W / d), Math.ceil(H / d))));
window.at = (p) => {
  draw(main, A, (u) => { gl.uniform1f(u('uP'), p); gl.uniform1f(u('uL'), S.L); gl.uniform1f(u('uWind'), S.wind); });
  let from = A;
  q.forEach(([x, y], i) => { draw(blur, x, (u) => { gl.uniform2f(u('uD'), 1, 0); gl.uniform1f(u('uB'), i ? 0 : .38); }, [from]); draw(blur, y, (u) => { gl.uniform2f(u('uD'), 0, 1); gl.uniform1f(u('uB'), 0); }, [x]); from = y; });
  draw(post, null, (u) => gl.uniform1f(u('uB'), S.bloom), [A, q[0][1], q[1][1]]); gl.finish();
  svg.innerHTML = S.type ? S.type(p, icons) : '';
};
await Promise.all([500, 700].map((w) => document.fonts.load(`${w} 20px Chakra`)));
window.at(0); window.ready = true;
