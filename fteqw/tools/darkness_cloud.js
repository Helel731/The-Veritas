// ## The Veritas - The Darkness as a cloud of shadow, for any preview page: loads darkness_cloud_model.json
// (written by make_shadow_cloud.py) into a three.js scene and moves it by rules each frame, exactly as on
// its own page (shadow_smoke_preview.html): the masses churn, swell and roll round his heart, the wisps curl,
// the fine fragments stream away, the crimson eyes breathe and blink and hide from behind, and the Stone Wand
// turns at his heart with its gold beat. It can also fade him in and out as a whole through a fixed 4 x 4
// pixel dither, so a page can change him into another form (Pan, Heilong) and back.
//
// Use:  const cloud = DarknessCloud.load(scene, { url, position, scale });
//       each frame: cloud.update(time, dt, camera); cloud.setFade(0..1);
(function () {
  "use strict";
  const TAU = Math.PI * 2;
  const DITHER = "float dkBy2(vec2 a){ a = floor(a); return fract(dot(a, vec2(0.5, a.y * 0.75))); }\nfloat dkBy4(vec2 a){ return dkBy2(0.5 * a) * 0.25 + dkBy2(a); }\n";

  function load(scene, opts) {
    opts = opts || {};
    const THREE = window.THREE;
    const U = { uTime: { value: 0 }, uFade: { value: 1 } };
    const cloud = { ready: false, lumps: [], wisps: [], frags: [], fade: 1, nextBlink: 4, blinkT: -1 };

    // every material fades through the dither; the shadow's own masses also churn and thin towards their edges
    function prepare(mat, shadow) {
      mat.onBeforeCompile = (sh) => {
        sh.uniforms.uTime = U.uTime; sh.uniforms.uFade = U.uFade;
        if (shadow) {
          sh.vertexShader = sh.vertexShader
            .replace("void main() {", "uniform float uTime;\nvoid main() {")
            .replace("#include <begin_vertex>", `#include <begin_vertex>
              vec3 q = position;
              transformed += vec3(sin(q.y * 9.0 + uTime * 1.7 + q.z * 5.0), sin(q.z * 8.0 + uTime * 1.3 + q.x * 6.0), sin(q.x * 10.0 + uTime * 1.9 + q.y * 4.0)) * 0.022
                           + vec3(sin(q.z * 21.0 - uTime * 2.6), sin(q.x * 19.0 + uTime * 2.2), sin(q.y * 23.0 - uTime * 2.9)) * 0.008;`);
        }
        sh.fragmentShader = sh.fragmentShader.replace("void main() {",
          "uniform float uFade;\n" + DITHER + "void main() {\n if (dkBy4(gl_FragCoord.xy) + 0.03125 > uFade) discard;");
        if (shadow) sh.fragmentShader = sh.fragmentShader.replace("#include <normal_fragment_maps>",
          "#include <normal_fragment_maps>\n float facing = abs(dot(normalize(normal), normalize(vViewPosition)));\n if (dkBy4(gl_FragCoord.xy) > smoothstep(0.04, 0.42, facing) + 0.06) discard;");
      };
      return mat;
    }
    const starMat = prepare(new THREE.MeshLambertMaterial({ flatShading: true, side: THREE.DoubleSide, emissive: new THREE.Color(0xffd700), emissiveIntensity: 0 }));
    const eyeLight = new THREE.PointLight(0xc8102e, 0.5, 0.4, 2);
    const heart = new THREE.PointLight(0xffc640, 0, 0.7, 2);
    const glowTex = (() => { const c = document.createElement("canvas"); c.width = c.height = 64; const x = c.getContext("2d"); const g = x.createRadialGradient(32, 32, 0, 32, 32, 32);
      g.addColorStop(0, "rgba(255,255,255,1)"); g.addColorStop(1, "rgba(255,255,255,0)"); x.fillStyle = g; x.fillRect(0, 0, 64, 64); return new THREE.CanvasTexture(c); })();

    fetch(opts.url || "darkness_cloud_model.json").then((r) => r.json()).then((j) => {
      const bin = atob(j.data), buf = new Uint8Array(bin.length);
      for (let i = 0; i < bin.length; i++) buf[i] = bin.charCodeAt(i);
      new THREE.GLTFLoader().parse(buf.buffer, "", (gl) => {
        const root = gl.scene, mats = {};
        root.traverse((o) => {
          if (!o.isMesh) return;
          const name = o.material.name;
          if (!mats[name]) {
            const map = o.material.map; map.magFilter = map.minFilter = THREE.NearestFilter; map.generateMipmaps = false;
            mats[name] = name === "cloud_eyes" ? prepare(new THREE.MeshBasicMaterial({ map, side: THREE.DoubleSide, toneMapped: false, depthTest: false }))
              : name === "wand_star" ? Object.assign(starMat, { map })
              : name === "wand_stone" ? prepare(new THREE.MeshLambertMaterial({ map, flatShading: true, side: THREE.DoubleSide }))
              : prepare(new THREE.MeshLambertMaterial({ map, flatShading: true, side: THREE.DoubleSide, alphaTest: 0.5 }), true);
          }
          o.material = mats[name];
          o.castShadow = name !== "cloud_eyes"; o.frustumCulled = false;
          if (name === "cloud_eyes") o.renderOrder = 5;
        });
        if (opts.position) root.position.copy(opts.position);
        if (opts.scale) root.scale.setScalar(opts.scale);
        scene.add(root);
        cloud.root = root; cloud.body = root.getObjectByName("cloud"); cloud.wand = root.getObjectByName("wand");
        cloud.body.add(eyeLight); eyeLight.position.set(0, 0.12, 0.36);
        cloud.body.add(heart);
        root.traverse((o) => {
          const e = o.userData || {};
          if (/^(core|middle_|outer_)/.test(o.name) && o.parent === cloud.body) cloud.lumps.push({ o, p0: o.position.clone(), ph: e.phase || 0, layer: e.layer });
          if (/^wisp_/.test(o.name)) cloud.wisps.push({ o, ph: e.phase || 0, turn: e.turn || 1 });
          if (/^frag_/.test(o.name)) cloud.frags.push({ o, p0: o.position.clone(), s0: o.scale.x, ph: e.phase || 0, dir: new THREE.Vector3().fromArray(e.dir || [0, 1, 0]) });
        });
        cloud.eyes = ["eye_L", "eye_R"].map((n) => root.getObjectByName(n));
        for (const e of cloud.eyes) {
          const sp = new THREE.Sprite(new THREE.SpriteMaterial({ map: glowTex, color: new THREE.Color(0xe3242f).convertSRGBToLinear(), transparent: true, opacity: 0.4, depthWrite: false, depthTest: false, blending: THREE.AdditiveBlending, toneMapped: false }));
          sp.renderOrder = 6; sp.scale.set(0.085, 0.04, 1); sp.position.z = 0.006; e.add(sp); e.userData.glow = sp;
        }
        cloud.ready = true;
        root.visible = cloud.fade > 0.001;
      });
    }).catch(() => {});

    cloud.setFade = (f) => { cloud.fade = f; U.uFade.value = f; if (cloud.root) cloud.root.visible = f > 0.001; };

    cloud.update = (time, dt, camera) => {
      U.uTime.value = time;
      if (!cloud.ready || !cloud.root.visible) return;
      cloud.body.position.set(0.03 * Math.sin(time * 0.23), 1.10 + 0.05 * Math.sin(time * 0.6), 0.02 * Math.sin(time * 0.31));
      cloud.body.rotation.y = 0.12 * Math.sin(time * 0.11);
      for (const l of cloud.lumps) {
        const k = l.layer === "core" ? 0.02 : 0.05;
        const s = 1 + k * Math.sin(time * 0.7 + l.ph * TAU);
        l.o.scale.set(s, 1 + k * Math.sin(time * 0.55 + l.ph * 9), s);
        l.o.rotation.set(0.08 * Math.sin(time * 0.2 + l.ph * 5), 0.25 * Math.sin(time * 0.13 + l.ph * 7), 0.06 * Math.sin(time * 0.17 + l.ph * 3));
        l.o.position.copy(l.p0).multiplyScalar(1 + 0.06 * Math.sin(time * 0.4 + l.ph * 11));
        if (l.layer !== "core") {
          const a = time * (0.10 + 0.14 * l.ph) * (l.ph > 0.5 ? 1 : -1);
          const x = l.o.position.x, z = l.o.position.z;
          l.o.position.x = x * Math.cos(a) + z * Math.sin(a); l.o.position.z = -x * Math.sin(a) + z * Math.cos(a);
          l.o.position.y += 0.04 * Math.sin(time * 0.8 + l.ph * 13);
        }
      }
      for (const w of cloud.wisps) w.o.rotation.set(0.45 * Math.sin(time * 0.7 + w.ph * TAU), 0.35 * Math.sin(time * 0.5 + w.ph * 4), w.turn * 0.5 * Math.sin(time * 0.6 + w.ph * 7));
      for (const f of cloud.frags) {
        const life = ((time / (2 + f.ph * 2.5) + f.ph) % 1 + 1) % 1;
        const sw = life * 1.2 * (f.ph > 0.5 ? 1 : -1);
        const px = f.p0.x * Math.cos(sw) + f.p0.z * Math.sin(sw), pz = -f.p0.x * Math.sin(sw) + f.p0.z * Math.cos(sw);
        f.o.position.set(px, f.p0.y, pz).addScaledVector(f.dir, life * 0.3); f.o.position.y += life * 0.14;
        f.o.scale.setScalar(Math.max(1e-4, f.s0 * Math.min(1, life * 5) * (1 - life)));
        f.o.rotation.set(life * 3 + f.ph * 9, life * 2, 0);
      }
      if (time > cloud.nextBlink && cloud.blinkT < 0) cloud.blinkT = 0;
      let open = 1;
      if (cloud.blinkT >= 0) { cloud.blinkT += dt; open = cloud.blinkT < 0.15 ? 0.1 : 1; if (cloud.blinkT > 0.15) { cloud.blinkT = -1; cloud.nextBlink = time + 5 + Math.random() * 7; } }
      const glow = 0.85 + 0.15 * Math.sin(time * 1.3);
      const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(cloud.body.getWorldQuaternion(new THREE.Quaternion()));
      const toCam = camera.position.clone().sub(cloud.body.getWorldPosition(new THREE.Vector3())).normalize();
      const shown = fwd.dot(toCam) > 0.25;
      for (const e of cloud.eyes) { e.visible = shown; e.scale.set(1, open, 1); e.userData.glow.material.opacity = 0.4 * glow * open * cloud.fade; }
      eyeLight.intensity = 0.5 * glow * open * cloud.fade;
      const beat = Math.pow(Math.max(0, Math.sin(time * TAU / 4)), 8);
      cloud.wand.rotation.set(0.06 * Math.sin(time * 0.37), time * TAU / 12, 0.05 * Math.sin(time * 0.29));
      starMat.emissiveIntensity = 0.08 + 0.5 * beat;
      heart.intensity = (0.2 + 1.6 * beat) * cloud.fade;
    };
    return cloud;
  }
  window.DarknessCloud = { load };
})();
