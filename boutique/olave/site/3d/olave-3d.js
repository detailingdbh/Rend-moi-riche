/* OLAVE : t-shirts 3D de l'accueil. On les fait tourner au doigt ; un appui ne mène nulle part.
   WebGL 1 sans bibliothèque. Chaque t-shirt est un volume « gonflé » construit à partir de la
   silhouette de sa texture (face à gauche, dos à droite). Si WebGL ou une image manque, l'image fixe reste. */
(function () {
  'use strict';

  var VS = [
    'attribute vec3 aPos;attribute vec3 aNrm;attribute vec2 aUv;',
    'uniform mat4 uProj;uniform mat4 uView;uniform mat4 uModel;uniform mat4 uRot;',
    'varying vec2 vUv;varying vec3 vN;varying vec3 vW;',
    'void main(){vec4 w=uModel*vec4(aPos,1.0);vW=w.xyz;vN=(uRot*vec4(aNrm,0.0)).xyz;vUv=aUv;gl_Position=uProj*uView*w;}'
  ].join('');
  var FS = [
    'precision mediump float;',
    'uniform sampler2D uTex;uniform vec3 uEye;uniform float uBright;',
    'varying vec2 vUv;varying vec3 vN;varying vec3 vW;',
    'void main(){',
    ' vec4 t=texture2D(uTex,vUv);',
    ' if(t.a<0.02)discard;',
    ' vec3 N=normalize(vN);vec3 V=normalize(uEye-vW);',
    ' float key=max(dot(N,normalize(vec3(-0.45,0.6,0.9))),0.0);',
    ' float ember=max(dot(N,normalize(vec3(0.35,-0.85,-0.3))),0.0);',
    ' float rim=pow(1.0-max(dot(N,V),0.0),2.5);',
    ' vec3 c=t.rgb*(0.7+0.4*key);',
    ' c+=t.a*(vec3(0.85,0.88,0.93)*rim*0.10+vec3(1.0,0.42,0.16)*ember*0.16);',
    ' gl_FragColor=vec4(c*uBright,t.a);',
    '}'
  ].join('');

  /* ---------- petites matrices 4x4 (colonne par colonne, comme WebGL) ---------- */
  function mul(a, b) {
    var o = new Float32Array(16);
    for (var c = 0; c < 4; c++) for (var r = 0; r < 4; r++) {
      o[c * 4 + r] = a[r] * b[c * 4] + a[4 + r] * b[c * 4 + 1] + a[8 + r] * b[c * 4 + 2] + a[12 + r] * b[c * 4 + 3];
    }
    return o;
  }
  function ident() { return new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); }
  function trans(x, y, z) { var m = ident(); m[12] = x; m[13] = y; m[14] = z; return m; }
  function scale(s) { var m = ident(); m[0] = m[5] = m[10] = s; return m; }
  function rotY(a) { var m = ident(), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[2] = -s; m[8] = s; m[10] = c; return m; }
  function rotZ(a) { var m = ident(), c = Math.cos(a), s = Math.sin(a); m[0] = c; m[1] = s; m[4] = -s; m[5] = c; return m; }
  function persp(fovy, asp, n, f) {
    var t = 1 / Math.tan(fovy / 2), m = new Float32Array(16);
    m[0] = t / asp; m[5] = t; m[10] = (f + n) / (n - f); m[11] = -1; m[14] = 2 * f * n / (n - f);
    return m;
  }

  /* ---------- volume du t-shirt à partir de la silhouette ---------- */
  function buildMesh(img, aspect) {
    var GW = 60, GH = Math.round(GW * aspect), x, y, i, j, k;
    var cv = document.createElement('canvas'); cv.width = GW; cv.height = GH;
    var cx = cv.getContext('2d');
    cx.imageSmoothingEnabled = true; cx.imageSmoothingQuality = 'high';
    cx.drawImage(img, 0, 0, img.width / 2, img.height, 0, 0, GW, GH);
    var px = cx.getImageData(0, 0, GW, GH).data;
    var inside = new Uint8Array(GW * GH);
    for (k = 0; k < GW * GH; k++) inside[k] = px[k * 4 + 3] > 128 ? 1 : 0;

    // distance au bord (chanfrein 3-4), en cases
    var BIG = 1e6, d = new Float32Array(GW * GH);
    for (k = 0; k < GW * GH; k++) d[k] = inside[k] ? BIG : 0;
    function at(x, y) { return x < 0 || y < 0 || x >= GW || y >= GH ? 0 : d[y * GW + x]; }
    for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
      k = y * GW + x; if (!d[k]) continue;
      d[k] = Math.min(d[k], at(x - 1, y) + 3, at(x, y - 1) + 3, at(x - 1, y - 1) + 4, at(x + 1, y - 1) + 4);
    }
    for (y = GH - 1; y >= 0; y--) for (x = GW - 1; x >= 0; x--) {
      k = y * GW + x; if (!d[k]) continue;
      d[k] = Math.min(d[k], at(x + 1, y) + 3, at(x, y + 1) + 3, at(x + 1, y + 1) + 4, at(x - 1, y + 1) + 4);
    }
    // profil arrondi, lissé
    var h = new Float32Array(GW * GH), mx = 0;
    for (k = 0; k < GW * GH; k++) { h[k] = Math.sqrt(d[k] / 3); if (h[k] > mx) mx = h[k]; }
    for (var pass = 0; pass < 4; pass++) {
      var h2 = new Float32Array(GW * GH);
      for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
        k = y * GW + x; if (!inside[k]) continue;
        var s = h[k] * 4, n = 4;
        if (x > 0) { s += h[k - 1]; n++; } if (x < GW - 1) { s += h[k + 1]; n++; }
        if (y > 0) { s += h[k - GW]; n++; } if (y < GH - 1) { s += h[k + GW]; n++; }
        h2[k] = s / n;
      }
      h = h2;
    }
    var DEPTH = 0.085;
    for (k = 0; k < GW * GH; k++) h[k] = DEPTH * Math.pow(h[k] / mx, 0.85);

    // cases gardées : la silhouette + une case autour (le bord net vient de la texture)
    var keep = new Uint8Array(GW * GH);
    for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
      if (!inside[y * GW + x]) continue;
      for (j = -1; j <= 1; j++) for (i = -1; i <= 1; i++) {
        var xx = x + i, yy = y + j;
        if (xx >= 0 && yy >= 0 && xx < GW && yy < GH) keep[yy * GW + xx] = 1;
      }
    }
    // hauteur aux sommets (coins des cases)
    var VW = GW + 1, VH = GH + 1, hv = new Float32Array(VW * VH);
    function hc(x, y) { return x < 0 || y < 0 || x >= GW || y >= GH ? 0 : h[y * GW + x]; }
    for (j = 0; j < VH; j++) for (i = 0; i < VW; i++) hv[j * VW + i] = (hc(i - 1, j - 1) + hc(i, j - 1) + hc(i - 1, j) + hc(i, j)) / 4;
    function hvAt(i, j) { i = Math.max(0, Math.min(VW - 1, i)); j = Math.max(0, Math.min(VH - 1, j)); return hv[j * VW + i]; }

    var NV = VW * VH, pos = new Float32Array(NV * 2 * 3), nrm = new Float32Array(NV * 2 * 3), uv = new Float32Array(NV * 2 * 2);
    var dx = 1 / GW, dy = aspect / GH;
    for (j = 0; j < VH; j++) for (i = 0; i < VW; i++) {
      var v = j * VW + i, b = v + NV, u = i / GW, t = j / GH, hh = hv[v];
      var gx = (hvAt(i + 1, j) - hvAt(i - 1, j)) / (2 * dx);
      var gy = (hvAt(i, j - 1) - hvAt(i, j + 1)) / (2 * dy);
      var len = Math.sqrt(gx * gx + gy * gy + 1);
      var X = u - 0.5, Y = (0.5 - t) * aspect;
      pos.set([X, Y, hh], v * 3); nrm.set([-gx / len, -gy / len, 1 / len], v * 3); uv.set([u * 0.5, t], v * 2);
      pos.set([X, Y, -hh], b * 3); nrm.set([-gx / len, -gy / len, -1 / len], b * 3); uv.set([0.5 + (1 - u) * 0.5, t], b * 2);
    }
    var idx = [];
    for (y = 0; y < GH; y++) for (x = 0; x < GW; x++) {
      if (!keep[y * GW + x]) continue;
      var a = y * VW + x, bb = a + 1, c = a + VW, dd = c + 1;
      idx.push(a, c, dd, a, dd, bb);
      idx.push(a + NV, dd + NV, c + NV, a + NV, bb + NV, dd + NV);
    }
    return { pos: pos, nrm: nrm, uv: uv, idx: new Uint16Array(idx) };
  }

  function Stage(root) {
    this.root = root;
    this.canvas = root.querySelector('canvas');
    var cfg = root.querySelector('script[type="application/json"]');
    this.cfg = JSON.parse(cfg.textContent);
    this.reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  Stage.prototype.start = function () {
    var self = this, gl = this.canvas.getContext('webgl', { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: 'low-power' });
    if (!gl) return;
    this.gl = gl;
    var wide = (this.canvas.clientWidth || 400) * Math.min(window.devicePixelRatio || 1, 2) >= 900;
    Promise.all(this.cfg.shirts.map(function (s) {
      return new Promise(function (ok, ko) {
        var im = new Image(); im.crossOrigin = 'anonymous'; im.decoding = 'async';
        im.onload = function () { ok(im); }; im.onerror = ko;
        im.src = wide ? s.src_large : s.src;
      });
    })).then(function (imgs) {
      self.setup(imgs, wide);
    }).catch(function () { /* l'image fixe reste affichée */ });
  };

  Stage.prototype.setup = function (imgs, wide) {
    var gl = this.gl, self = this;
    function sh(type, src) { var s = gl.createShader(type); gl.shaderSource(s, src); gl.compileShader(s); return s; }
    var p = gl.createProgram();
    gl.attachShader(p, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(p, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(p);
    if (!gl.getProgramParameter(p, gl.LINK_STATUS)) return;
    gl.useProgram(p);
    this.loc = {};
    ['aPos', 'aNrm', 'aUv'].forEach(function (n) { self.loc[n] = gl.getAttribLocation(p, n); });
    ['uProj', 'uView', 'uModel', 'uRot', 'uTex', 'uEye', 'uBright'].forEach(function (n) { self.loc[n] = gl.getUniformLocation(p, n); });
    var aniso = gl.getExtension('EXT_texture_filter_anisotropic') || gl.getExtension('WEBKIT_EXT_texture_filter_anisotropic');
    var TW = wide ? 2048 : 1024, TH = TW / 2;

    this.shirts = this.cfg.shirts.map(function (s, n) {
      var img = imgs[n], aspect = img.height / (img.width / 2), m = buildMesh(img, aspect);
      var o = { conf: s, aspect: aspect, count: m.idx.length, buf: {} };
      [['pos', m.pos], ['nrm', m.nrm], ['uv', m.uv]].forEach(function (e) {
        o.buf[e[0]] = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, o.buf[e[0]]); gl.bufferData(gl.ARRAY_BUFFER, e[1], gl.STATIC_DRAW);
      });
      o.ibo = gl.createBuffer(); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, o.ibo); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.idx, gl.STATIC_DRAW);
      var cv = document.createElement('canvas'); cv.width = TW; cv.height = TH;
      var c2 = cv.getContext('2d'); c2.imageSmoothingQuality = 'high'; c2.drawImage(img, 0, 0, TW, TH);
      o.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, o.tex);
      gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, cv);
      gl.generateMipmap(gl.TEXTURE_2D);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      if (aniso) gl.texParameterf(gl.TEXTURE_2D, aniso.TEXTURE_MAX_ANISOTROPY_EXT, Math.min(4, gl.getParameter(aniso.MAX_TEXTURE_MAX_ANISOTROPY_EXT)));
      o.angle = Math.PI; o.vel = 0; o.mode = 'rest'; o.rest = Math.PI; o.amp = 1; o.phase = n * 2.1;
      return o;
    });
    gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE);
    gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA);
    gl.uniform1i(this.loc.uTex, 0);

    this.bind();
    this.resize();
    if (window.ResizeObserver) new ResizeObserver(function () { self.resize(); }).observe(this.canvas);
    else window.addEventListener('resize', function () { self.resize(); });
    this.visible = true;
    if (window.IntersectionObserver) new IntersectionObserver(function (es) {
      self.visible = es[0].isIntersecting; if (self.visible) self.loop();
    }).observe(this.canvas);
    this.canvas.addEventListener('webglcontextlost', function () { self.root.classList.remove('is-3d'); self.dead = true; });
    this.last = performance.now(); this.time = 0;
    this.loop();
    requestAnimationFrame(function () { self.root.classList.add('is-3d'); });
  };

  Stage.prototype.resize = function () {
    var c = this.canvas, r = Math.min(window.devicePixelRatio || 1, 2);
    var w = Math.max(1, Math.round(c.clientWidth * r)), h = Math.max(1, Math.round(c.clientHeight * r));
    if (c.width !== w || c.height !== h) { c.width = w; c.height = h; }
    var asp = w / h, fov = 28 * Math.PI / 180, tn = Math.tan(fov / 2), narrow = asp < 1.4;
    var a = this.shirts[0].aspect;
    var dist = Math.max((a / 2) / (narrow ? 0.9 : 0.84) / tn, (1 / (narrow ? 0.62 : 0.25)) / (2 * tn * asp));
    this.layout = {
      fov: fov, asp: asp, dist: dist,
      side: narrow ? 0.74 : 0.86, back: -0.6, sideScale: 0.9, tilt: narrow ? 0.07 : 0.06
    };
    this.proj = persp(fov, asp, 0.1, 40);
    this.view = trans(0, 0, -dist);
  };

  Stage.prototype.placement = function (n) {
    var L = this.layout;
    if (n === 1) return { x: 0, y: 0, z: 0, s: 1, tilt: 0, bright: 1 };
    var sgn = n === 0 ? -1 : 1;
    return { x: sgn * L.side, y: -0.02, z: L.back, s: L.sideScale, tilt: -sgn * L.tilt, bright: 0.8 };
  };

  // position à l'écran (px CSS) du centre d'un t-shirt et de sa demi-largeur
  Stage.prototype.screenOf = function (n) {
    var P = this.placement(n), L = this.layout, depth = L.dist - P.z, tn = Math.tan(L.fov / 2);
    var W = this.canvas.clientWidth, H = this.canvas.clientHeight;
    var sx = W / 2 / (tn * L.asp * depth);
    return { x: W / 2 + P.x * sx, y: H / 2 - P.y * sx, half: 0.5 * P.s * sx, halfH: 0.5 * P.s * this.shirts[n].aspect * sx };
  };

  Stage.prototype.bind = function () {
    var self = this, c = this.canvas, drag = null;
    c.addEventListener('pointerdown', function (e) {
      var r = c.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, pick = -1, best = 1e9;
      // le t-shirt du centre passe devant ; sinon on prend le plus proche
      [1, 0, 2].forEach(function (n) {
        var s = self.screenOf(n);
        if (pick < 0 && Math.abs(x - s.x) < s.half * 0.95 && Math.abs(y - s.y) < s.halfH) pick = n;
      });
      if (pick < 0) [0, 1, 2].forEach(function (n) {
        var dx = Math.abs(x - self.screenOf(n).x); if (dx < best) { best = dx; pick = n; }
      });
      var o = self.shirts[pick];
      drag = { id: e.pointerId, o: o, x: e.clientX, t: performance.now(), k: Math.PI * 1.1 / (2 * self.screenOf(pick).half) };
      o.mode = 'drag'; o.vel = 0;
      try { c.setPointerCapture(e.pointerId); } catch (err) {}
      self.root.classList.add('is-touched');
      self.loop();
    });
    c.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var now = performance.now(), dt = Math.max(1, now - drag.t) / 1000, da = (e.clientX - drag.x) * drag.k;
      drag.o.angle += da;
      drag.o.vel = drag.o.vel * 0.6 + (da / dt) * 0.4;
      drag.x = e.clientX; drag.t = now;
    });
    function end(e) {
      if (!drag || e.pointerId !== drag.id) return;
      var o = drag.o;
      if (performance.now() - drag.t > 80) o.vel = 0;
      o.vel = Math.max(-14, Math.min(14, o.vel));
      o.mode = 'spin'; o.amp = 0;
      drag = null;
      self.loop();
    }
    c.addEventListener('pointerup', end);
    c.addEventListener('pointercancel', end);
  };

  Stage.prototype.step = function (dt) {
    var A = this.reduce ? 0 : 0.3, busy = false, t = this.time;
    this.shirts.forEach(function (o) {
      if (o.mode === 'drag') { busy = true; return; }
      if (o.mode === 'spin') {
        o.angle += o.vel * dt; o.vel *= Math.exp(-1.6 * dt); busy = true;
        if (Math.abs(o.vel) < 2) { o.mode = 'rest'; o.rest = Math.round(o.angle / Math.PI) * Math.PI; }
        return;
      }
      o.amp = Math.min(1, o.amp + dt / 2);
      var target = o.rest + A * o.amp * Math.sin(t * 0.55 + o.phase);
      var acc = -16 * (o.angle - target) - 8 * o.vel;
      o.vel += acc * dt; o.angle += o.vel * dt;
      if (A > 0 || Math.abs(o.vel) > 0.001 || Math.abs(o.angle - target) > 0.001) busy = true;
    });
    return busy;
  };

  Stage.prototype.loop = function () {
    var self = this;
    if (this.raf || this.dead) return;
    this.raf = requestAnimationFrame(function frame(now) {
      self.raf = 0;
      var dt = Math.min(0.05, (now - self.last) / 1000); self.last = now; self.time += dt;
      var busy = self.step(dt);
      self.draw();
      if (busy && self.visible && !document.hidden) self.loop();
    });
  };

  Stage.prototype.draw = function () {
    var gl = this.gl, L = this.layout, self = this;
    gl.viewport(0, 0, this.canvas.width, this.canvas.height);
    gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.uniformMatrix4fv(this.loc.uProj, false, this.proj);
    gl.uniformMatrix4fv(this.loc.uView, false, this.view);
    gl.uniform3f(this.loc.uEye, 0, 0, L.dist);
    [0, 2, 1].forEach(function (n) {
      var o = self.shirts[n], P = self.placement(n);
      var rot = mul(rotZ(P.tilt), rotY(o.angle));
      var model = mul(trans(P.x, P.y, P.z), mul(rot, scale(P.s)));
      gl.uniformMatrix4fv(self.loc.uModel, false, model);
      gl.uniformMatrix4fv(self.loc.uRot, false, rot);
      gl.uniform1f(self.loc.uBright, P.bright);
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, o.tex);
      [['pos', 'aPos', 3], ['nrm', 'aNrm', 3], ['uv', 'aUv', 2]].forEach(function (e) {
        gl.bindBuffer(gl.ARRAY_BUFFER, o.buf[e[0]]);
        gl.enableVertexAttribArray(self.loc[e[1]]);
        gl.vertexAttribPointer(self.loc[e[1]], e[2], gl.FLOAT, false, 0, 0);
      });
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, o.ibo);
      gl.drawElements(gl.TRIANGLES, o.count, gl.UNSIGNED_SHORT, 0);
    });
  };

  function init() {
    var nodes = document.querySelectorAll('[data-olave-3d]:not([data-ready])');
    for (var i = 0; i < nodes.length; i++) {
      nodes[i].setAttribute('data-ready', '');
      try { new Stage(nodes[i]).start(); } catch (e) { /* l'image fixe reste */ }
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
  document.addEventListener('shopify:section:load', init);
})();
