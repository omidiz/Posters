// Lichen: two chemicals growing over a carved stone
import { W, H, max, sheet, fit, put, small } from '../kit.js';

export default async function lichen({ d, S, bleed = 0, stage = {} }) {
  const tall = H + 2 * bleed,
    w = 562,
    h = 794,
    c = sheet(w, h),
    gl = c.getContext('webgl2', { preserveDrawingBuffer: true, antialias: false });
  const ok = gl && gl.getExtension('EXT_color_buffer_float') && (gl.getExtension('OES_texture_float_linear') || true);
  const m = sheet(w, h),
    mg = m.getContext('2d');
  mg.fillStyle = '#000';
  mg.fillRect(0, 0, w, h);
  mg.scale(w / W, h / H);
  const s1 = fit(mg, 'Lic', 'Ultra', 1000),
    s2 = fit(mg, 'hen', 'Ultra', 1023),
    title = g => {
      put(g, 'Lic', 'Ultra', s1, 50, 700);
      put(g, 'hen', 'Ultra', s2, 50, 1300);
    };
  mg.fillStyle = '#fff';
  title(mg);
  mg.fillRect(0, 0, W, 112);
  mg.fillRect(0, 1420, W, 200);
  if (!ok)
    return g => {
      g.fillStyle = '#e8a31c';
      g.fillRect(0, 0, W, H);
      g.fillStyle = '#2b3036';
      title(g);
      small(g, d, '#2b3036');
    };
  const VS = '#version 300 es\nin vec2 p;out vec2 v;void main(){v=p*.5+.5;gl_Position=vec4(p,0,1);}';
  const prog = fs => {
    const P = gl.createProgram();
    for (const [k, s] of [
      [gl.VERTEX_SHADER, VS],
      [
        gl.FRAGMENT_SHADER,
        '#version 300 es\nprecision highp float;in vec2 v;out vec4 o;uniform sampler2D a,m;uniform vec4 q;uniform vec2 z;' +
          fs,
      ],
    ]) {
      const x = gl.createShader(k);
      gl.shaderSource(x, s);
      gl.compileShader(x);
      if (!gl.getShaderParameter(x, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(x));
      gl.attachShader(P, x);
    }
    gl.linkProgram(P);
    return { P, u: n => gl.getUniformLocation(P, n) };
  };
  const step =
    prog(`void main(){vec2 e=1./z,c=texture(a,v).xy;vec2 l=-c+.2*(texture(a,v+vec2(e.x,0)).xy+texture(a,v-vec2(e.x,0)).xy+texture(a,v+vec2(0,e.y)).xy+texture(a,v-vec2(0,e.y)).xy)+.05*(texture(a,v+e).xy+texture(a,v-e).xy+texture(a,v+vec2(e.x,-e.y)).xy+texture(a,v+vec2(-e.x,e.y)).xy);
    float s=texture(m,vec2(v.x,1.-v.y)).r,F=.0545,K=.0620+s*.012,r=c.x*c.y*c.y;c+=vec2(l.x-r+F*(1.-c.x),.5*l.y+r-(F+K)*c.y);if(q.z>0.&&distance(v*z,q.xy)<q.z)c=vec2(1,0);o=vec4(clamp(c,0.,1.),0,1);}`);
  const show =
    prog(`uniform sampler2D w;uniform vec2 b;float B(vec2 u){vec2 p=u*z-.5,f=fract(p);p=floor(p);vec2 f2=f*f,f3=f2*f,a0=(1.-3.*f+3.*f2-f3)/6.,a1=(4.-6.*f2+3.*f3)/6.,a2=(1.+3.*f+3.*f2-3.*f3)/6.,a3=f3/6.,g0=a0+a1,g1=a2+a3,h0=(p-.5+a1/g0)/z,h1=(p+1.5+a3/g1)/z;return g0.y*(g0.x*texture(a,vec2(h0.x,h0.y)).y+g1.x*texture(a,vec2(h1.x,h0.y)).y)+g1.y*(g0.x*texture(a,vec2(h0.x,h1.y)).y+g1.x*texture(a,vec2(h1.x,h1.y)).y);}
    float h(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233)))*43758.5453);}float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+1.),f.x),f.y);}
    void main(){vec2 V=vec2(v.x,v.y*(1.+2.*b.x)-b.x),p=V*z,e=1./z;float g=B(V),dx=B(V+vec2(e.x*1.5,0))-B(V-vec2(e.x*1.5,0)),dy=B(V+vec2(0,e.y*1.5))-B(V-vec2(0,e.y*1.5));
    if(b.y>0.){float s=1.-smoothstep(b.y-.03,b.y,texture(w,vec2(V.x,1.-V.y)).r);g*=s;dx*=s;dy*=s;}float gr=n(p*1.1)*.5+n(p*.35)*.3+n(p*.06)*.5;
    vec3 st=mix(vec3(.17,.19,.225),vec3(.30,.325,.36),gr*.75);float r=n(p*.012+3.)*.65+n(p*.03)*.35;vec3 li=mix(vec3(.98,.56,.05),vec3(.80,.87,.62),smoothstep(.52,.58,r));li=mix(li,vec3(.95,.93,.84),smoothstep(.70,.74,r));
    float lit=clamp(.5+2.6*(dy-dx)*.8,0.,1.);li*=mix(.62,1.12,lit);float w=fwidth(g)*.8+.012,k=smoothstep(.17-w,.17+w,g);st*=1.-.45*smoothstep(.04,.16,g);o=vec4(mix(st,li,k),1);}`);
  gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
  gl.enableVertexAttribArray(0);
  gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
  for (const P of [step, show]) {
    gl.bindAttribLocation(P.P, 0, 'p');
    gl.linkProgram(P.P);
  }
  const tex = (data, f = gl.LINEAR) => {
    const x = gl.createTexture();
    gl.bindTexture(gl.TEXTURE_2D, x);
    for (const [k, v] of [
      [gl.TEXTURE_MIN_FILTER, f],
      [gl.TEXTURE_MAG_FILTER, f],
      [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE],
      [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE],
    ])
      gl.texParameteri(gl.TEXTURE_2D, k, v);
    return x;
  };
  const start = new Float32Array(w * h * 4),
    im = new Image();
  im.src = new URL('../lichen.png', import.meta.url);
  await im.decode();
  const og = sheet(w, h).getContext('2d', { willReadFrequently: true });
  og.drawImage(im, 0, 0);
  const px = og.getImageData(0, 0, w, h).data;
  for (let y = 0; y < h; y++)
    for (let x = 0; x < w; x++) {
      const i = (y * w + x) * 4,
        j = ((h - 1 - y) * w + x) * 4;
      start[j] = px[i] / 255;
      start[j + 1] = px[i + 1] / 510;
    }
  const half = gl.getExtension('OES_texture_float_linear') ? gl.RGBA32F : gl.RGBA16F,
    T = [0, 1].map(() => {
      const x = tex();
      gl.texImage2D(gl.TEXTURE_2D, 0, half, w, h, 0, gl.RGBA, gl.FLOAT, start);
      const f = gl.createFramebuffer();
      gl.bindFramebuffer(gl.FRAMEBUFFER, f);
      gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, x, 0);
      return { x, f };
    });
  const mt = tex();
  gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, m);
  let k = 0,
    hot = -99;
  const run = (n, p) => {
    gl.useProgram(step.P);
    gl.viewport(0, 0, w, h);
    gl.uniform1i(step.u('m'), 1);
    gl.uniform2f(step.u('z'), w, h);
    gl.uniform4f(step.u('q'), p?.on ? (p.x / W) * w : 0, p?.on ? h - (p.y / H) * h : 0, p?.on ? 13 : 0, 0);
    gl.activeTexture(gl.TEXTURE1);
    gl.bindTexture(gl.TEXTURE_2D, mt);
    gl.activeTexture(gl.TEXTURE0);
    for (let i = 0; i < n; i++) {
      gl.bindTexture(gl.TEXTURE_2D, T[k].x);
      k ^= 1;
      gl.bindFramebuffer(gl.FRAMEBUFFER, T[k].f);
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
  };
  const { grown } = stage; // in a film: how much of its life the lichen has had, 0 to 1
  if (grown) {
    const age = new Image(); // when each spot of it appeared
    age.src = new URL('../lichen-age.png', import.meta.url);
    await age.decode();
    gl.activeTexture(gl.TEXTURE2);
    tex();
    gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, age);
  }
  const look = now => {
    gl.useProgram(show.P);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.viewport(0, 0, c.width, c.height);
    gl.uniform2f(show.u('z'), w, h);
    gl.uniform1i(show.u('w'), 2);
    gl.uniform2f(show.u('b'), bleed / H, now);
    gl.activeTexture(gl.TEXTURE0);
    gl.bindTexture(gl.TEXTURE_2D, T[k].x);
    gl.drawArrays(gl.TRIANGLES, 0, 3);
  };
  let shown = -1;
  const draw = (g, t, p) => {
    if (p.on) hot = t;
    if (t - hot < 40) run(14, p);
    const big = p.still && S > 1.5 ? 4 : bleed && t < 2.9 ? 3 : 2; // a film starts close by
    if (c.width !== w * big) {
      c.width = w * big;
      c.height = Math.round((h * big * tall) / H);
    }
    const now = grown ? max(0.001, grown(t)) : 0;
    if (!grown || now !== shown) look(now);
    shown = now;
    g.drawImage(c, 0, -bleed, W, tall);
    g.fillStyle = 'rgba(255,255,255,.17)';
    g.save();
    g.translate(4, 5);
    title(g);
    g.restore();
    g.fillStyle = '#14171b';
    title(g);
    g.save();
    g.beginPath();
    g.fillStyle = '#22272d';
    g.translate(5, 7);
    g.globalCompositeOperation = 'source-atop';
    title(g);
    g.restore();
    g.globalCompositeOperation = 'source-over';
    small(g, d, '#f2eee0');
  };
  draw.free = () => gl.getExtension('WEBGL_lose_context')?.loseContext(); // browsers allow only a few of these at once
  return draw;
}
