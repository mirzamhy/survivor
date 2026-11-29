// 9:16 Three.js Fortress Defense Engine — Matte War-Torn Human Fortress, Baked AO & Atmospheric Depth

import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import * as SkeletonUtils from 'three/addons/utils/SkeletonUtils.js';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import {
  ASSET_VER,
  ENV_PATHS,
  VFX_PATHS,
  SURVIVORS,
  WEAPONS,
  ZOMBIES,
  MUTANT_BOSSES,
  getTierMeta,
  getZombieTierMeta,
} from './catalog.js';
import { uiIconSvg, escapeHtml } from './icons.js';

const WEATHER_PRESETS = {
  war_dusk: {
    label: 'Senja Perang Atmosferik',
    topColor: 0x111a2c, midColor: 0x3f3136, horizonColor: 0x9b6246, groundColor: 0x221812,
    sunColor: 0xffb366, sunDir: [-0.62, 0.25, -0.74], sunSize: 0.055,
    cloudColor: 0x5c4742, cloudIntensity: 0.56,
    fogColor: 0x4b3a32, fogDensity: 0.0170,
    hemiSky: 0x6f89ad, hemiGround: 0x261b14, hemiInt: 0.62,
    keyColor: 0xffbc7d, keyPos: [-16, 12, 13], keyInt: 3.15,
    rimColor: 0x6ea0dc, rimPos: [14, 11, -12], rimInt: 0.85,
    fireInt: 4.8, fireHaloAlpha: 0.44, lampAlpha: 0.20, coneAlpha: 0.09,
    exposure: 1.08, envInt: 0.45,
    mudRough: 1.0, mudEnv: 0.24,
    rain: false, lightning: false,
    particleMode: 'embers', particleCount: 60, particleColor: 0xff9d47, particleSize: 0.13,
  },
  apoc_sunset: {
    label: 'Sore Senja Emas',
    topColor: 0x203252, midColor: 0x7c4838, horizonColor: 0xb87852, groundColor: 0x33241a,
    sunColor: 0xffc778, sunDir: [-0.66, 0.24, -0.71], sunSize: 0.062,
    cloudColor: 0x9e5f44, cloudIntensity: 0.48,
    fogColor: 0x805642, fogDensity: 0.0170,
    hemiSky: 0x9baec9, hemiGround: 0x34241a, hemiInt: 0.68,
    keyColor: 0xffcfa0, keyPos: [-18, 12, 14], keyInt: 3.10,
    rimColor: 0x78a5de, rimPos: [15, 12, -12], rimInt: 0.80,
    fireInt: 4.2, fireHaloAlpha: 0.40, lampAlpha: 0.15, coneAlpha: 0.09,
    exposure: 1.06, envInt: 0.44,
    mudRough: 1.0, mudEnv: 0.22,
    rain: false, lightning: false,
    particleMode: 'ash_embers', particleCount: 55, particleColor: 0xffae5c, particleSize: 0.12,
  },
  apoc_morning: {
    label: 'Pagi Berkabut',
    topColor: 0x4b6e94, midColor: 0x86a0b6, horizonColor: 0xb5b3aa, groundColor: 0x3a2b20,
    sunColor: 0xfff3d6, sunDir: [-0.45, 0.44, 0.77], sunSize: 0.045,
    cloudColor: 0xcfd6de, cloudIntensity: 0.42,
    fogColor: 0x9a9c98, fogDensity: 0.0165,
    hemiSky: 0xaec2d8, hemiGround: 0x443528, hemiInt: 0.80,
    keyColor: 0xfff0d8, keyPos: [-14, 18, 14], keyInt: 2.85,
    rimColor: 0x94b8e6, rimPos: [16, 13, -12], rimInt: 0.72,
    fireInt: 2.4, fireHaloAlpha: 0.22, lampAlpha: 0.0, coneAlpha: 0.0,
    exposure: 1.05, envInt: 0.48,
    mudRough: 1.0, mudEnv: 0.22,
    rain: false, lightning: false,
    particleMode: 'ash_embers', particleCount: 45, particleColor: 0xffe4b8, particleSize: 0.11,
  },
  apoc_noon: {
    label: 'Siang Cerah',
    topColor: 0x33639e, midColor: 0x759ec0, horizonColor: 0xbdb7aa, groundColor: 0x453528,
    sunColor: 0xfff8e6, sunDir: [-0.36, 0.62, 0.69], sunSize: 0.042,
    cloudColor: 0xe2e6ea, cloudIntensity: 0.36,
    fogColor: 0xa6a196, fogDensity: 0.0125,
    hemiSky: 0xc2d4e8, hemiGround: 0x4f3f31, hemiInt: 0.88,
    keyColor: 0xfff5e4, keyPos: [-12, 22, 13], keyInt: 3.20,
    rimColor: 0xaac4eb, rimPos: [16, 15, -12], rimInt: 0.68,
    fireInt: 2.0, fireHaloAlpha: 0.20, lampAlpha: 0.0, coneAlpha: 0.0,
    exposure: 1.04, envInt: 0.46,
    mudRough: 1.0, mudEnv: 0.20,
    rain: false, lightning: false,
    particleMode: 'ash_embers', particleCount: 45, particleColor: 0xf5ead8, particleSize: 0.10,
  },
  storm_rain: {
    label: 'Badai Hujan & Petir',
    topColor: 0x161f2c, midColor: 0x2c3948, horizonColor: 0x495666, groundColor: 0x1e1610,
    sunColor: 0xd6e6ff, sunDir: [-0.42, 0.36, 0.83], sunSize: 0.038,
    cloudColor: 0x526173, cloudIntensity: 0.68,
    fogColor: 0x3f4c59, fogDensity: 0.0215,
    hemiSky: 0x7b98b8, hemiGround: 0x221a14, hemiInt: 0.58,
    keyColor: 0xcfe0fc, keyPos: [-12, 18, 13], keyInt: 2.25,
    rimColor: 0x89b8f5, rimPos: [14, 12, -12], rimInt: 0.95,
    fireInt: 5.2, fireHaloAlpha: 0.50, lampAlpha: 0.22, coneAlpha: 0.11,
    exposure: 1.06, envInt: 0.52,
    mudRough: 0.86, mudEnv: 0.34,
    rain: true, lightning: true,
    particleMode: 'embers', particleCount: 50, particleColor: 0xff9a44, particleSize: 0.13,
  },
};

const DEATH_THEMES = {
  mutant_bile_juggernaut: { colors: [0xa3e635, 0x84cc16, 0x65a30d, 0x7f1d1d], poolColor: 0x3f6212, poolRad: 1.75, count: 22, impactDelay: 0.64, shake: 0.20, dustScale: 2.0, dustColor: 0x6b533b },
  mutant_rafflesia:       { colors: [0xdc2626, 0x991b1b, 0x84cc16, 0x4d7c0f], poolColor: 0x4c0519, poolRad: 1.40, count: 18, impactDelay: 0.58, shake: 0.11, dustScale: 1.5, dustColor: 0x6b533b },
  mutant_thorn_shroud:    { colors: [0xe2e8f0, 0x93c5fd, 0xcbd5e1, 0x475569], poolColor: 0x1e293b, poolRad: 1.20, count: 18, impactDelay: 0.56, shake: 0.10, dustScale: 1.4, dustColor: 0x94a3b8 },
  mutant_scythe_stalker:  { colors: [0x991b1b, 0x450a0a, 0xd6d3d1],           poolColor: 0x3b0a0a, poolRad: 1.25, count: 16, impactDelay: 0.54, shake: 0.09, dustScale: 1.4, dustColor: 0x6b533b },
  mutant_arachnid_maw:    { colors: [0xa6f214, 0x65a30d, 0x1e293b],           poolColor: 0x365314, poolRad: 1.30, count: 18, impactDelay: 0.50, shake: 0.10, dustScale: 1.5, dustColor: 0x6b533b },
  zombie_bloater_boomer:  { colors: [0xa3e635, 0x84cc16, 0x7f1d1d],           poolColor: 0x3f6212, poolRad: 1.15, count: 18, impactDelay: 0.56, shake: 0.14, dustScale: 1.4, dustColor: 0x6b533b },
  zombie_spitter_hazmat:  { colors: [0x84cc16, 0x991b1b, 0x4d7c0f],           poolColor: 0x365314, poolRad: 0.95, count: 14, impactDelay: 0.52, shake: 0.05, dustScale: 1.1, dustColor: 0x6b533b },
  zombie_juggernaut_brute:{ colors: [0xb91c1c, 0x7f1d1d, 0x334155],           poolColor: 0x3b0a0a, poolRad: 1.20, count: 16, impactDelay: 0.60, shake: 0.14, dustScale: 1.4, dustColor: 0x6b533b },
  _default:               { colors: [0xb91c1c, 0x7f1d1d, 0x450a0a],           poolColor: 0x3b0a0a, poolRad: 0.85, count: 12, impactDelay: 0.52, shake: 0.04, dustScale: 1.0, dustColor: 0x6b533b },
};

const MAX_DEATH_PUDDLES = 24;
export const HUMAN_BASE_X = -5.25;
export const ENEMY_STOP_X = -4.45;
export const SURV_MAX_ADVANCE_X = 7.60;
export const ENEMY_SPAWN_MIN_X = 11.20;
export const ENEMY_SPAWN_MAX_X = 13.80;

export function createArenaEngine(stageWrap, labelsLayer, audio, callbacks = {}) {
  const getStageSize = () => ({
    w: Math.max(240, stageWrap.clientWidth || 405),
    h: Math.max(360, stageWrap.clientHeight || 720),
  });

  const { w: initW, h: initH } = getStageSize();

  const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance' });
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 1.30));
  renderer.setSize(initW, initH, false);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.08;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap;
  stageWrap.insertBefore(renderer.domElement, stageWrap.firstChild);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(0x4b3a32);
  scene.fog = new THREE.FogExp2(0x4b3a32, 0.0170);

  const camera = new THREE.PerspectiveCamera(53, initW / initH, 0.1, 220);
  camera.position.set(-11.4, 16.2, 0.45);

  const controls = new OrbitControls(camera, renderer.domElement);
  controls.enableDamping = true;
  controls.dampingFactor = 0.08;
  controls.target.set(3.4, 0.2, -0.05);
  controls.maxPolarAngle = Math.PI * 0.485;
  controls.minDistance = 4.0;
  controls.maxDistance = 56.0;

  let manualOrbitPause = 0.0;
  controls.addEventListener('start', () => {
    manualOrbitPause = 4.5;
  });

  // High-contrast atmospheric lighting rig (warm key vs cool fill/rim for crisp 3D depth)
  const hemi = new THREE.HemisphereLight(0x6f89ad, 0x261b14, 0.62);
  scene.add(hemi);

  const keyLight = new THREE.DirectionalLight(0xffbc7d, 3.15);
  keyLight.position.set(-16, 12, 13);
  keyLight.target.position.set(3.0, 0, 0);
  scene.add(keyLight.target);
  keyLight.castShadow = true;
  keyLight.shadow.mapSize.set(1024, 1024);
  keyLight.shadow.camera.near = 2;
  keyLight.shadow.camera.far = 48;
  keyLight.shadow.camera.left = -13;
  keyLight.shadow.camera.right = 14;
  keyLight.shadow.camera.top = 11;
  keyLight.shadow.camera.bottom = -11;
  keyLight.shadow.bias = -0.0004;
  keyLight.shadow.normalBias = 0.025;
  scene.add(keyLight);

  const rimLight = new THREE.DirectionalLight(0x6ea0dc, 0.85);
  rimLight.position.set(14, 11, -12);
  scene.add(rimLight);

  const combatFlashLight = new THREE.PointLight(0xffcf70, 0, 10.0, 1.6);
  scene.add(combatFlashLight);
  const combatFlash = { timer: 0, dur: 0.08, maxInt: 6.0 };

  function triggerFlashLight(pos, colorHex, intensity = 5.5, duration = 0.075) {
    if (!pos) return;
    combatFlashLight.position.copy(pos);
    combatFlashLight.color.setHex(colorHex);
    combatFlashLight.intensity = intensity;
    combatFlash.maxInt = intensity;
    combatFlash.dur = Math.max(0.03, duration);
    combatFlash.timer = combatFlash.dur;
  }

  // Consolidated Fortress Gate fire light + Right-flank burning wreck fire light
  const fortressFireLight = new THREE.PointLight(0xff7722, 4.8, 11.0, 1.8);
  fortressFireLight.position.set(-4.55, 1.85, 0.0);
  scene.add(fortressFireLight);

  const midWreckFireLight = new THREE.PointLight(0xff6a1a, 3.6, 10.5, 1.8);
  midWreckFireLight.position.set(2.6, 1.45, 3.35);
  scene.add(midWreckFireLight);

  // Optional HDR Selective Bloom pipeline (default OFF for max sharpness & 60 FPS)
  const composerRT = new THREE.WebGLRenderTarget(initW, initH, {
    type: THREE.HalfFloatType,
    samples: 0,
  });
  const composer = new EffectComposer(renderer, composerRT);
  composer.setPixelRatio(renderer.getPixelRatio());
  composer.setSize(initW, initH);
  composer.addPass(new RenderPass(scene, camera));
  const bloomPass = new UnrealBloomPass(new THREE.Vector2(initW, initH), 0.22, 0.38, 1.28);
  composer.addPass(bloomPass);
  composer.addPass(new OutputPass());

  let bloomEnabled = false;

  function handleResize() {
    const { w, h } = getStageSize();
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    renderer.setSize(w, h, false);
    composer.setSize(w, h);
    bloomPass.setSize(w, h);
  }

  const resizeObs = new ResizeObserver(() => handleResize());
  resizeObs.observe(stageWrap);
  window.addEventListener('resize', handleResize);

  // Procedural sky dome + linear PMREM IBL reflections
  const skyUniforms = {
    uTopColor: { value: new THREE.Color(0x1b2436) },
    uMidColor: { value: new THREE.Color(0x5c3c36) },
    uHorizonColor: { value: new THREE.Color(0xa66b4c) },
    uGroundColor: { value: new THREE.Color(0x38281d) },
    uSunColor: { value: new THREE.Color(0xffb366) },
    uSunDir: { value: new THREE.Vector3(-0.62, 0.25, -0.74).normalize() },
    uSunSize: { value: 0.055 },
    uCloudColor: { value: new THREE.Color(0x735b54) },
    uCloudIntensity: { value: 0.56 },
    uTime: { value: 0.0 },
    uFlash: { value: 0.0 },
  };

  const skyVertShader = /* glsl */`
    varying vec3 vWorldDir;
    void main() {
      vWorldDir = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
    }
  `;

  const skyFragBody = /* glsl */`
    uniform vec3 uTopColor;
    uniform vec3 uMidColor;
    uniform vec3 uHorizonColor;
    uniform vec3 uGroundColor;
    uniform vec3 uSunColor;
    uniform vec3 uSunDir;
    uniform float uSunSize;
    uniform vec3 uCloudColor;
    uniform float uCloudIntensity;
    uniform float uTime;
    uniform float uFlash;
    varying vec3 vWorldDir;

    float hash21(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }
    float noise2(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      float a = hash21(i);
      float b = hash21(i + vec2(1.0, 0.0));
      float c = hash21(i + vec2(0.0, 1.0));
      float d = hash21(i + vec2(1.0, 1.0));
      return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
    }

    void main() {
      vec3 dir = normalize(vWorldDir);
      float h = clamp(dir.y, -1.0, 1.0);
      vec3 col;
      if (h >= 0.0) {
        float tMid = smoothstep(0.0, 0.24, h);
        float tTop = smoothstep(0.18, 0.78, h);
        col = mix(uHorizonColor, uMidColor, tMid);
        col = mix(col, uTopColor, tTop);
      } else {
        col = mix(uHorizonColor, uGroundColor, smoothstep(0.0, -0.25, h));
      }

      float sunDot = max(dot(dir, normalize(uSunDir)), 0.0);
      float halo = pow(sunDot, 10.0) * 0.42 + pow(sunDot, 48.0) * 0.55;
      float disc = smoothstep(cos(uSunSize * 1.45), cos(uSunSize * 0.65), sunDot);
      if (h > -0.04) {
        float vis = smoothstep(-0.04, 0.06, h);
        col += uSunColor * (halo * 0.65 + disc * 1.15) * vis;
      }

      if (dir.y > 0.01 && uCloudIntensity > 0.01) {
        vec2 uv = dir.xz / (dir.y + 0.18);
        vec2 wind = vec2(uTime * 0.014, uTime * 0.005);
        float c1 = noise2(uv * 0.90 + wind);
        float c2 = noise2(uv * 2.10 - wind * 1.4 + vec2(4.2, 1.9));
        float cloudMask = smoothstep(0.46, 0.84, c1 * 0.65 + c2 * 0.35);
        float elevFade = smoothstep(0.01, 0.22, dir.y) * smoothstep(0.96, 0.30, dir.y);
        vec3 cloudCol = mix(uCloudColor, uSunColor * 0.92, pow(sunDot, 6.0) * 0.40);
        cloudCol += vec3(0.55, 0.72, 1.0) * uFlash * (0.45 + 0.55 * c2);
        col = mix(col, cloudCol, cloudMask * elevFade * uCloudIntensity);
      }

      col += vec3(0.28, 0.38, 0.56) * uFlash * smoothstep(-0.05, 0.45, dir.y);
      gl_FragColor = vec4(col, 1.0);
  `;

  const skyMat = new THREE.ShaderMaterial({
    uniforms: skyUniforms,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    vertexShader: skyVertShader,
    fragmentShader: skyFragBody + /* glsl */`
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }
    `,
  });

  const skyEnvMat = new THREE.ShaderMaterial({
    uniforms: skyUniforms,
    side: THREE.BackSide,
    depthWrite: false,
    fog: false,
    toneMapped: false,
    vertexShader: skyVertShader,
    fragmentShader: skyFragBody + /* glsl */`
    }
    `,
  });

  const skyDome = new THREE.Mesh(new THREE.SphereGeometry(210, 32, 20), skyEnvMat);
  skyDome.frustumCulled = false;
  scene.add(skyDome);

  function syncBloomSkyMaterial() {
    const targetMat = bloomEnabled ? skyEnvMat : skyMat;
    if (skyDome.material !== targetMat) {
      skyDome.material = targetMat;
    }
  }

  const pmremGen = new THREE.PMREMGenerator(renderer);
  const skyEnvScene = new THREE.Scene();
  skyEnvScene.add(new THREE.Mesh(new THREE.SphereGeometry(20, 24, 14), skyEnvMat));
  let currentEnvRT = null;

  // Procedural sprite & decal textures
  function makeRadialTex(innerRgba, midRgba, outerRgba, size = 128) {
    const c = document.createElement('canvas');
    c.width = size; c.height = size;
    const ctx = c.getContext('2d');
    const g = ctx.createRadialGradient(size / 2, size / 2, 1, size / 2, size / 2, size / 2);
    g.addColorStop(0.0, innerRgba);
    g.addColorStop(0.42, midRgba);
    g.addColorStop(1.0, outerRgba);
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, size, size);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function makeMistCloudTex(size = 192) {
    const c = document.createElement('canvas');
    c.width = size; c.height = size;
    const ctx = c.getContext('2d');
    const puffs = [
      [0.50, 0.52, 0.44, 0.24], [0.34, 0.48, 0.30, 0.22],
      [0.66, 0.50, 0.30, 0.20], [0.48, 0.38, 0.28, 0.18],
    ];
    for (const [px, py, pr, pa] of puffs) {
      const g = ctx.createRadialGradient(px * size, py * size, 2, px * size, py * size, pr * size);
      g.addColorStop(0.0, `rgba(215, 228, 245, ${pa})`);
      g.addColorStop(0.55, `rgba(185, 204, 224, ${pa * 0.42})`);
      g.addColorStop(1.0, 'rgba(185, 204, 224, 0.0)');
      ctx.fillStyle = g;
      ctx.fillRect(0, 0, size, size);
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  function makeConeGradTex(size = 128) {
    const c = document.createElement('canvas');
    c.width = 16; c.height = size;
    const ctx = c.getContext('2d');
    const g = ctx.createLinearGradient(0, 0, 0, size);
    g.addColorStop(0.0, 'rgba(255, 225, 165, 0.85)');
    g.addColorStop(0.32, 'rgba(255, 210, 140, 0.36)');
    g.addColorStop(1.0, 'rgba(255, 195, 120, 0.0)');
    ctx.fillStyle = g;
    ctx.fillRect(0, 0, 16, size);
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  }

  const softGlowTex = makeRadialTex('rgba(255,255,255,1)', 'rgba(255,255,255,0.45)', 'rgba(255,255,255,0)', 128);
  const contactShadowTex = makeRadialTex('rgba(6,9,14,0.72)', 'rgba(6,9,14,0.34)', 'rgba(6,9,14,0)', 128);
  const mistCloudTex = makeMistCloudTex(192);
  const coneGradTex = makeConeGradTex(128);

  const splatterTex = (() => {
    const c = document.createElement('canvas');
    c.width = 128; c.height = 128;
    const ctx = c.getContext('2d');
    const blobs = [
      [64, 64, 34], [46, 52, 20], [82, 58, 18], [58, 84, 21],
      [76, 44, 15], [38, 72, 13], [90, 78, 12], [66, 36, 11],
      [26, 54, 7], [98, 50, 6], [42, 98, 7], [88, 96, 6],
    ];
    for (const [bx, by, br] of blobs) {
      const g = ctx.createRadialGradient(bx, by, br * 0.15, bx, by, br);
      g.addColorStop(0, 'rgba(255,255,255,0.96)');
      g.addColorStop(0.68, 'rgba(255,255,255,0.82)');
      g.addColorStop(1, 'rgba(255,255,255,0.0)');
      ctx.fillStyle = g;
      ctx.beginPath();
      ctx.arc(bx, by, br, 0, Math.PI * 2);
      ctx.fill();
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  })();

  // Atmosphere FX group
  const atmosphereGroup = new THREE.Group();
  scene.add(atmosphereGroup);

  const fireHaloMatN = new THREE.SpriteMaterial({
    map: softGlowTex, color: 0xff7b1c, transparent: true, opacity: 0.44,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
  });
  const fireHaloMatS = fireHaloMatN.clone();
  const fireHaloMatMidR = fireHaloMatN.clone();

  const fireHaloN = new THREE.Sprite(fireHaloMatN);
  fireHaloN.position.set(-4.55, 1.25, -2.35);
  fireHaloN.scale.set(2.1, 2.1, 1);
  atmosphereGroup.add(fireHaloN);

  const fireHaloS = new THREE.Sprite(fireHaloMatS);
  fireHaloS.position.set(-4.55, 1.25, 2.35);
  fireHaloS.scale.set(2.1, 2.1, 1);
  atmosphereGroup.add(fireHaloS);

  const fireHaloMidR = new THREE.Sprite(fireHaloMatMidR);
  fireHaloMidR.position.set(2.60, 1.20, 3.35);
  fireHaloMidR.scale.set(2.0, 2.0, 1);
  atmosphereGroup.add(fireHaloMidR);

  // Police cruiser alternating siren halos aligned cleanly to (+3.2, 1.54, -4.2)
  const policeHaloRed = new THREE.Sprite(new THREE.SpriteMaterial({
    map: softGlowTex, color: 0xff2820, transparent: true, opacity: 0.25,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
  }));
  policeHaloRed.position.set(3.15, 1.54, -3.90);
  policeHaloRed.scale.setScalar(1.55);
  atmosphereGroup.add(policeHaloRed);

  const policeHaloBlue = new THREE.Sprite(new THREE.SpriteMaterial({
    map: softGlowTex, color: 0x2688ff, transparent: true, opacity: 0.25,
    blending: THREE.AdditiveBlending, depthWrite: false, fog: false,
  }));
  policeHaloBlue.position.set(3.30, 1.54, -4.40);
  policeHaloBlue.scale.setScalar(1.55);
  atmosphereGroup.add(policeHaloBlue);

  // Watchtower Sweeping Searchlight Beam aligned to (-5.05, 4.95, -3.35)
  const searchlightPivot = new THREE.Group();
  searchlightPivot.position.set(-5.05, 4.95, -3.35);
  atmosphereGroup.add(searchlightPivot);

  const beamGeo = new THREE.CylinderGeometry(0.18, 2.35, 12.5, 14, 1, true);
  beamGeo.translate(0, -6.25, 0);
  const beamMat = new THREE.MeshBasicMaterial({
    map: coneGradTex, color: 0xfff0c2, transparent: true, opacity: 0.09,
    blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, fog: false,
  });
  const searchBeamMesh = new THREE.Mesh(beamGeo, beamMat);
  searchBeamMesh.rotation.z = Math.PI * 0.34;
  searchBeamMesh.rotation.x = 0.26;
  searchlightPivot.add(searchBeamMesh);

  // Low-altitude moody fog/mist drifting under the shattered highway overpass (East top)
  const roadMistMeta = [
    { x:  9.5, y: 0.85, z: -1.6, sx: 6.2, sy: 2.8, op: 0.12, phase: 0.2 },
    { x: 11.4, y: 1.05, z:  1.4, sx: 6.8, sy: 3.0, op: 0.14, phase: 1.4 },
    { x: 12.8, y: 1.15, z: -0.4, sx: 7.4, sy: 3.2, op: 0.16, phase: 2.3 },
    { x: 14.2, y: 1.25, z:  2.0, sx: 7.0, sy: 3.0, op: 0.14, phase: 3.5 },
    { x: 10.8, y: 0.78, z: -2.4, sx: 6.4, sy: 2.6, op: 0.12, phase: 4.4 },
    { x: 15.2, y: 1.35, z: -1.6, sx: 7.6, sy: 3.4, op: 0.15, phase: 5.2 },
  ].map((cfg) => {
    const sp = new THREE.Sprite(new THREE.SpriteMaterial({
      map: mistCloudTex, color: 0xaab8c8, transparent: true, opacity: cfg.op,
      depthWrite: false, fog: true,
    }));
    sp.position.set(cfg.x, cfg.y, cfg.z);
    sp.scale.set(cfg.sx, cfg.sy, 1);
    atmosphereGroup.add(sp);
    return { sprite: sp, baseX: cfg.x, baseZ: cfg.z, baseOp: cfg.op, phase: cfg.phase };
  });

  // Smoke plumes across Fortress Braziers + Mid-Right Burning Barrel
  const smokeEmitters = [
    { x: -4.55, y: 1.35, z: -2.35 },
    { x: -4.55, y: 1.35, z:  2.35 },
    { x:  2.60, y: 1.35, z:  3.35 },
  ];
  const SMOKE_COUNT = 12;
  const smokePos = new Float32Array(SMOKE_COUNT * 3);
  const smokeMeta = [];
  for (let i = 0; i < SMOKE_COUNT; i++) {
    const em = smokeEmitters[i % smokeEmitters.length];
    smokePos[i * 3 + 0] = em.x;
    smokePos[i * 3 + 1] = em.y + (i / SMOKE_COUNT) * 3.4;
    smokePos[i * 3 + 2] = em.z;
    smokeMeta.push({
      emitter: em,
      age: Math.random() * 4.0,
      maxAge: 3.4 + Math.random() * 1.4,
      vx: 0.20 + Math.random() * 0.22,
      vz: (Math.random() - 0.5) * 0.14,
    });
  }
  const smokeGeo = new THREE.BufferGeometry();
  smokeGeo.setAttribute('position', new THREE.BufferAttribute(smokePos, 3));
  const smokePoints = new THREE.Points(smokeGeo, new THREE.PointsMaterial({
    map: mistCloudTex, color: 0x7e8792, size: 2.0, transparent: true, opacity: 0.17,
    depthWrite: false, sizeAttenuation: true, fog: true,
  }));
  smokePoints.frustumCulled = false;
  atmosphereGroup.add(smokePoints);

  // Rain streaks
  const RAIN_COUNT = 380;
  const rainPos = new Float32Array(RAIN_COUNT * 6);
  const rainSeeds = new Float32Array(RAIN_COUNT * 3);
  for (let i = 0; i < RAIN_COUNT; i++) {
    const rx = (Math.random() - 0.5) * 38;
    const ry = Math.random() * 14;
    const rz = (Math.random() - 0.5) * 22;
    rainSeeds[i * 3 + 0] = rx; rainSeeds[i * 3 + 1] = ry; rainSeeds[i * 3 + 2] = rz;
    const i6 = i * 6;
    rainPos[i6 + 0] = rx; rainPos[i6 + 1] = ry; rainPos[i6 + 2] = rz;
    rainPos[i6 + 3] = rx - 0.10; rainPos[i6 + 4] = ry + 0.78; rainPos[i6 + 5] = rz - 0.03;
  }
  const rainGeo = new THREE.BufferGeometry();
  rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
  const rainLines = new THREE.LineSegments(rainGeo, new THREE.LineBasicMaterial({
    color: 0xaec8e8, transparent: true, opacity: 0.36, depthWrite: false, fog: true,
  }));
  rainLines.frustumCulled = false;
  rainLines.visible = false;
  atmosphereGroup.add(rainLines);

  // Embers / Ash
  const PARTICLE_MAX = 140;
  const partPos = new Float32Array(PARTICLE_MAX * 3);
  const partMeta = [];
  for (let i = 0; i < PARTICLE_MAX; i++) {
    partPos[i * 3 + 0] = (Math.random() - 0.5) * 30;
    partPos[i * 3 + 1] = Math.random() * 6.0;
    partPos[i * 3 + 2] = -8 + Math.random() * 14;
    partMeta.push({ phase: Math.random() * 6.28, spdY: 0.35 + Math.random() * 1.0, spdX: 0.25 + Math.random() * 0.45 });
  }
  const partGeo = new THREE.BufferGeometry();
  partGeo.setAttribute('position', new THREE.BufferAttribute(partPos, 3));
  const partMat = new THREE.PointsMaterial({
    map: softGlowTex, color: 0xff9d47, size: 0.13, transparent: true, opacity: 0.86,
    blending: THREE.AdditiveBlending, depthWrite: false, sizeAttenuation: true,
  });
  const floatPoints = new THREE.Points(partGeo, partMat);
  floatPoints.frustumCulled = false;
  atmosphereGroup.add(floatPoints);

  // GLTF loader & cache
  const loader = new GLTFLoader();
  const gltfCache = new Map();
  function loadGLB(url) {
    const fullUrl = url + ASSET_VER;
    if (!gltfCache.has(fullUrl)) {
      gltfCache.set(fullUrl, loader.loadAsync(fullUrl));
    }
    return gltfCache.get(fullUrl);
  }

  const unitRimUniforms = {
    uRimColor: { value: new THREE.Color(0x89b4fa) },
    uRimStrength: { value: 0.28 },
  };

  function applyUnitRimShader(mat) {
    if (!mat || !mat.isMeshStandardMaterial || mat.userData._hasRimShader) return;
    mat.userData._hasRimShader = true;
    mat.customProgramCacheKey = () => 'unit_fresnel_rim_v1';
    mat.onBeforeCompile = (shader) => {
      shader.uniforms.uRimColor = unitRimUniforms.uRimColor;
      shader.uniforms.uRimStrength = unitRimUniforms.uRimStrength;
      shader.fragmentShader = shader.fragmentShader
        .replace('#include <common>', '#include <common>\nuniform vec3 uRimColor;\nuniform float uRimStrength;')
        .replace(
          '#include <opaque_fragment>',
          `{
            float _rimNdotV = clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0);
            float _rimPow = pow(1.0 - _rimNdotV, 3.2) * uRimStrength;
            outgoingLight += uRimColor * _rimPow * (0.35 + 0.65 * diffuseColor.rgb);
          }
          #include <opaque_fragment>`
        );
    };
    mat.needsUpdate = true;
  }

  function prepShadows(root, envBoost = 1.25, isUnit = false) {
    root.traverse((o) => {
      if (o.isMesh || o.isSkinnedMesh) {
        o.castShadow = true;
        o.receiveShadow = true;
        o.frustumCulled = false;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        for (const mt of mats) {
          if (!mt) continue;
          if (isUnit) {
            applyUnitRimShader(mt);
            if (!mt.map && mt.isMeshStandardMaterial && !mt.userData._roughCohesed) {
              mt.userData._roughCohesed = true;
              mt.roughness = THREE.MathUtils.clamp(mt.roughness, 0.46, 0.88);
            }
          }
          if ('envMapIntensity' in mt) {
            mt.envMapIntensity = (isUnit && !mt.map) ? Math.min(envBoost, 0.95) : envBoost;
          }
        }
      }
    });
  }

  const envGroup = new THREE.Group();
  scene.add(envGroup);

  const envMaterialRefs = {};
  let baseWeatherId = 'war_dusk';
  let activeWeatherId = 'war_dusk';
  let stormTemporaryTimer = 0.0;
  let finalWaveActive = false;
  let lightningState = { timer: 4.5, flash: 0.0 };

  function rebuildEnvReflections(preset) {
    skyUniforms.uTopColor.value.setHex(preset.topColor);
    skyUniforms.uMidColor.value.setHex(preset.midColor);
    skyUniforms.uHorizonColor.value.setHex(preset.horizonColor);
    skyUniforms.uGroundColor.value.setHex(preset.groundColor);
    skyUniforms.uSunColor.value.setHex(preset.sunColor);
    skyUniforms.uSunDir.value.set(...preset.sunDir).normalize();
    skyUniforms.uSunSize.value = preset.sunSize;
    skyUniforms.uCloudColor.value.setHex(preset.cloudColor);
    skyUniforms.uCloudIntensity.value = preset.cloudIntensity;

    const nextRT = pmremGen.fromScene(skyEnvScene, 0.04);
    scene.environment = nextRT.texture;
    scene.environmentIntensity = preset.envInt;
    if (currentEnvRT) currentEnvRT.dispose();
    currentEnvRT = nextRT;
  }

  function applyWeatherPreset(weatherId, isTemporaryStorm = false) {
    activeWeatherId = WEATHER_PRESETS[weatherId] ? weatherId : 'war_dusk';
    if (!isTemporaryStorm && activeWeatherId !== 'storm_rain') {
      baseWeatherId = activeWeatherId;
    }
    const p = WEATHER_PRESETS[activeWeatherId];
    syncBloomSkyMaterial();
    rebuildEnvReflections(p);

    scene.background.setHex(p.fogColor);
    scene.fog.color.setHex(p.fogColor);
    scene.fog.density = p.fogDensity;
    renderer.toneMappingExposure = p.exposure;

    hemi.color.setHex(p.hemiSky);
    hemi.groundColor.setHex(p.hemiGround);
    hemi.intensity = p.hemiInt;

    keyLight.color.setHex(p.keyColor);
    keyLight.position.set(...p.keyPos);
    keyLight.intensity = p.keyInt;

    rimLight.color.setHex(finalWaveActive ? 0xff4d4d : p.rimColor);
    rimLight.position.set(...p.rimPos);
    rimLight.intensity = finalWaveActive ? p.rimInt + 0.45 : p.rimInt;
    unitRimUniforms.uRimColor.value.setHex(finalWaveActive ? 0xff5e5e : p.rimColor);
    unitRimUniforms.uRimStrength.value = finalWaveActive ? 0.36 : 0.28;

    if (envMaterialRefs.Mat_Env_MudWet) {
      envMaterialRefs.Mat_Env_MudWet.roughness = p.mudRough;
      envMaterialRefs.Mat_Env_MudWet.metalness = 0.0;
      envMaterialRefs.Mat_Env_MudWet.envMapIntensity = p.mudEnv;
    }

    rainLines.visible = p.rain;
    beamMat.opacity = p.coneAlpha;
    partMat.color.setHex(p.particleColor);
    partMat.size = p.particleSize;
    partMat.blending = p.particleMode === 'ash_embers' ? THREE.NormalBlending : THREE.AdditiveBlending;
    partGeo.setDrawRange(0, Math.min(PARTICLE_MAX, p.particleCount));
    lightningState.flash = p.lightning ? 1.0 : 0.0;
    lightningState.timer = 2.4 + Math.random() * 4.5;
    skyUniforms.uFlash.value = lightningState.flash;
  }

  // Human Fortress Gate Defense Shield Visual (no Zombie Base)
  const humanShieldMat = new THREE.MeshStandardMaterial({
    color: 0x22c55e, emissive: 0x22c55e, emissiveIntensity: 0.68,
    transparent: true, opacity: 0.24, roughness: 0.2, metalness: 0.1,
    side: THREE.DoubleSide, depthWrite: false,
  });
  const humanShieldMesh = new THREE.Mesh(new THREE.PlaneGeometry(2.65, 2.25), humanShieldMat);
  humanShieldMesh.rotation.y = Math.PI / 2;
  humanShieldMesh.position.set(HUMAN_BASE_X, 1.15, 0);
  scene.add(humanShieldMesh);

  let humanBaseHpRatio = 1.0;
  let humanSparkCooldown = 0.0;

  function setHumanBaseVisual(ratio) {
    humanBaseHpRatio = Math.max(0, Math.min(1, ratio));
    const col = humanBaseHpRatio > 0.55 ? 0x22c55e : (humanBaseHpRatio > 0.28 ? 0xf59e0b : 0xef4444);
    humanShieldMat.color.setHex(col);
    humanShieldMat.emissive.setHex(col);
    humanShieldMesh.visible = humanBaseHpRatio > 0.001;
  }

  function flashBaseHit() {
    spawnTimedVfx(VFX_PATHS.spark, new THREE.Vector3(HUMAN_BASE_X + 0.3, 1.0, (Math.random() - 0.5) * 1.8), new THREE.Vector3(1, 0, 0), { scale: 1.0, life: 0.24 });
  }

  // Simulation pools
  const units = [];
  const activeVfx = [];
  const activeProjectiles = [];
  const floatLabels = [];
  const deathParticles = [];
  const deathDecals = [];
  const pendingDeathImpacts = [];
  const transientProps = [];

  let nextUid = 1;
  let paused = false;
  let camMode = 'siege_lane';
  let zoomScale = 1.0;
  const _desiredTarget = new THREE.Vector3(3.4, 0.2, -0.05);
  const _desiredBasePos = new THREE.Vector3(-11.4, 16.2, 0.45);
  const _desiredCamPos = new THREE.Vector3();
  let rageTimer = 0.0;
  let hordeRageTimer = 0.0;
  let squadShieldTimer = 0.0;
  let cameraShake = 0.0;
  let hitStopTimer = 0.0;
  let slowMoScale = 1.0;
  let slowMoTimer = 0.0;
  let dramaticFocus = null;

  const _shakeVec = new THREE.Vector3();
  const _hitFlashColEnemy = new THREE.Color(0xffe6d0);
  const _hitFlashColSurv = new THREE.Color(0xff4040);
  const _tmpVec = new THREE.Vector3();
  const _turnDummy = new THREE.Object3D();

  const contactShadowGeo = new THREE.PlaneGeometry(1, 1);
  const contactShadowMat = new THREE.MeshBasicMaterial({
    map: contactShadowTex, transparent: true, opacity: 0.58, depthWrite: false,
    polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -1,
  });

  function addContactShadow(group, radius = 0.80) {
    const mat = contactShadowMat.clone();
    const decal = new THREE.Mesh(contactShadowGeo, mat);
    decal.rotation.x = -Math.PI / 2;
    decal.position.y = 0.012;
    decal.scale.set(radius * 2.0, radius * 2.0, 1);
    group.add(decal);
    return { mesh: decal, mat, baseRad: radius, baseOpacity: mat.opacity };
  }

  const tierRingGeo = new THREE.RingGeometry(0.42, 0.56, 24);
  const chunkGeo = new THREE.IcosahedronGeometry(0.065, 0);
  const dustRingGeo = new THREE.RingGeometry(0.30, 0.52, 24);

  // Shared superweapon, laser, missile & sentry geometries (zero per-shot allocations)
  const tracerGeo = new THREE.CylinderGeometry(0.032, 0.020, 0.48, 6);
  const sniperTracerGeo = new THREE.CylinderGeometry(0.044, 0.024, 1.45, 6);
  const unitBeamGeo = new THREE.CylinderGeometry(1.0, 1.0, 1.0, 10, 1, true);
  const reticleOuterGeo = new THREE.RingGeometry(0.92, 1.00, 24);
  const reticleInnerGeo = new THREE.RingGeometry(0.36, 0.43, 16);
  const missileNoseGeo = new THREE.ConeGeometry(0.11, 0.34, 8);
  const missileBodyGeo = new THREE.CylinderGeometry(0.11, 0.11, 0.78, 8);
  const missileFinGeo = new THREE.BoxGeometry(0.38, 0.24, 0.024);
  const missileFlameGeo = new THREE.ConeGeometry(0.095, 0.46, 6);
  const laserDotGeo = new THREE.SphereGeometry(0.058, 6, 6);
  const sentryBaseGeo = new THREE.CylinderGeometry(0.16, 0.28, 0.32, 6);
  const sentryHeadGeo = new THREE.BoxGeometry(0.44, 0.22, 0.26);
  const sentryBarrelGeo = new THREE.CylinderGeometry(0.028, 0.032, 0.56, 6);
  const sentryOpticGeo = new THREE.BoxGeometry(0.08, 0.06, 0.14);
  const bioGlobGeo = new THREE.IcosahedronGeometry(0.22, 1);

  const missileBodyMat = new THREE.MeshStandardMaterial({ color: 0x475569, roughness: 0.45, metalness: 0.65 });
  const missileNoseMat = new THREE.MeshStandardMaterial({ color: 0xef4444, roughness: 0.38, metalness: 0.25, emissive: 0x7f1d1d, emissiveIntensity: 0.35 });
  const missileFinMat = new THREE.MeshStandardMaterial({ color: 0xf59e0b, roughness: 0.42, metalness: 0.45 });
  const missileFlameMat = new THREE.MeshBasicMaterial({ color: 0xffb703, transparent: true, opacity: 0.92, blending: THREE.AdditiveBlending, depthWrite: false });
  const sentryMetalMat = new THREE.MeshStandardMaterial({ color: 0x334155, roughness: 0.45, metalness: 0.65 });
  const sentryTrimMat = new THREE.MeshStandardMaterial({ color: 0x64748b, roughness: 0.42, metalness: 0.75 });
  const sentryOpticMat = new THREE.MeshBasicMaterial({ color: 0x38bdf8 });

  const scorchCraterTex = (() => {
    const c = document.createElement('canvas');
    c.width = 128; c.height = 128;
    const ctx = c.getContext('2d');
    const g = ctx.createRadialGradient(64, 64, 6, 64, 64, 62);
    g.addColorStop(0.0, 'rgba(18,14,12,0.96)');
    g.addColorStop(0.45, 'rgba(28,22,18,0.84)');
    g.addColorStop(0.75, 'rgba(42,32,24,0.42)');
    g.addColorStop(1.0, 'rgba(0,0,0,0.0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(64, 64, 62, 0, Math.PI * 2);
    ctx.fill();
    // Subtle jagged blast rays
    ctx.strokeStyle = 'rgba(15,12,10,0.55)';
    ctx.lineWidth = 4;
    for (let i = 0; i < 10; i++) {
      const a = (i / 10) * Math.PI * 2 + 0.2;
      ctx.beginPath();
      ctx.moveTo(64 + Math.cos(a) * 18, 64 + Math.sin(a) * 18);
      ctx.lineTo(64 + Math.cos(a) * 56, 64 + Math.sin(a) * 56);
      ctx.stroke();
    }
    const tex = new THREE.CanvasTexture(c);
    tex.colorSpace = THREE.SRGBColorSpace;
    return tex;
  })();

  const WATCHTOWER_LASER_ORIGIN = new THREE.Vector3(-6.15, 4.95, -3.25);
  const SENTRY_SLOTS = [
    new THREE.Vector3(-4.25, 0.68, -2.15),
    new THREE.Vector3(-4.25, 0.68,  2.15),
  ];
  const activeSentries = [];
  let orbitalLaserActive = false;
  const MAX_SCORCH_DECALS = 14;

  const _upAxis = new THREE.Vector3(0, 1, 0);
  const _beamDir = new THREE.Vector3();
  const _beamMid = new THREE.Vector3();
  const _bezP = new THREE.Vector3();
  const _bezT = new THREE.Vector3();

  function orientBeamBetween(mesh, pA, pB, radius) {
    _beamDir.subVectors(pB, pA);
    const len = _beamDir.length();
    if (len < 1e-4) {
      mesh.visible = false;
      return;
    }
    mesh.visible = true;
    _beamDir.multiplyScalar(1 / len);
    _beamMid.addVectors(pA, pB).multiplyScalar(0.5);
    mesh.position.copy(_beamMid);
    mesh.quaternion.setFromUnitVectors(_upAxis, _beamDir);
    mesh.scale.set(radius, len, radius);
  }

  function evalQuadBezier(outPos, outTan, p0, p1, p2, u) {
    const inv = 1 - u;
    const a = inv * inv;
    const b = 2 * inv * u;
    const c = u * u;
    outPos.set(
      a * p0.x + b * p1.x + c * p2.x,
      a * p0.y + b * p1.y + c * p2.y,
      a * p0.z + b * p1.z + c * p2.z,
    );
    if (outTan) {
      outTan.set(
        2 * inv * (p1.x - p0.x) + 2 * u * (p2.x - p1.x),
        2 * inv * (p1.y - p0.y) + 2 * u * (p2.y - p1.y),
        2 * inv * (p1.z - p0.z) + 2 * u * (p2.z - p1.z),
      );
    }
  }

  function buildMissileGroup() {
    const grp = new THREE.Group();
    const body = new THREE.Mesh(missileBodyGeo, missileBodyMat);
    const nose = new THREE.Mesh(missileNoseGeo, missileNoseMat);
    nose.position.y = 0.56;
    const finA = new THREE.Mesh(missileFinGeo, missileFinMat);
    finA.position.y = -0.30;
    const finB = new THREE.Mesh(missileFinGeo, missileFinMat);
    finB.position.y = -0.30;
    finB.rotation.y = Math.PI * 0.5;
    const flame = new THREE.Mesh(missileFlameGeo, missileFlameMat);
    flame.position.y = -0.60;
    flame.rotation.x = Math.PI;
    grp.add(body, nose, finA, finB, flame);
    grp.userData.flame = flame;
    return grp;
  }

  function pickSurvivorClips(weaponId, availableClips) {
    const w = WEAPONS[weaponId] || WEAPONS.m4;
    const has = (name) => Boolean(availableClips[name]);
    const rWalk = has('Rifle_Walk_Cycle') ? 'Rifle_Walk_Cycle' : 'Rifle_Idle_Ready';
    const rRun = has('Rifle_Run_Cycle') ? 'Rifle_Run_Cycle' : rWalk;
    if (w.cls === 'pistol') {
      return {
        idle: has('Pistol_Idle_Ready') ? 'Pistol_Idle_Ready' : 'Rifle_Idle_Ready',
        aim: has('Pistol_Aim_ADS') ? 'Pistol_Aim_ADS' : 'Pistol_Idle_Ready',
        walk: rWalk, run: rRun,
        attack: has('Pistol_Shoot_Recoil') ? 'Pistol_Shoot_Recoil' : 'Rifle_Shoot_Recoil',
        skill: 'Pistol_Reload_Tactical',
        hit: 'Hit_React',
        death: 'Zombie_Death_Fall',
      };
    }
    if (w.cls === 'bow') {
      return {
        idle: has('Bow_Idle_Ready') ? 'Bow_Idle_Ready' : 'Rifle_Idle_Ready',
        aim: has('Bow_Aim_Draw') ? 'Bow_Aim_Draw' : 'Bow_Idle_Ready',
        walk: rWalk, run: rRun,
        attack: has('Bow_Shoot_Release') ? 'Bow_Shoot_Release' : 'Bow_Aim_Draw',
        skill: 'Bow_Aim_Draw',
        hit: 'Hit_React',
        death: 'Zombie_Death_Fall',
      };
    }
    if (w.cls === 'melee') {
      const mIdle = has('Melee_Idle_Ready') ? 'Melee_Idle_Ready' : 'Rifle_Idle_Ready';
      const mWalk = has('Melee_Walk_Cycle') ? 'Melee_Walk_Cycle' : rWalk;
      const mRun  = has('Melee_Run_Cycle') ? 'Melee_Run_Cycle' : rRun;
      return {
        idle: mIdle, aim: mIdle, walk: mWalk, run: mRun,
        attack: has('Melee_Swing') ? 'Melee_Swing' : 'Rifle_Shoot_Recoil',
        skill: has('Melee_Heavy_Slash') ? 'Melee_Heavy_Slash' : 'Melee_Swing',
        hit: 'Hit_React',
        death: 'Zombie_Death_Fall',
      };
    }
    return {
      idle: 'Rifle_Idle_Ready',
      aim: 'Rifle_Aim_ADS',
      walk: rWalk, run: rRun,
      attack: 'Rifle_Shoot_Recoil',
      skill: 'Rifle_Reload_Tactical',
      hit: 'Hit_React',
      death: 'Zombie_Death_Fall',
    };
  }

  function playClip(unit, clipName, loopOnce = false, fade = 0.14, clipSpeed = 1.0, exclusive = false) {
    if (!clipName) return null;
    const clip = unit.clipsByName[clipName];
    if (!clip) return null;
    if (unit.currentClip === clipName && !loopOnce) {
      if (unit.currentAction) {
        unit.currentAction.enabled = true;
        unit.currentAction.setEffectiveWeight(1.0);
        unit.currentAction.timeScale = clipSpeed;
      }
      return unit.currentAction;
    }

    const nextAct = unit.mixer.clipAction(clip);
    if (exclusive) {
      for (const c of Object.values(unit.clipsByName)) {
        const existing = unit.mixer.existingAction(c);
        if (existing && existing !== nextAct && existing.isRunning()) existing.fadeOut(fade);
      }
    }
    nextAct.reset();
    nextAct.enabled = true;
    nextAct.setEffectiveWeight(1.0);
    nextAct.timeScale = clipSpeed;
    if (loopOnce) {
      nextAct.setLoop(THREE.LoopOnce, 1);
      nextAct.clampWhenFinished = true;
    } else {
      nextAct.setLoop(THREE.LoopRepeat, Infinity);
      nextAct.clampWhenFinished = false;
    }
    nextAct.play();
    if (!exclusive && unit.currentAction && unit.currentAction !== nextAct) {
      unit.currentAction.crossFadeTo(nextAct, fade, false);
    }
    unit.currentAction = nextAct;
    unit.currentClip = clipName;
    return nextAct;
  }

  function createUnitHUD(unit) {
    const el = document.createElement('div');
    el.className = `unit-hud ${unit.kind}${unit.isBoss ? ' boss-unit' : ''}${unit.isSultan ? ' sultan' : ''}`;
    el.innerHTML = `
      <div class="unit-name"></div>
      <div class="hp-track"><div class="hp-fill ${unit.kind}"></div></div>
    `;
    unit.nameEl = el.querySelector('.unit-name');
    unit.hpFillEl = el.querySelector('.hp-fill');
    labelsLayer.appendChild(el);
    unit.hudEl = el;
    syncUnitHUDText(unit);
  }

  function syncUnitHUDText(unit) {
    if (!unit.nameEl) return;
    if (unit.team === 'survivor') {
      const icon = unit.level >= 8 || unit.isSultan
        ? uiIconSvg('crown', 11)
        : (unit.isVip ? uiIconSvg('star', 10) : '');
      const wShort = escapeHtml(WEAPONS[unit.weaponId]?.id?.toUpperCase() || 'GUN');
      unit.nameEl.innerHTML = `${icon}<span>${escapeHtml(unit.ownerName)} • L${unit.level} ${wShort}</span>`;
    } else if (unit.isBoss) {
      unit.nameEl.innerHTML = unit.ownerName
        ? `${uiIconSvg('crown', 11)}<span>@${escapeHtml(unit.ownerName)} [${escapeHtml(unit.shortName)}]</span>`
        : `${uiIconSvg('skull', 11)}<span>${escapeHtml(unit.shortName)}</span>`;
    } else if (unit.isInfected) {
      unit.nameEl.innerHTML = `${uiIconSvg('biohazard', 11)}<span>@${escapeHtml(unit.ownerName)}</span>`;
    } else if (unit.ownerName) {
      unit.nameEl.innerHTML = `${uiIconSvg('skull', 11)}<span>@${escapeHtml(unit.ownerName)} • L${unit.level || 1}</span>`;
    } else {
      unit.nameEl.textContent = unit.shortName;
    }
  }

  function spawnFloatingText(worldPos, text, color = '#fbbf24', sizePx = 13, iconName = null) {
    const el = document.createElement('div');
    el.className = 'float-dmg';
    el.style.color = color;
    el.style.fontSize = `${sizePx}px`;
    if (iconName) {
      el.innerHTML = `${uiIconSvg(iconName, Math.max(12, sizePx))}<span>${escapeHtml(text)}</span>`;
    } else {
      el.textContent = text;
    }
    labelsLayer.appendChild(el);
    floatLabels.push({ el, pos: worldPos.clone(), life: 0.80, maxLife: 0.80 });
  }

  function prepareCorpseMaterials(unit) {
    if (unit.corpseMats) return;
    const list = [];
    unit.model.traverse((o) => {
      if (!(o.isMesh || o.isSkinnedMesh) || !o.material) return;
      const wasArr = Array.isArray(o.material);
      const srcArr = wasArr ? o.material : [o.material];
      const clonedArr = srcArr.map((mt) => {
        if (!mt) return mt;
        const c = mt.clone();
        if (c.userData && !c.userData._hasRimShader) applyUnitRimShader(c);
        list.push({
          mat: c,
          origColor: c.color ? c.color.clone() : null,
          origEmissive: c.emissive ? c.emissive.clone() : null,
          origEmissiveInt: ('emissiveIntensity' in c) ? c.emissiveIntensity : null,
          origRough: ('roughness' in c) ? c.roughness : null,
        });
        return c;
      });
      o.material = wasArr ? clonedArr : clonedArr[0];
    });
    unit.corpseMats = list;
  }

  function disposeUnit(unit) {
    if (unit.corpseMats) {
      for (const entry of unit.corpseMats) entry.mat.dispose();
      unit.corpseMats = null;
    }
    if (unit.sniperLaser) {
      scene.remove(unit.sniperLaser.beam);
      scene.remove(unit.sniperLaser.dot);
      unit.sniperLaser.beamMat.dispose();
      unit.sniperLaser.dotMat.dispose();
      unit.sniperLaser = null;
    }
    if (unit.shadow) unit.shadow.mat.dispose();
    if (unit.tierRingMat) unit.tierRingMat.dispose();
    if (unit.hudEl) unit.hudEl.remove();
    scene.remove(unit.group);
  }

  function clearDeathFx() {
    for (const p of deathParticles) {
      scene.remove(p.mesh);
      p.mesh.material.dispose();
    }
    deathParticles.length = 0;
    for (const d of deathDecals) {
      scene.remove(d.mesh);
      d.mesh.material.dispose();
      if (d.coreMesh) {
        scene.remove(d.coreMesh);
        d.coreMat.dispose();
      }
    }
    deathDecals.length = 0;
    pendingDeathImpacts.length = 0;
  }

  function spawnBurstParticles(pos, dirBias, colors, count, speedScale = 1.0, lowDust = false) {
    for (let i = 0; i < count; i++) {
      const col = colors[i % colors.length];
      const mat = new THREE.MeshStandardMaterial({
        color: col, roughness: lowDust ? 0.92 : 0.40, metalness: 0.05,
        transparent: lowDust, opacity: lowDust ? 0.72 : 1.0,
      });
      const m = new THREE.Mesh(chunkGeo, mat);
      const sc = (lowDust ? 1.15 : 0.65) + Math.random() * 1.10;
      m.position.copy(pos);
      m.scale.setScalar(sc);
      m.rotation.set(Math.random() * 6.28, Math.random() * 6.28, Math.random() * 6.28);
      scene.add(m);

      const ang = Math.random() * Math.PI * 2;
      const hSpd = (lowDust ? 1.8 : 1.2) + Math.random() * (lowDust ? 2.4 : 3.0) * speedScale;
      const vx = Math.cos(ang) * hSpd + (dirBias ? dirBias.x * (1.2 + Math.random() * 1.4) : 0);
      const vz = Math.sin(ang) * hSpd + (dirBias ? dirBias.z * (1.2 + Math.random() * 1.4) : 0);
      const vy = lowDust ? (0.4 + Math.random() * 1.0) : (2.2 + Math.random() * 3.2 * speedScale);
      const maxLife = lowDust ? (0.42 + Math.random() * 0.24) : (0.85 + Math.random() * 0.55);
      deathParticles.push({
        mesh: m, vx, vy, vz,
        rx: (Math.random() - 0.5) * 14, ry: (Math.random() - 0.5) * 14,
        life: maxLife, maxLife, baseScale: sc, lowDust,
      });
    }
  }

  function spawnExpandingRing(pos, colorHex, startScale, endScale, duration = 0.55, baseOpacity = 0.72) {
    const mat = new THREE.MeshBasicMaterial({
      color: colorHex, side: THREE.DoubleSide, transparent: true, opacity: baseOpacity, depthWrite: false,
    });
    const ring = new THREE.Mesh(dustRingGeo, mat);
    ring.rotation.x = -Math.PI / 2;
    ring.position.set(pos.x, 0.025, pos.z);
    ring.scale.setScalar(startScale);
    scene.add(ring);
    deathDecals.push({
      kind: 'ring', mesh: ring, age: 0, maxLife: duration, startScale, endScale, baseOpacity,
    });
  }

  function spawnBeamColumn(pos, colorHex) {
    const beamMat2 = new THREE.MeshBasicMaterial({
      color: colorHex, transparent: true, opacity: 0.55, blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const beam = new THREE.Mesh(new THREE.CylinderGeometry(0.42, 0.56, 4.4, 12, 1, true), beamMat2);
    beam.position.set(pos.x, 2.2, pos.z);
    scene.add(beam);
    transientProps.push({
      mesh: beam, age: 0, maxAge: 0.65,
      onUpdate(t) {
        beamMat2.opacity = 0.55 * (1 - t);
        beam.scale.set(1 + t * 0.5, 1 + t * 0.6, 1 + t * 0.5);
      },
      onDone() { beam.geometry.dispose(); beamMat2.dispose(); },
    });
  }

  async function spawnTimedVfx(glbUrl, worldPos, dirVec, { groundFlat = false, scale = 1.0, life = 0.36 } = {}) {
    if (!glbUrl) return;
    try {
      const gltf = await loadGLB(glbUrl);
      const mesh = gltf.scene.clone(true);
      mesh.position.copy(worldPos);
      mesh.scale.setScalar(scale);
      if (!groundFlat && dirVec && dirVec.lengthSq() > 1e-5) {
        mesh.lookAt(worldPos.clone().add(dirVec));
        mesh.rotateX(Math.PI * 0.5);
      }
      scene.add(mesh);
      activeVfx.push({ mesh, life, maxLife: life, startScale: scale });
    } catch (err) {
      console.warn('VFX load warning:', glbUrl, err);
    }
  }

  function spawnScorchDecal(x, z, radius = 2.1, hotGlowColor = 0xff6a1a, life = 12.0) {
    let scorchCount = 0;
    for (const d of deathDecals) {
      if (d.kind === 'scorch') scorchCount++;
    }
    if (scorchCount >= MAX_SCORCH_DECALS) {
      const idx = deathDecals.findIndex((d) => d.kind === 'scorch');
      if (idx !== -1) {
        const old = deathDecals[idx];
        scene.remove(old.mesh);
        old.mesh.material.dispose();
        if (old.coreMesh) {
          scene.remove(old.coreMesh);
          old.coreMat.dispose();
        }
        deathDecals.splice(idx, 1);
      }
    }

    const sootMat = new THREE.MeshStandardMaterial({
      map: scorchCraterTex, color: 0xffffff, transparent: true, opacity: 0.88,
      roughness: 0.94, metalness: 0.0, envMapIntensity: 0.14, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    });
    const sootMesh = new THREE.Mesh(contactShadowGeo, sootMat);
    sootMesh.rotation.set(-Math.PI / 2, Math.random() * Math.PI * 2, 0);
    sootMesh.position.set(x, 0.011, z);
    sootMesh.scale.setScalar(radius * 2.0);
    sootMesh.receiveShadow = true;
    scene.add(sootMesh);

    let coreMesh = null;
    let coreMat = null;
    if (hotGlowColor !== null) {
      coreMat = new THREE.MeshBasicMaterial({
        map: softGlowTex, color: hotGlowColor, transparent: true, opacity: 0.68,
        blending: THREE.AdditiveBlending, depthWrite: false,
        polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3,
      });
      coreMesh = new THREE.Mesh(contactShadowGeo, coreMat);
      coreMesh.rotation.x = -Math.PI / 2;
      coreMesh.position.set(x, 0.015, z);
      coreMesh.scale.setScalar(radius * 1.15);
      scene.add(coreMesh);
    }

    deathDecals.push({
      kind: 'scorch', mesh: sootMesh, coreMesh, coreMat,
      age: 0, maxLife: life, hotDur: 1.75, baseOpacity: 0.88,
    });
  }

  function spawnProjectile(fromPos, toPos, colorHex, speed = 24.0, onImpact = null, isSniper = false) {
    const dir = new THREE.Vector3().subVectors(toPos, fromPos);
    const dist = dir.length();
    if (dist < 0.05) {
      if (onImpact) onImpact();
      return;
    }
    dir.normalize();
    const mesh = new THREE.Mesh(
      isSniper ? sniperTracerGeo : tracerGeo,
      new THREE.MeshBasicMaterial({ color: colorHex })
    );
    mesh.position.copy(fromPos);
    mesh.lookAt(toPos);
    mesh.rotateX(Math.PI * 0.5);
    scene.add(mesh);
    activeProjectiles.push({ mesh, dir, speed, distLeft: dist, onImpact, sharedGeo: true });
  }

  function spawnDeathEffect(target, attacker) {
    prepareCorpseMaterials(target);
    const theme = DEATH_THEMES[target.specId] || DEATH_THEMES._default;
    const away = attacker
      ? new THREE.Vector3().subVectors(target.group.position, attacker.group.position).setY(0)
      : new THREE.Vector3(1, 0, 0);
    if (away.lengthSq() > 1e-5) away.normalize();

    const origin = target.group.position.clone().add(new THREE.Vector3(0, target.height * 0.44, 0));
    spawnBurstParticles(origin, away, theme.colors, theme.count, Math.min(1.3, 0.85 + target.height * 0.14), false);

    let puddleCount = 0;
    for (const d of deathDecals) {
      if (d.kind === 'puddle') puddleCount++;
    }
    if (puddleCount >= MAX_DEATH_PUDDLES) {
      const idx = deathDecals.findIndex((d) => d.kind === 'puddle');
      if (idx !== -1) {
        scene.remove(deathDecals[idx].mesh);
        deathDecals[idx].mesh.material.dispose();
        deathDecals.splice(idx, 1);
      }
    }

    const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(target.group.quaternion);
    const poolShift = target.specId === 'mutant_arachnid_maw' ? 0.0 : 0.34 * (target.ringScale || 1.0);
    const poolMat = new THREE.MeshStandardMaterial({
      map: splatterTex, color: theme.poolColor, transparent: true, opacity: 0.64,
      roughness: 0.68, metalness: 0.0, envMapIntensity: 0.22, depthWrite: false,
      polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2,
    });
    const pool = new THREE.Mesh(contactShadowGeo, poolMat);
    pool.rotation.set(-Math.PI / 2, Math.random() * Math.PI * 2, 0);
    pool.position.set(target.group.position.x + fwd.x * poolShift, 0.008, target.group.position.z + fwd.z * poolShift);
    pool.scale.setScalar(0.20);
    pool.receiveShadow = true;
    scene.add(pool);
    deathDecals.push({ kind: 'puddle', mesh: pool, targetScale: theme.poolRad * 1.55, age: 0, growDur: 1.25 });

    pendingDeathImpacts.push({
      timer: theme.impactDelay,
      unit: target,
      shift: poolShift,
      fwd: fwd.clone(),
      theme,
    });
  }

  async function equipSurvivorWeapon(unit, weaponId) {
    const wMeta = WEAPONS[weaponId] || WEAPONS.m4;
    if (unit.weaponNode && unit.weaponNode.parent) {
      unit.weaponNode.parent.remove(unit.weaponNode);
      unit.weaponNode = null;
      unit.muzzleNode = null;
    }

    const wGltf = await loadGLB(wMeta.glb);
    const wClone = SkeletonUtils.clone(wGltf.scene);
    prepShadows(wClone, 1.25, true);

    const sockName = wMeta.hand === 'L' ? 'WeaponSocket_L' : 'WeaponSocket_R';
    const sock = unit.model.getObjectByName(sockName);
    if (sock) sock.add(wClone);
    else unit.model.add(wClone);

    unit.weaponNode = wClone;
    unit.muzzleNode = wClone.getObjectByName('MuzzleSocket') || null;
    unit.weaponId = wMeta.id;
    unit.weaponClass = wMeta.cls;
    unit.range = wMeta.range;
    unit.cd = wMeta.cd;
    unit.dmg = wMeta.dmg * (1 + (unit.level - 1) * 0.08);
    unit.muzzleZ = wMeta.muzzleZ || 0.45;
    unit.vfxId = wMeta.vfx;
    unit.projId = wMeta.proj;
    unit.slashScale = wMeta.slashScale || 1.0;
    unit.anims = pickSurvivorClips(wMeta.id, unit.clipsByName);
    unit.currentClip = null;
    playClip(unit, unit.anims.aim || unit.anims.idle, false, 0.08, 1.0, true);
  }

  const DEFENDER_SLOTS = [
    [-3.2, -1.65],
    [-3.2,  0.00],
    [-3.2,  1.65],
    [-2.3, -1.00],
    [-2.3,  1.00],
    [-3.7, -2.00],
    [-3.7,  2.00],
    [-2.0,  0.00],
  ];

  function findSurvivorSlotPos() {
    const active = units.filter((u) => u.team === 'survivor' && !u.dead);
    let best = DEFENDER_SLOTS[active.length % DEFENDER_SLOTS.length];
    let bestMinDist = -1;
    for (const [sx, sz] of DEFENDER_SLOTS) {
      let minD = 999;
      for (const a of active) {
        const d = Math.hypot(a.group.position.x - sx, a.group.position.z - sz);
        if (d < minD) minD = d;
      }
      if (minD > bestMinDist) { bestMinDist = minD; best = [sx, sz]; }
    }
    return best;
  }

  async function spawnSurvivor({ specId = null, ownerName = 'Bot', level = 1, isVip = false, isSultan = false, posOverride = null } = {}) {
    const meta = (specId && SURVIVORS.find((s) => s.id === specId))
      || SURVIVORS[Math.floor(Math.random() * SURVIVORS.length)];
    const gltf = await loadGLB(meta.unarmedGlb);
    const clone = SkeletonUtils.clone(gltf.scene);
    prepShadows(clone, 1.25, true);

    const mixer = new THREE.AnimationMixer(clone);
    const clipsByName = {};
    for (const c of gltf.animations) clipsByName[c.name] = c;

    const group = new THREE.Group();
    group.add(clone);
    const shadow = addContactShadow(group, 0.70);

    const clampedLv = Math.min(8, Math.max(1, level));
    const tierMeta = getTierMeta(clampedLv, meta.track);
    const tierRingMat = new THREE.MeshBasicMaterial({
      color: tierMeta.ringColor, side: THREE.DoubleSide, transparent: true, opacity: clampedLv >= 7 ? 0.90 : 0.65,
    });
    const tierRing = new THREE.Mesh(tierRingGeo, tierRingMat);
    tierRing.rotation.x = -Math.PI / 2;
    tierRing.position.y = 0.018;
    group.add(tierRing);

    const [sx, sz] = posOverride ? [posOverride.x, posOverride.z] : findSurvivorSlotPos();
    group.position.set(sx, 0, sz);
    group.rotation.set(0, Math.PI * 0.5, 0);
    scene.add(group);

    const maxHp = Math.round(meta.baseHp * (1 + (clampedLv - 1) * 0.14));
    const unit = {
      uid: nextUid++,
      team: 'survivor',
      kind: 'survivor',
      specId: meta.id,
      track: meta.track,
      ownerName: ownerName || meta.name,
      shortName: meta.name,
      isBot: !isVip && ownerName.startsWith('Unit-'),
      isVip,
      isSultan: isSultan || clampedLv >= 8,
      level: clampedLv,
      kills: 0,
      group, model: clone, mixer, clipsByName,
      anims: {},
      shadow, tierRing, tierRingMat,
      bodyRadius: 0.34,
      corpseMats: null,
      hp: maxHp, maxHp,
      speed: 2.35,
      range: 10, skillRange: 10, cd: 0.5, dmg: 20,
      weaponId: tierMeta.weaponId,
      weaponClass: tierMeta.weapon.cls,
      weaponNode: null, muzzleNode: null, muzzleZ: 0.45,
      vfxId: tierMeta.weapon.vfx, projId: tierMeta.weapon.proj, slashScale: 1.0,
      cooldown: Math.random() * 0.25,
      attackCount: 0,
      vel: new THREE.Vector3(),
      pendingHit: null,
      dead: false, deadTimer: 0, corpseCleaned: false,
      hitFlash: 0,
      animJitter: 0.94 + Math.random() * 0.12,
      lockTimer: 0,
      height: 1.80,
    };

    units.push(unit);
    await equipSurvivorWeapon(unit, tierMeta.weaponId);
    createUnitHUD(unit);

    spawnExpandingRing(group.position, tierMeta.ringColor, 0.3, 1.4, 0.45, 0.78);
    spawnFloatingText(group.position.clone().add(new THREE.Vector3(0, 2.2, 0)), `+@${unit.ownerName}`, tierMeta.badgeColor, 12);
    return unit;
  }

  async function upgradeSurvivor(unit, levels = 1, forceLevel = null) {
    if (!unit || unit.dead) return false;
    const prevLv = unit.level;
    const nextLv = forceLevel ? Math.min(8, Math.max(unit.level, forceLevel)) : Math.min(8, unit.level + levels);

    if (prevLv >= 8 && !forceLevel) {
      unit.maxHp += 60;
      unit.hp = unit.maxHp;
      unit.dmg = Math.round(unit.dmg * 1.12);
      unit.isSultan = true;
      spawnExpandingRing(unit.group.position, 0xfacc15, 0.4, 2.0, 0.55, 0.90);
      spawnFloatingText(unit.group.position.clone().add(new THREE.Vector3(0, 2.3, 0)), 'OVERCHARGE!', '#facc15', 14, 'crown');
      syncUnitHUDText(unit);
      return true;
    }

    unit.level = nextLv;
    unit.isVip = true;
    if (nextLv >= 8) unit.isSultan = true;
    const tierMeta = getTierMeta(nextLv, unit.track);
    unit.maxHp = Math.round((SURVIVORS.find((s) => s.id === unit.specId)?.baseHp || 260) * (1 + (nextLv - 1) * 0.16));
    unit.hp = unit.maxHp;

    if (unit.tierRingMat) {
      unit.tierRingMat.color.setHex(tierMeta.ringColor);
      unit.tierRingMat.opacity = nextLv >= 7 ? 0.95 : 0.72;
    }

    await equipSurvivorWeapon(unit, tierMeta.weaponId);
    syncUnitHUDText(unit);
    unit.hudEl.classList.toggle('sultan', unit.isSultan);

    spawnBeamColumn(unit.group.position, tierMeta.ringColor);
    spawnExpandingRing(unit.group.position, tierMeta.ringColor, 0.35, 1.9, 0.50, 0.85);
    spawnFloatingText(unit.group.position.clone().add(new THREE.Vector3(0, 2.35, 0)), `Lv.${nextLv} ${tierMeta.weapon.id.toUpperCase()}!`, tierMeta.badgeColor, 13, 'upArrow');
    audio.playUpgradeFanfare();
    return true;
  }

  async function spawnEnemy({
    specId = null,
    ownerName = null,
    level = 1,
    variantIdx = 0,
    isBoss = false,
    isElite = false,
    isInfected = false,
    waveMult = 1.0,
    posOverride = null,
  } = {}) {
    const tierMeta = getZombieTierMeta(level, variantIdx);
    const resolvedSpec = specId || tierMeta.specId;
    const bossMeta = MUTANT_BOSSES.find((b) => b.id === resolvedSpec);
    const meta = bossMeta || ZOMBIES[resolvedSpec] || ZOMBIES.zombie_walker_shambler;
    const actualIsBoss = Boolean(isBoss || (level >= 8 && bossMeta));

    const gltf = await loadGLB(meta.glb);
    const clone = SkeletonUtils.clone(gltf.scene);
    const sc = meta.scale || [1, 1, 1];
    clone.scale.set(sc[0], sc[1], sc[2]);
    prepShadows(clone, 1.25, true);

    const mixer = new THREE.AnimationMixer(clone);
    const clipsByName = {};
    for (const c of gltf.animations) clipsByName[c.name] = c;

    const group = new THREE.Group();
    group.add(clone);
    const shadow = addContactShadow(group, actualIsBoss ? 1.50 : 0.76);

    const tierRingMat = ownerName ? new THREE.MeshBasicMaterial({
      color: tierMeta.ringColor, side: THREE.DoubleSide, transparent: true, opacity: level >= 7 ? 0.88 : 0.62,
    }) : null;
    if (tierRingMat) {
      const tr = new THREE.Mesh(tierRingGeo, tierRingMat);
      tr.rotation.x = -Math.PI / 2;
      tr.position.y = 0.018;
      tr.scale.setScalar(meta.ringScale || 1.0);
      group.add(tr);
    }

    const sx = posOverride ? posOverride.x : (ENEMY_SPAWN_MIN_X + Math.random() * (ENEMY_SPAWN_MAX_X - ENEMY_SPAWN_MIN_X));
    const sz = posOverride ? posOverride.z : (Math.random() - 0.5) * 3.8;
    group.position.set(sx, 0, sz);
    group.rotation.set(0, -Math.PI * 0.5, 0);
    scene.add(group);

    const hpScale = actualIsBoss ? (1 + (waveMult - 1) * 0.25) : waveMult;
    const finalHp = Math.round(meta.hp * hpScale);

    const unit = {
      uid: nextUid++,
      team: 'enemy',
      kind: bossMeta ? 'mutant' : 'zombie',
      specId: meta.id,
      ownerName,
      level: bossMeta ? Math.max(7, level) : level,
      variantIdx,
      isBot: !ownerName,
      isSultan: actualIsBoss,
      shortName: bossMeta ? bossMeta.title : meta.name,
      isBoss: actualIsBoss,
      isElite: isElite || level >= 6,
      isInfected,
      kills: 0,
      group, model: clone, mixer, clipsByName, anims: meta.anims, shadow, tierRingMat,
      bodyRadius: meta.bodyRadius || 0.38,
      corpseMats: null,
      hp: finalHp, maxHp: finalHp,
      speed: meta.speed,
      walkStride: meta.walkStride || 0.96,
      runStride: meta.runStride || meta.walkStride || 0.96,
      sprintSpeed: meta.sprintSpeed || null,
      ringScale: meta.ringScale || 1.0,
      vfxScale: meta.vfxScale || 1.0,
      range: meta.range,
      skillRange: meta.skillRange,
      cd: meta.cd,
      cooldown: Math.random() * 0.28,
      dmg: meta.dmg,
      skillDmg: meta.skillDmg,
      barricadeDmg: meta.barricadeDmg || meta.dmg,
      vfxGlb: meta.vfxGlb,
      vfxMode: meta.vfxMode,
      vfxProjColor: meta.vfxProjColor || null,
      attackCount: 0,
      vel: new THREE.Vector3(),
      pendingHit: null,
      dead: false, deadTimer: 0, corpseCleaned: false,
      hitFlash: 0,
      animJitter: 0.94 + Math.random() * 0.12,
      lockTimer: 0,
      height: meta.height || 1.82,
    };

    units.push(unit);
    createUnitHUD(unit);
    const startAct = playClip(unit, unit.anims.walk, false, 0.08, 1.0, true);
    if (startAct) startAct.time = Math.random() * (startAct.getClip().duration || 1.0);

    if (actualIsBoss) {
      spawnExpandingRing(group.position, 0xef4444, 0.5, 3.4, 0.85, 0.92);
      triggerFlashLight(group.position.clone().add(new THREE.Vector3(0, 1.8, 0)), 0xef4444, 7.5, 0.35);
      cameraShake = Math.max(cameraShake, 0.20);
      audio.playBossHorn();
      triggerDramaticFocus(group.position, 1.10, 0.42);
    } else if (isInfected) {
      spawnExpandingRing(group.position, 0x84cc16, 0.3, 1.8, 0.55, 0.85);
      spawnFloatingText(group.position.clone().add(new THREE.Vector3(0, 2.2, 0)), 'TERINFEKSI!', '#a3e635', 13, 'biohazard');
    }
    return unit;
  }

  async function evolveEnemy(oldUnit, nextLevel, waveMult = 1.0) {
    if (!oldUnit || oldUnit.dead) return null;
    const targetLv = Math.min(8, Math.max(oldUnit.level || 1, nextLevel));
    const ownerName = oldUnit.ownerName;
    const kills = oldUnit.kills || 0;
    const variantIdx = oldUnit.variantIdx || 0;
    const pos = oldUnit.group.position.clone();

    const idx = units.indexOf(oldUnit);
    if (idx !== -1) units.splice(idx, 1);
    disposeUnit(oldUnit);

    const tierMeta = getZombieTierMeta(targetLv, variantIdx);
    const spawned = await spawnEnemy({
      specId: tierMeta.specId,
      ownerName,
      level: targetLv,
      variantIdx,
      isBoss: tierMeta.isBoss,
      isElite: targetLv >= 6,
      waveMult,
      posOverride: pos,
    });
    spawned.kills = kills;
    spawnBeamColumn(pos, tierMeta.ringColor);
    spawnExpandingRing(pos, tierMeta.ringColor, 0.4, 2.3, 0.58, 0.90);
    spawnFloatingText(pos.clone().add(new THREE.Vector3(0, spawned.height + 0.5, 0)), `L${targetLv} ${tierMeta.title}!`, tierMeta.badgeColor, 14, 'upArrow');
    audio.playUpgradeFanfare();
    return spawned;
  }

  function getMuzzleWorldPos(unit) {
    if (unit.muzzleNode) {
      const p = new THREE.Vector3();
      unit.muzzleNode.getWorldPosition(p);
      return p;
    }
    const sock = unit.model.getObjectByName(unit.weaponClass === 'bow' ? 'WeaponSocket_L' : 'WeaponSocket_R');
    if (sock) {
      const p = new THREE.Vector3(0, unit.muzzleZ, -0.04);
      sock.localToWorld(p);
      return p;
    }
    const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(unit.group.quaternion);
    return unit.group.position.clone().add(new THREE.Vector3(0, 1.38, 0)).addScaledVector(fwd, 0.55);
  }

  function getEnemyAttackOrigin(unit) {
    const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(unit.group.quaternion);
    if (unit.vfxMode === 'ground_slam') {
      const lHand = unit.model.getObjectByName('Arm_L_Hand');
      const rHand = unit.model.getObjectByName('Arm_R_Hand');
      if (lHand && rHand) {
        const pL = new THREE.Vector3(); lHand.getWorldPosition(pL);
        const pR = new THREE.Vector3(); rHand.getWorldPosition(pR);
        return new THREE.Vector3(0.5 * (pL.x + pR.x), 0.03, 0.5 * (pL.z + pR.z)).addScaledVector(fwd, 0.25);
      }
      return unit.group.position.clone().addScaledVector(fwd, 1.0).setY(0.03);
    }
    if (unit.vfxMode === 'scythe_forward') {
      const sb = unit.model.getObjectByName('Scythe_Blade');
      if (sb) {
        const p = new THREE.Vector3(); sb.getWorldPosition(p);
        return p.addScaledVector(fwd, 0.25);
      }
    }
    const head = unit.model.getObjectByName('Head') || unit.model.getObjectByName('mixamorig:Head');
    if (head) {
      const p = new THREE.Vector3(); head.getWorldPosition(p);
      return p.addScaledVector(fwd, 0.24);
    }
    return unit.group.position.clone().add(new THREE.Vector3(0, unit.height * 0.65, 0)).addScaledVector(fwd, 0.45);
  }

  function applyDamage(target, amount, attacker, pushImpulse = 0.0, showText = true, knockbackOrigin = null) {
    if (!target || target.dead) return;
    let dmg = Math.round(amount * (finalWaveActive ? 1.25 : 1.0));
    if (target.team === 'survivor' && squadShieldTimer > 0) {
      dmg = Math.max(1, Math.round(dmg * 0.45));
    }
    target.hp = Math.max(0, target.hp - dmg);

    const hitPos = target.group.position.clone().add(new THREE.Vector3(0, target.height * 0.62, 0));
    if (showText) {
      const col = target.team === 'enemy' ? '#fef08a' : '#f87171';
      spawnFloatingText(hitPos, `-${dmg}`, col, dmg >= 55 ? 15 : 12);
    }
    spawnTimedVfx(VFX_PATHS.blood, hitPos, new THREE.Vector3(0, 1, 0), { groundFlat: true, scale: 0.85, life: 0.26 });

    const kbSrc = knockbackOrigin || (attacker ? attacker.group.position : null);
    if (pushImpulse > 0 && kbSrc) {
      const kb = new THREE.Vector3().subVectors(target.group.position, kbSrc).setY(0);
      if (kb.lengthSq() > 1e-5) {
        kb.normalize();
        const massFactor = (target.maxHp > 400 || target.isBoss) ? 0.25 : 1.0;
        target.vel.addScaledVector(kb, pushImpulse * massFactor);
      }
    }
    audio.playHit(dmg >= 40, target.kind === 'mutant');

    if (target.hp <= 0) {
      target.hitFlash = 0;
      if (target.corpseMats) {
        for (const entry of target.corpseMats) {
          if (entry.origEmissive && entry.mat.emissive) entry.mat.emissive.copy(entry.origEmissive);
          if (entry.origEmissiveInt !== null) entry.mat.emissiveIntensity = entry.origEmissiveInt;
        }
      }
      target.dead = true;
      target.deadTimer = 0;
      target.pendingHit = null;
      target.lockTimer = 0;
      if (target.hudEl) target.hudEl.classList.add('dead');
      if (attacker) attacker.kills = (attacker.kills || 0) + 1;
      spawnDeathEffect(target, attacker);
      playClip(target, target.anims.death || target.anims.hit, true, 0.12, 1.0, true);
      if (callbacks.onUnitDied) callbacks.onUnitDied(target, attacker);
    } else {
      prepareCorpseMaterials(target);
      target.hitFlash = 0.09;
      if (dmg >= 45 || pushImpulse >= 2.2) hitStopTimer = Math.max(hitStopTimer, 0.022);
      if (target.lockTimer <= 0 && target.kind === 'zombie') {
        playClip(target, target.anims.hit, true, 0.08, 1.15);
        target.lockTimer = 0.22;
      }
    }
  }

  function nearestLivingOpponent(unit) {
    let best = null;
    let bestD = Infinity;
    for (const other of units) {
      if (other.dead || other.team === unit.team) continue;
      const d = unit.group.position.distanceTo(other.group.position);
      if (d < bestD) { bestD = d; best = other; }
    }
    return { target: best, dist: bestD };
  }

  function resolveUnitSeparation(dt) {
    if (dt <= 0) return;
    const n = units.length;
    for (let i = 0; i < n; i++) {
      const a = units[i];
      if (a.dead) continue;
      const rA = a.bodyRadius || 0.36;
      for (let j = i + 1; j < n; j++) {
        const b = units[j];
        if (b.dead) continue;
        const rB = b.bodyRadius || 0.36;
        const minDist = (rA + rB) * (a.team === b.team ? 0.88 : 0.76);
        let dx = a.group.position.x - b.group.position.x;
        let dz = a.group.position.z - b.group.position.z;
        const d2 = dx * dx + dz * dz;
        if (d2 >= minDist * minDist) continue;
        let dist = Math.sqrt(d2);
        if (dist < 1e-4) {
          const ang = (a.uid * 1.618 + b.uid * 2.718) % 6.283;
          dx = Math.cos(ang); dz = Math.sin(ang); dist = 1.0;
        }
        const push = Math.min(0.08, (minDist - dist) * Math.min(1.0, 7.0 * dt));
        const nx = dx / dist, nz = dz / dist;
        a.group.position.x = THREE.MathUtils.clamp(a.group.position.x + nx * push * 0.5, ENEMY_STOP_X - 0.1, ENEMY_SPAWN_MAX_X + 0.5);
        a.group.position.z = THREE.MathUtils.clamp(a.group.position.z + nz * push * 0.5, -2.5, 2.5);
        b.group.position.x = THREE.MathUtils.clamp(b.group.position.x - nx * push * 0.5, ENEMY_STOP_X - 0.1, ENEMY_SPAWN_MAX_X + 0.5);
        b.group.position.z = THREE.MathUtils.clamp(b.group.position.z - nz * push * 0.5, -2.5, 2.5);
      }
    }
  }

  function lookAtDir(unit, vec, dt) {
    if (vec.lengthSq() <= 1e-6) return;
    const lp = new THREE.Vector3(unit.group.position.x + vec.x, unit.group.position.y, unit.group.position.z + vec.z);
    _turnDummy.position.copy(unit.group.position);
    _turnDummy.lookAt(lp);
    unit.group.quaternion.slerp(_turnDummy.quaternion, Math.min(1.0, dt * 11.0));
  }

  function ensureSniperLaser(unit) {
    if (unit.sniperLaser) return unit.sniperLaser;
    const beamMat = new THREE.MeshBasicMaterial({
      color: 0xff2424, transparent: true, opacity: 0.82,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const beam = new THREE.Mesh(unitBeamGeo, beamMat);
    beam.visible = false;
    scene.add(beam);

    const dotMat = new THREE.MeshBasicMaterial({
      color: 0xff5252, transparent: true, opacity: 0.95,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const dot = new THREE.Mesh(laserDotGeo, dotMat);
    dot.visible = false;
    scene.add(dot);
    unit.sniperLaser = { beam, beamMat, dot, dotMat };
    return unit.sniperLaser;
  }

  function hideSniperLaser(unit) {
    if (!unit.sniperLaser) return;
    unit.sniperLaser.beam.visible = false;
    unit.sniperLaser.dot.visible = false;
  }

  function updateUnitAI(unit, dt) {
    unit.mixer.update(dt);

    if (unit.vel.lengthSq() > 1e-5 && dt > 0) {
      unit.group.position.addScaledVector(unit.vel, dt);
      unit.group.position.x = THREE.MathUtils.clamp(unit.group.position.x, ENEMY_STOP_X - 0.1, ENEMY_SPAWN_MAX_X + 0.5);
      unit.group.position.z = THREE.MathUtils.clamp(unit.group.position.z, -2.5, 2.5);
      unit.vel.multiplyScalar(Math.exp((unit.dead ? -13.0 : -8.5) * dt));
    }

    if (!unit.dead && unit.hitFlash > 0 && dt > 0 && unit.corpseMats) {
      unit.hitFlash = Math.max(0.0, unit.hitFlash - dt);
      const k = unit.hitFlash / 0.09;
      const flashCol = unit.team === 'survivor' ? _hitFlashColSurv : _hitFlashColEnemy;
      for (const entry of unit.corpseMats) {
        if (!entry.mat.emissive) continue;
        if (k > 0.001) {
          if (entry.origEmissive) entry.mat.emissive.copy(entry.origEmissive).lerp(flashCol, k);
          else entry.mat.emissive.copy(flashCol);
          entry.mat.emissiveIntensity = Math.max(entry.origEmissiveInt || 0.0, 1.30 * k);
        } else {
          if (entry.origEmissive) entry.mat.emissive.copy(entry.origEmissive);
          entry.mat.emissiveIntensity = entry.origEmissiveInt ?? 0.0;
        }
      }
    }

    if (unit.dead) {
      hideSniperLaser(unit);
      if (dt > 0) {
        unit.deadTimer += dt;
        const t = Math.min(1.0, unit.deadTimer / 1.35);
        if (unit.corpseMats) {
          for (const entry of unit.corpseMats) {
            if (entry.origColor && entry.mat.color) entry.mat.color.copy(entry.origColor).multiplyScalar(1.0 - 0.34 * t);
            if (entry.origRough !== null) entry.mat.roughness = Math.min(1.0, entry.origRough + 0.14 * t);
          }
        }
        if (unit.shadow) {
          const sc = unit.shadow.baseRad * 2.0 * (1.0 + 0.16 * t);
          unit.shadow.mesh.scale.set(sc, sc, 1);
          unit.shadow.mat.opacity = unit.shadow.baseOpacity * (1.0 - 0.38 * t);
        }
        if (unit.deadTimer > 4.2) {
          unit.group.position.y -= 0.75 * dt;
          if (unit.tierRingMat) unit.tierRingMat.opacity = Math.max(0, unit.tierRingMat.opacity - dt);
        }
      }
      return;
    }

    if (unit.tierRing && unit.team === 'survivor') {
      const pulse = 1.0 + 0.06 * Math.sin(performance.now() * 0.006 + unit.uid);
      unit.tierRing.scale.setScalar((unit.isSultan ? 1.25 : 1.0) * pulse);
    }

    // Pending melee / slam / base hit resolution
    if (unit.pendingHit && dt > 0) {
      unit.pendingHit.timer -= dt;
      if (unit.pendingHit.timer <= 0) {
        const ph = unit.pendingHit;
        unit.pendingHit = null;
        if (ph.kind === 'melee_surv') {
          const muz = getMuzzleWorldPos(unit);
          const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(unit.group.quaternion);
          spawnTimedVfx(VFX_PATHS.slash, muz, fwd, { groundFlat: false, scale: unit.slashScale || 1.05, life: 0.26 });
          audio.playMelee(ph.push > 2.0);
          if (ph.target && !ph.target.dead && unit.group.position.distanceTo(ph.target.group.position) <= unit.range + 1.4) {
            applyDamage(ph.target, ph.dmg, unit, ph.push || 1.6);
          }
        } else if (ph.kind === 'enemy_melee') {
          const fwd = new THREE.Vector3(0, 0, 1).applyQuaternion(unit.group.quaternion);
          const o2 = getEnemyAttackOrigin(unit);
          spawnTimedVfx(unit.vfxGlb, o2, fwd, { groundFlat: ph.isSlam, scale: (ph.isSlam ? 1.05 : 0.95) * (unit.vfxScale || 1.0), life: 0.44 });
          audio.playMonsterAttack(ph.isSlam);
          const mult = finalWaveActive ? 1.25 : 1.0;
          if (ph.attackHumanBase) {
            flashBaseHit();
            cameraShake = Math.max(cameraShake, unit.isBoss ? 0.14 : 0.05);
            if (callbacks.onHumanBaseDamage) callbacks.onHumanBaseDamage(Math.round(unit.barricadeDmg * mult), unit);
          } else if (ph.target && !ph.target.dead && unit.group.position.distanceTo(ph.target.group.position) <= ph.maxDist) {
            applyDamage(ph.target, ph.dmg, unit, ph.isSlam ? 2.8 : 1.6);
          }
        }
      }
    }

    if (unit.cooldown > 0) unit.cooldown -= dt;
    if (unit.lockTimer > 0) {
      unit.lockTimer -= dt;
      return;
    }

    // Fortress Defense AI: ENEMY emerges from East foggy road -> pushes WEST toward defenders / Fortress Gate (-4.45)
    if (unit.team === 'enemy') {
      const stormMult = stormTemporaryTimer > 0 ? 1.35 : 1.0;
      const hordeMult = hordeRageTimer > 0 ? 1.32 : 1.0;
      const finalMult = finalWaveActive ? 1.15 : 1.0;
      const { target, dist } = nearestLivingOpponent(unit);
      const distGate = Math.max(0, unit.group.position.x - ENEMY_STOP_X);
      const targetGate = !target || distGate < 0.72 || target.group.position.x < ENEMY_STOP_X;

      const goalX = targetGate ? ENEMY_STOP_X : target.group.position.x;
      const goalZ = targetGate ? THREE.MathUtils.clamp(unit.group.position.z, -1.6, 1.6) : target.group.position.z;
      const dir = new THREE.Vector3(goalX - unit.group.position.x, 0, goalZ - unit.group.position.z);
      const effDist = targetGate ? distGate : dist;
      if (dir.lengthSq() > 1e-6) dir.normalize();

      const useSkill = !targetGate && (unit.attackCount % 2 === 1) && Boolean(unit.anims.skill);
      const engageRange = targetGate ? 0.58 : (useSkill ? unit.skillRange : unit.range);

      if (effDist > engageRange) {
        const isSprint = (effDist > engageRange + 2.6) && unit.anims.run && (unit.anims.run !== unit.anims.walk);
        const baseSpd = isSprint ? (unit.sprintSpeed || unit.speed * 1.40) : unit.speed;
        const moveSpd = baseSpd * stormMult * hordeMult * finalMult;
        const moveClip = isSprint ? unit.anims.run : unit.anims.walk;
        const clipDur = (unit.clipsByName[moveClip]?.duration) || 1.0;
        const strideLen = (isSprint && unit.runStride) ? unit.runStride : (unit.walkStride || 0.96);
        const clipScale = THREE.MathUtils.clamp(((moveSpd * clipDur) / strideLen) * unit.animJitter, 0.7, 1.9);
        lookAtDir(unit, dir, dt);
        unit.group.position.addScaledVector(dir, moveSpd * dt);
        playClip(unit, moveClip, false, 0.14, clipScale);
      } else if (unit.cooldown <= 0) {
        lookAtDir(unit, targetGate ? new THREE.Vector3(-1, 0, 0) : dir, dt);
        unit.attackCount++;
        const clip = (useSkill ? unit.anims.skill : unit.anims.attack);
        const act = playClip(unit, clip, true, 0.12, 1.08);
        const dur = act ? Math.min(1.25, act.getClip().duration / 1.08) : 0.70;
        unit.lockTimer = dur * 0.72;
        unit.cooldown = Math.max(dur * 0.85, unit.cd);

        const dmg = useSkill ? unit.skillDmg : unit.dmg;
        const origin = getEnemyAttackOrigin(unit);
        if (!targetGate && useSkill && unit.skillRange > 3.5 && unit.vfxProjColor) {
          spawnTimedVfx(unit.vfxGlb, origin, dir, { groundFlat: false, scale: 0.92 * unit.vfxScale, life: 0.42 });
          triggerFlashLight(origin, unit.vfxProjColor, 4.0, 0.08);
          audio.playMonsterAttack(false);
          const hitPt = target.group.position.clone().add(new THREE.Vector3(0, 1.15, 0));
          spawnProjectile(origin, hitPt, unit.vfxProjColor, 14.0, () => applyDamage(target, dmg, unit, 1.2));
        } else {
          unit.pendingHit = {
            kind: 'enemy_melee',
            timer: dur * 0.38,
            target,
            dmg,
            isSlam: unit.vfxMode === 'ground_slam',
            attackHumanBase: targetGate,
            maxDist: engageRange + 1.25,
          };
        }
      } else {
        lookAtDir(unit, targetGate ? new THREE.Vector3(-1, 0, 0) : dir, dt);
        playClip(unit, unit.anims.idle, false, 0.16);
      }
      return;
    }

    // Fortress Defense AI: SURVIVOR holds tactical defense line & intercepts zombies up to SURV_MAX_ADVANCE_X
    const rageMult = rageTimer > 0 ? 1.75 : 1.0;
    const rageDmgMult = rageTimer > 0 ? 1.25 : 1.0;
    const { target, dist } = nearestLivingOpponent(unit);
    const hasFieldTarget = Boolean(target && target.group.position.x <= 14.5);

    if (!hasFieldTarget) {
      hideSniperLaser(unit);
      const [holdX, holdZ] = DEFENDER_SLOTS[unit.uid % DEFENDER_SLOTS.length];
      const dir = new THREE.Vector3(holdX - unit.group.position.x, 0, holdZ - unit.group.position.z);
      const dHold = dir.length();
      if (dHold > 0.25) {
        dir.normalize();
        const moveSpd = 2.10;
        const moveClip = unit.anims.walk;
        const clipDur = (unit.clipsByName[moveClip]?.duration) || 1.0;
        const clipScale = THREE.MathUtils.clamp(((moveSpd * clipDur) / 1.07) * unit.animJitter, 0.72, 1.85);
        lookAtDir(unit, dir, dt);
        unit.group.position.addScaledVector(dir, moveSpd * dt);
        playClip(unit, moveClip, false, 0.14, clipScale);
      } else {
        lookAtDir(unit, new THREE.Vector3(1, 0, 0), dt);
        playClip(unit, unit.anims.aim || unit.anims.idle, false, 0.16);
      }
      return;
    }

    const goalPos = target.group.position.clone();
    goalPos.x = Math.min(SURV_MAX_ADVANCE_X, goalPos.x);
    const dir = new THREE.Vector3(goalPos.x - unit.group.position.x, 0, goalPos.z - unit.group.position.z);
    if (dir.lengthSq() > 1e-6) dir.normalize();

    const canAdvanceFurther = unit.group.position.x < SURV_MAX_ADVANCE_X - 0.15 || goalPos.x < unit.group.position.x;
    const showSniperSight = (
      unit.weaponId === 'sniper'
      && target && !target.dead
      && dist <= unit.range
      && unit.cooldown > 0.01
      && unit.cooldown <= 0.42
    );
    if (showSniperSight) {
      const ls = ensureSniperLaser(unit);
      const muzPos = getMuzzleWorldPos(unit);
      const aimPt = _tmpVec.set(target.group.position.x, target.height * 0.58, target.group.position.z);
      orientBeamBetween(ls.beam, muzPos, aimPt, 0.011);
      ls.dot.position.copy(aimPt);
      ls.dot.visible = true;
    } else {
      hideSniperLaser(unit);
    }

    if (dist > unit.range && canAdvanceFurther) {
      hideSniperLaser(unit);
      const isSprint = (dist > unit.range + 2.4) && Boolean(unit.anims.run);
      const moveSpd = isSprint ? 3.05 : 2.15;
      const moveClip = isSprint ? unit.anims.run : unit.anims.walk;
      const clipDur = (unit.clipsByName[moveClip]?.duration) || 1.0;
      const stride = isSprint ? 1.50 : 1.07;
      const clipScale = THREE.MathUtils.clamp(((moveSpd * clipDur) / stride) * unit.animJitter, 0.72, 1.85);
      lookAtDir(unit, dir, dt);
      unit.group.position.addScaledVector(dir, moveSpd * dt);
      playClip(unit, moveClip, false, 0.14, clipScale);
    } else if (dist <= unit.range && unit.cooldown <= 0) {
      hideSniperLaser(unit);
      const aimDir = new THREE.Vector3(target.group.position.x - unit.group.position.x, 0, target.group.position.z - unit.group.position.z);
      if (aimDir.lengthSq() > 1e-6) aimDir.normalize();
      lookAtDir(unit, aimDir, dt);
      unit.attackCount++;
      const isHeavyMelee = (unit.weaponClass === 'melee') && (unit.attackCount % 2 === 0) && Boolean(unit.anims.skill);
      const atkClip = isHeavyMelee ? unit.anims.skill : unit.anims.attack;
      const act = playClip(unit, atkClip, true, 0.10, (unit.weaponClass === 'melee' ? 1.15 : 1.20) * Math.min(1.45, rageMult));
      const rawDur = act ? act.getClip().duration : 0.45;
      const dur = unit.weaponClass === 'melee' ? Math.min(0.95, rawDur / 1.15) : Math.min(0.36, rawDur * 0.62);
      unit.lockTimer = dur * 0.55;
      unit.cooldown = unit.cd / rageMult;

      const muz = getMuzzleWorldPos(unit);
      const finalDmg = Math.round(unit.dmg * rageDmgMult);

      if (unit.weaponClass === 'melee') {
        unit.pendingHit = {
          kind: 'melee_surv',
          timer: dur * 0.36,
          target,
          dmg: isHeavyMelee ? Math.round(finalDmg * 1.28) : finalDmg,
          push: isHeavyMelee ? 2.6 : 1.5,
        };
      } else {
        const aimPt = target.group.position.clone().add(new THREE.Vector3(0, target.height * 0.55, 0));
        const isSniper = unit.weaponId === 'sniper';
        spawnTimedVfx(`../output/vfx/vfx_${unit.vfxId}.glb`, muz, aimDir, { groundFlat: false, scale: isSniper ? 1.25 : 1.0, life: 0.16 });
        triggerFlashLight(muz, isSniper ? 0x38bdf8 : (unit.weaponClass === 'bow' ? 0xf87171 : 0xffcc66), isSniper ? 7.0 : (unit.weaponClass === 'bow' ? 2.2 : 5.2), 0.06);
        if (isSniper) audio.playSniperCrack();
        else audio.playGun(unit.weaponClass);
        const pColor = isSniper ? 0x7dd3fc : (unit.weaponClass === 'bow' ? 0xf87171 : (rageTimer > 0 ? 0xfacc15 : 0xffe680));
        const shotDir2d = aimDir.clone();
        spawnProjectile(muz, aimPt, pColor, isSniper ? 48.0 : (unit.weaponClass === 'bow' ? 21.0 : 34.0), () => {
          applyDamage(target, finalDmg, unit, isSniper ? 1.8 : (unit.weaponClass === 'bow' ? 0.9 : 0.4));
          if (isSniper) {
            let pierced = 0;
            for (const other of units) {
              if (pierced >= 2) break;
              if (other === target || other.dead || other.team !== 'enemy') continue;
              const ox = other.group.position.x - target.group.position.x;
              const oz = other.group.position.z - target.group.position.z;
              const along = ox * shotDir2d.x + oz * shotDir2d.z;
              const perp = Math.abs(ox * -shotDir2d.z + oz * shotDir2d.x);
              if (along > 0.1 && along <= 5.5 && perp <= 1.15) {
                applyDamage(other, Math.round(finalDmg * 0.65), unit, 1.1);
                pierced++;
              }
            }
          }
        }, isSniper);
      }
    } else {
      lookAtDir(unit, new THREE.Vector3(1, 0, 0), dt);
      playClip(unit, unit.anims.aim || unit.anims.idle, false, 0.16);
    }
  }

  // Dramatic focus & gift visuals
  function triggerDramaticFocus(worldPos, durationSec = 0.95, slowMo = 0.42) {
    dramaticFocus = { targetPos: worldPos.clone(), timer: durationSec, maxTimer: durationSec };
    slowMoScale = slowMo;
    slowMoTimer = Math.min(0.55, durationSec * 0.65);
  }

  function triggerHealPulse({ amount = 35, shieldSec = 0, repairFlash = false } = {}) {
    const aliveSurvs = units.filter((u) => u.team === 'survivor' && !u.dead);
    if (shieldSec > 0) squadShieldTimer = Math.max(squadShieldTimer, shieldSec);
    if (amount > 0) {
      for (const s of aliveSurvs) {
        const healed = Math.min(s.maxHp - s.hp, amount);
        s.hp = Math.min(s.maxHp, s.hp + amount);
        spawnExpandingRing(s.group.position, shieldSec > 0 ? 0x38bdf8 : 0x22c55e, 0.35, 1.55, 0.50, 0.85);
        if (healed > 0) spawnFloatingText(s.group.position.clone().add(new THREE.Vector3(0, 2.05, 0)), `+${Math.round(healed)} HP`, '#4ade80', 13);
      }
    }
    if (repairFlash) {
      spawnExpandingRing(new THREE.Vector3(HUMAN_BASE_X + 0.4, 0.04, 0), 0x38bdf8, 0.8, 3.2, 0.60, 0.85);
      spawnFloatingText(new THREE.Vector3(HUMAN_BASE_X + 0.4, 2.4, 0), 'REPAIR!', '#38bdf8', 14, 'fortress');
    }
    audio.playHealPulse();
  }

  function triggerRageAura(durationSec = 7.0) {
    rageTimer = Math.max(rageTimer, durationSec);
    spawnExpandingRing(new THREE.Vector3(-2.8, 0.04, 0), 0xfacc15, 0.6, 3.6, 0.65, 0.90);
    spawnFloatingText(new THREE.Vector3(-2.8, 2.5, 0), 'FRENZY 2x FIRE RATE!', '#facc15', 14, 'flame');
    audio.playUpgradeFanfare();
  }

  function triggerHordeFrenzy(durationSec = 6.0) {
    hordeRageTimer = Math.max(hordeRageTimer, durationSec);
    spawnExpandingRing(new THREE.Vector3(2.2, 0.04, 0), 0xf97316, 0.6, 3.8, 0.65, 0.88);
    spawnFloatingText(new THREE.Vector3(2.2, 2.4, 0), 'HORDE FRENZY!', '#fb923c', 14, 'flame');
    audio.playBossHorn();
  }

  async function triggerSupplyDrop(ownerName, onLanded) {
    try {
      const gltf = await loadGLB(ENV_PATHS.supplyCrate);
      const crate = SkeletonUtils.clone(gltf.scene);
      prepShadows(crate, 1.35, false);
      crate.position.set(-2.0, 13.5, 0.0);
      scene.add(crate);

      const beaconMat = new THREE.MeshBasicMaterial({
        color: 0xfacc15, transparent: true, opacity: 0.42, blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const beacon = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.65, 15.0, 12, 1, true), beaconMat);
      beacon.position.set(-2.0, 7.5, 0.0);
      scene.add(beacon);

      triggerDramaticFocus(new THREE.Vector3(-2.0, 1.2, 0.0), 1.15, 0.55);

      let landed = false;
      transientProps.push({
        mesh: crate, age: 0, maxAge: 4.0,
        onUpdate(t, dt) {
          if (!landed) {
            crate.position.y -= 14.5 * dt;
            crate.rotation.y += 1.6 * dt;
            if (crate.position.y <= 0.0) {
              crate.position.y = 0.0;
              crate.rotation.y = 0.25;
              landed = true;
              spawnExpandingRing(crate.position, 0xfacc15, 0.5, 3.5, 0.65, 0.92);
              spawnBurstParticles(crate.position.clone().add(new THREE.Vector3(0, 0.4, 0)), null, [0xfacc15, 0xfef08a, 0x38bdf8], 16, 1.1, false);
              triggerFlashLight(crate.position.clone().add(new THREE.Vector3(0, 1.4, 0)), 0xfacc15, 7.0, 0.25);
              cameraShake = Math.max(cameraShake, 0.16);
              if (onLanded) onLanded();
            }
          } else {
            beaconMat.opacity = Math.max(0, 0.42 * (1 - t * 1.4));
            if (t > 0.78) crate.scale.setScalar(Math.max(0.05, 1 - (t - 0.78) / 0.22));
          }
        },
        onDone() {
          scene.remove(beacon);
          beacon.geometry.dispose();
          beaconMat.dispose();
        },
      });
    } catch (err) {
      console.warn('Supply crate error:', err);
      if (onLanded) onLanded();
    }
  }

  function triggerAirstrike(ownerName) {
    if (stormTemporaryTimer > 0) {
      stormTemporaryTimer = 0;
      applyWeatherPreset(baseWeatherId, false);
    }

    audio.playLaserLockOn();
    triggerDramaticFocus(new THREE.Vector3(2.2, 1.0, 0), 1.45, 0.44);

    const aliveEnm = units.filter((u) => u.team === 'enemy' && !u.dead);
    const strikes = [];
    for (let i = 0; i < 6; i++) {
      const targetUnit = aliveEnm.length > 0 ? aliveEnm[i % aliveEnm.length] : null;
      const ox = (Math.random() - 0.5) * 1.1;
      const oz = (Math.random() - 0.5) * 0.9;
      const tx = targetUnit
        ? THREE.MathUtils.clamp(targetUnit.group.position.x + ox, -2.0, 11.5)
        : (0.4 + i * 1.75);
      const tz = targetUnit
        ? THREE.MathUtils.clamp(targetUnit.group.position.z + oz, -2.2, 2.2)
        : ((Math.random() - 0.5) * 3.4);
      strikes.push({ x: tx, z: tz, ox, oz, targetUnit, delay: 0.06 + i * 0.19, idx: i });
    }

    const LOCK_DUR = 0.44;
    const FLIGHT_DUR = 0.62;

    for (const st of strikes) {
      const retMatOuter = new THREE.MeshBasicMaterial({
        color: 0xff3b30, side: THREE.DoubleSide, transparent: true, opacity: 0.74, depthWrite: false,
      });
      const retMatInner = new THREE.MeshBasicMaterial({
        color: 0xfacc15, side: THREE.DoubleSide, transparent: true, opacity: 0.82, depthWrite: false,
      });
      const retOuter = new THREE.Mesh(reticleOuterGeo, retMatOuter);
      retOuter.rotation.x = -Math.PI / 2;
      retOuter.position.set(st.x, 0.032, st.z);
      retOuter.scale.setScalar(1.35);
      retOuter.visible = false;
      scene.add(retOuter);

      const retInner = new THREE.Mesh(reticleInnerGeo, retMatInner);
      retInner.rotation.x = -Math.PI / 2;
      retInner.position.set(st.x, 0.036, st.z);
      retInner.scale.setScalar(1.1);
      retInner.visible = false;
      scene.add(retInner);

      const laserMat = new THREE.MeshBasicMaterial({
        color: 0xff2a24, transparent: true, opacity: 0.78,
        blending: THREE.AdditiveBlending, depthWrite: false,
      });
      const laserBeam = new THREE.Mesh(unitBeamGeo, laserMat);
      laserBeam.visible = false;
      scene.add(laserBeam);

      const missile = buildMissileGroup();
      missile.visible = false;
      scene.add(missile);

      const p0 = new THREE.Vector3(-11.2, 12.8 + (st.idx % 3) * 1.1, st.z * 0.45 + (st.idx % 2 ? -1.8 : 1.8));
      const p1 = new THREE.Vector3(-1.4 + st.x * 0.32, 11.2 + (st.idx % 2) * 1.4, st.z * 0.68);
      const p2 = new THREE.Vector3(st.x, 0.14, st.z);
      const lockAim = new THREE.Vector3(st.x, 0.08, st.z);

      let launched = false;
      let detonated = false;
      let trailCooldown = 0;

      transientProps.push({
        mesh: missile, age: 0, maxAge: st.delay + LOCK_DUR + FLIGHT_DUR + 0.55,
        onUpdate(t, dt, rawElapsed) {
          const localT = rawElapsed - st.delay;
          if (localT < 0) return;

          // Mild homing update before dive commit (u < 0.62)
          const flightElapsed = localT - LOCK_DUR;
          if (st.targetUnit && !st.targetUnit.dead && flightElapsed < FLIGHT_DUR * 0.62) {
            p2.x = THREE.MathUtils.clamp(st.targetUnit.group.position.x + st.ox * 0.5, -2.0, 11.8);
            p2.z = THREE.MathUtils.clamp(st.targetUnit.group.position.z + st.oz * 0.5, -2.3, 2.3);
            lockAim.set(p2.x, 0.08, p2.z);
          }

          if (localT < LOCK_DUR) {
            const lk = localT / LOCK_DUR;
            retOuter.visible = true;
            retInner.visible = true;
            laserBeam.visible = true;
            retOuter.position.set(p2.x, 0.032, p2.z);
            retInner.position.set(p2.x, 0.036, p2.z);
            const shrink = THREE.MathUtils.lerp(1.42, 0.78, lk);
            retOuter.scale.setScalar(shrink);
            retOuter.rotation.z += dt * 4.2;
            retInner.scale.setScalar(shrink * (0.85 + 0.15 * Math.sin(rawElapsed * 28)));
            orientBeamBetween(laserBeam, WATCHTOWER_LASER_ORIGIN, lockAim, 0.022 + 0.010 * Math.sin(rawElapsed * 32));
            return;
          }

          if (!launched) {
            launched = true;
            missile.visible = true;
            audio.playMissileLaunch();
            if (st.idx === 2) audio.playLaserLockOn();
          }

          if (!detonated) {
            const u = Math.min(1.0, flightElapsed / FLIGHT_DUR);
            // Smooth ease-in dive acceleration so final plunge feels supersonic
            const uEase = u * u * (0.35 + 0.65 * u) + u * 0.15 * (1 - u);
            const uClamped = Math.min(1.0, uEase);
            evalQuadBezier(_bezP, _bezT, p0, p1, p2, uClamped);
            missile.position.copy(_bezP);
            if (_bezT.lengthSq() > 1e-5) {
              _bezT.normalize();
              missile.quaternion.setFromUnitVectors(_upAxis, _bezT);
            }
            if (missile.userData.flame) {
              missile.userData.flame.scale.set(1.0 + 0.25 * Math.sin(rawElapsed * 48), 0.9 + 0.3 * Math.random(), 1.0);
            }

            orientBeamBetween(laserBeam, WATCHTOWER_LASER_ORIGIN, lockAim, 0.018);
            laserMat.opacity = 0.65 * (1 - u * 0.5);
            retOuter.position.set(p2.x, 0.032, p2.z);
            retInner.position.set(p2.x, 0.036, p2.z);
            retOuter.rotation.z += dt * 7.5;

            trailCooldown -= dt;
            if (trailCooldown <= 0 && u > 0.06 && u < 0.96) {
              trailCooldown = 0.048;
              const tailPos = _bezP.clone().addScaledVector(_bezT, -0.72);
              spawnBurstParticles(tailPos, null, [0x94a3b8, 0xf97316], 2, 0.32, true);
            }

            if (u >= 1.0) {
              detonated = true;
              missile.visible = false;
              retOuter.visible = false;
              retInner.visible = false;
              laserBeam.visible = false;
              const hitPos = new THREE.Vector3(p2.x, 0.24, p2.z);
              audio.playMissileImpact();
              spawnExpandingRing(hitPos, 0xff7b1c, 0.55, 5.6, 0.54, 0.96);
              spawnExpandingRing(hitPos, 0xfef08a, 0.35, 3.2, 0.36, 0.88);
              spawnBurstParticles(hitPos, null, [0xff5400, 0xffb703, 0xfef08a, 0x334155], 18, 1.55, false);
              spawnScorchDecal(p2.x, p2.z, 2.25, 0xff6a1a, 14.0);
              triggerFlashLight(hitPos.clone().add(new THREE.Vector3(0, 1.7, 0)), 0xff9e2c, 11.0, 0.22);
              cameraShake = Math.max(cameraShake, 0.28);
              hitStopTimer = Math.max(hitStopTimer, 0.020);

              for (const uTarget of units) {
                if (uTarget.team !== 'enemy' || uTarget.dead) continue;
                const d = Math.hypot(uTarget.group.position.x - p2.x, uTarget.group.position.z - p2.z);
                if (d <= 3.7) {
                  applyDamage(uTarget, uTarget.isBoss ? 250 : 360, null, 4.2, true, hitPos);
                }
              }
            }
          }
        },
        onDone() {
          scene.remove(retOuter, retInner, laserBeam);
          retMatOuter.dispose();
          retMatInner.dispose();
          laserMat.dispose();
        },
      });
    }
  }

  function triggerOrbitalLaser(ownerName) {
    if (stormTemporaryTimer > 0) {
      stormTemporaryTimer = 0;
      applyWeatherPreset(baseWeatherId, false);
    }

    orbitalLaserActive = true;
    audio.playOrbitalLaserCharge();
    triggerDramaticFocus(new THREE.Vector3(3.4, 1.2, 0), 2.1, 0.68);
    spawnFloatingText(new THREE.Vector3(2.5, 2.8, 0), 'LASER PLASMA ORBITAL!', '#38bdf8', 15, 'bolt');

    const coreMat = new THREE.MeshBasicMaterial({
      color: 0xf0f9ff, transparent: true, opacity: 0.95,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const sheathMat = new THREE.MeshBasicMaterial({
      color: 0x0ea5e9, transparent: true, opacity: 0.44,
      blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide,
    });
    const aimMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8, transparent: true, opacity: 0.75,
      blending: THREE.AdditiveBlending, depthWrite: false,
    });
    const chargeRingMat = new THREE.MeshBasicMaterial({
      color: 0x38bdf8, side: THREE.DoubleSide, transparent: true, opacity: 0.9, depthWrite: false,
    });

    const coreBeam = new THREE.Mesh(unitBeamGeo, coreMat);
    const sheathBeam = new THREE.Mesh(unitBeamGeo, sheathMat);
    const aimBeam = new THREE.Mesh(unitBeamGeo, aimMat);
    const chargeRing = new THREE.Mesh(reticleOuterGeo, chargeRingMat);
    chargeRing.rotation.x = -Math.PI / 2;
    chargeRing.position.set(-1.2, 0.04, 0);
    coreBeam.visible = false;
    sheathBeam.visible = false;
    scene.add(coreBeam, sheathBeam, aimBeam, chargeRing);

    const CHARGE_DUR = 0.65;
    const SWEEP_DUR = 1.90;
    const FADE_DUR = 0.30;
    let sweepStarted = false;
    let dmgTick = 0;
    let sparkTick = 0;
    let scorchTick = 0;
    let beamZ = 0.0;
    const topPos = new THREE.Vector3();
    const botPos = new THREE.Vector3();

    transientProps.push({
      mesh: coreBeam, age: 0, maxAge: CHARGE_DUR + SWEEP_DUR + FADE_DUR,
      onUpdate(t, dt, rawElapsed) {
        if (rawElapsed < CHARGE_DUR) {
          const cf = rawElapsed / CHARGE_DUR;
          topPos.set(-3.2, 22.0, 0.0);
          botPos.set(-1.2, 0.04, 0.0);
          orientBeamBetween(aimBeam, topPos, botPos, 0.035 + 0.025 * Math.sin(rawElapsed * 35));
          chargeRing.scale.setScalar(THREE.MathUtils.lerp(2.8, 0.7, cf));
          chargeRing.rotation.z += dt * 5.0;
          triggerFlashLight(botPos.clone().add(new THREE.Vector3(0, 1.5, 0)), 0x38bdf8, 6.0 * cf, 0.08);
          return;
        }

        if (!sweepStarted) {
          sweepStarted = true;
          aimBeam.visible = false;
          coreBeam.visible = true;
          sheathBeam.visible = true;
          audio.playOrbitalLaserSweep();
          spawnExpandingRing(new THREE.Vector3(-1.2, 0.05, 0), 0x38bdf8, 0.5, 4.2, 0.55, 0.92);
        }

        const sweepElapsed = rawElapsed - CHARGE_DUR;
        const sf = Math.min(1.0, sweepElapsed / SWEEP_DUR);
        const fadeOut = sweepElapsed > SWEEP_DUR ? Math.max(0, 1.0 - (sweepElapsed - SWEEP_DUR) / FADE_DUR) : 1.0;

        const beamX = THREE.MathUtils.lerp(-1.2, 12.6, sf);
        // Track nearby enemy concentration smoothly along Z
        let sumZ = 0, wCnt = 0;
        for (const u of units) {
          if (u.team === 'enemy' && !u.dead && Math.abs(u.group.position.x - beamX) < 3.4) {
            sumZ += u.group.position.z;
            wCnt++;
          }
        }
        const desiredZ = wCnt > 0 ? THREE.MathUtils.clamp(sumZ / wCnt, -2.0, 2.0) : Math.sin(sf * Math.PI * 3.0) * 1.05;
        beamZ = THREE.MathUtils.lerp(beamZ, desiredZ, Math.min(1.0, dt * 6.5));

        topPos.set(beamX - 2.6, 22.0, beamZ * 0.25);
        botPos.set(beamX, 0.04, beamZ);
        const pulse = 1.0 + 0.16 * Math.sin(rawElapsed * 44.0);
        orientBeamBetween(coreBeam, topPos, botPos, 0.20 * pulse * fadeOut);
        orientBeamBetween(sheathBeam, topPos, botPos, 0.56 * pulse * fadeOut);
        coreMat.opacity = 0.98 * fadeOut;
        sheathMat.opacity = 0.58 * fadeOut;

        chargeRing.position.set(beamX, 0.04, beamZ);
        chargeRing.scale.setScalar(1.35 * fadeOut);
        chargeRing.rotation.z -= dt * 8.0;
        chargeRingMat.opacity = 0.85 * fadeOut;

        if (fadeOut > 0.3) {
          triggerFlashLight(botPos.clone().add(new THREE.Vector3(0, 1.8, 0)), 0x38bdf8, 12.0 * fadeOut, 0.10);
          cameraShake = Math.max(cameraShake, 0.15 * fadeOut);

          sparkTick -= dt;
          if (sparkTick <= 0) {
            sparkTick = 0.055;
            spawnBurstParticles(botPos.clone().add(new THREE.Vector3(0, 0.25, 0)), null, [0xe0f2fe, 0x38bdf8, 0xfacc15], 4, 1.15, false);
          }

          scorchTick -= dt;
          if (scorchTick <= 0) {
            scorchTick = 0.25;
            spawnScorchDecal(beamX, beamZ, 1.40, 0x38bdf8, 11.0);
          }

          dmgTick -= dt;
          if (dmgTick <= 0) {
            dmgTick = 0.12;
            for (const u of units) {
              if (u.team !== 'enemy' || u.dead) continue;
              const d = Math.hypot(u.group.position.x - beamX, u.group.position.z - beamZ);
              if (d <= 2.30) {
                applyDamage(u, u.isBoss ? 72 : 105, null, 2.8, true, botPos);
              }
            }
          }
        }
      },
      onDone() {
        orbitalLaserActive = false;
        scene.remove(sheathBeam, aimBeam, chargeRing);
        coreMat.dispose();
        sheathMat.dispose();
        aimMat.dispose();
        chargeRingMat.dispose();
      },
    });
  }

  function deploySentryTurret(ownerName, durationSec = 22.0) {
    if (activeSentries.length >= 2) {
      const oldest = activeSentries.reduce((a, b) => (a.life < b.life ? a : b));
      oldest.life = durationSec;
      oldest.maxLife = durationSec;
      spawnExpandingRing(oldest.group.position.clone().setY(0.05), 0x38bdf8, 0.35, 1.8, 0.45, 0.88);
      spawnFloatingText(oldest.group.position.clone().add(new THREE.Vector3(0, 1.5, 0)), 'SENTRY OVERCLOCK!', '#38bdf8', 13, 'bot');
      audio.playUpgradeFanfare();
      return;
    }

    const usedSlots = new Set(activeSentries.map((s) => s.slotIdx));
    const slotIdx = usedSlots.has(0) ? 1 : 0;
    const basePos = SENTRY_SLOTS[slotIdx];

    const grp = new THREE.Group();
    grp.position.copy(basePos);
    const pedestal = new THREE.Mesh(sentryBaseGeo, sentryMetalMat);
    pedestal.position.y = 0.16;
    pedestal.castShadow = true;
    grp.add(pedestal);

    const yawPivot = new THREE.Group();
    yawPivot.position.y = 0.38;
    const head = new THREE.Mesh(sentryHeadGeo, sentryTrimMat);
    head.castShadow = true;
    const optic = new THREE.Mesh(sentryOpticGeo, sentryOpticMat);
    optic.position.set(0.20, 0.11, 0);
    yawPivot.add(head, optic);

    for (const bz of [-0.075, 0.075]) {
      const barrel = new THREE.Mesh(sentryBarrelGeo, sentryMetalMat);
      barrel.rotation.z = -Math.PI * 0.5;
      barrel.position.set(0.36, 0.0, bz);
      yawPivot.add(barrel);
    }
    grp.add(yawPivot);
    scene.add(grp);

    spawnBeamColumn(new THREE.Vector3(basePos.x, 0.05, basePos.z), 0x06b6d4);
    spawnExpandingRing(new THREE.Vector3(basePos.x, 0.05, basePos.z), 0x38bdf8, 0.3, 1.7, 0.48, 0.90);
    spawnFloatingText(basePos.clone().add(new THREE.Vector3(0, 1.2, 0)), `SENTRY @${ownerName || 'Benteng'}`, '#38bdf8', 13, 'bot');
    audio.playUpgradeFanfare();

    activeSentries.push({
      slotIdx,
      ownerName: ownerName || 'Benteng',
      group: grp,
      yawPivot,
      life: durationSec,
      maxLife: durationSec,
      cooldown: 0.25,
      barrelFlip: 1,
    });
  }

  function triggerBioMortar(ownerName) {
    audio.playBossHorn();
    const aliveSurvs = units.filter((u) => u.team === 'survivor' && !u.dead);
    for (let i = 0; i < 3; i++) {
      const tgt = aliveSurvs.length > 0 ? aliveSurvs[i % aliveSurvs.length] : null;
      const tx = tgt ? THREE.MathUtils.clamp(tgt.group.position.x + (Math.random() - 0.5) * 1.4, -3.4, 5.2) : (-1.6 + i * 2.1);
      const tz = tgt ? THREE.MathUtils.clamp(tgt.group.position.z + (Math.random() - 0.5) * 1.1, -1.9, 1.9) : ((i - 1) * 1.3);
      const delay = 0.08 + i * 0.22;

      const globMat = new THREE.MeshStandardMaterial({
        color: 0x84cc16, emissive: 0x65a30d, emissiveIntensity: 1.4, roughness: 0.35,
      });
      const glob = new THREE.Mesh(bioGlobGeo, globMat);
      glob.visible = false;
      scene.add(glob);

      const p0 = new THREE.Vector3(14.5, 4.4, tz * 0.6);
      const p1 = new THREE.Vector3(6.2, 10.8 + i * 0.7, tz * 0.8);
      const p2 = new THREE.Vector3(tx, 0.15, tz);
      const FLIGHT_DUR = 0.85;
      let impacted = false;
      let poolTick = 0;
      let trailCooldown = 0;

      transientProps.push({
        mesh: glob, age: 0, maxAge: delay + FLIGHT_DUR + 5.5,
        onUpdate(t, dt, rawElapsed) {
          const localT = rawElapsed - delay;
          if (localT < 0) return;

          if (!impacted) {
            glob.visible = true;
            const u = Math.min(1.0, localT / FLIGHT_DUR);
            evalQuadBezier(_bezP, null, p0, p1, p2, u);
            glob.position.copy(_bezP);
            glob.rotation.x += dt * 6.0;
            glob.rotation.y += dt * 4.5;

            trailCooldown -= dt;
            if (trailCooldown <= 0 && u < 0.95) {
              trailCooldown = 0.06;
              spawnBurstParticles(_bezP.clone(), null, [0x84cc16, 0x3f6212], 1, 0.25, true);
            }

            if (u >= 1.0) {
              impacted = true;
              glob.visible = false;
              const hitPos = new THREE.Vector3(tx, 0.20, tz);
              spawnExpandingRing(hitPos, 0x84cc16, 0.4, 3.6, 0.52, 0.90);
              spawnBurstParticles(hitPos, null, [0x84cc16, 0xa3e635, 0x365314], 14, 1.1, false);
              spawnScorchDecal(tx, tz, 1.9, 0x84cc16, 6.2);
              triggerFlashLight(hitPos.clone().add(new THREE.Vector3(0, 1.2, 0)), 0x84cc16, 6.5, 0.20);
              audio.playMonsterAttack(true);
              for (const s of units) {
                if (s.team !== 'survivor' || s.dead) continue;
                const d = Math.hypot(s.group.position.x - tx, s.group.position.z - tz);
                if (d <= 2.4) applyDamage(s, 34, null, 1.8, true, hitPos);
              }
            }
          } else {
            poolTick -= dt;
            if (poolTick <= 0) {
              poolTick = 0.80;
              for (const s of units) {
                if (s.team !== 'survivor' || s.dead) continue;
                const d = Math.hypot(s.group.position.x - tx, s.group.position.z - tz);
                if (d <= 1.85) applyDamage(s, 14, null, 0.0, true);
              }
            }
          }
        },
        onDone() { globMat.dispose(); },
      });
    }
  }

  function triggerStormCurse(durationSec = 16.0) {
    stormTemporaryTimer = Math.min(24.0, Math.max(stormTemporaryTimer, durationSec));
    applyWeatherPreset('storm_rain', true);
    audio.playBossHorn();
    cameraShake = Math.max(cameraShake, 0.12);
    spawnFloatingText(new THREE.Vector3(0.5, 2.8, 0), 'BADAI BLACKOUT!', '#93c5fd', 15, 'storm');
  }

  function resetUnitsAndFx() {
    clearDeathFx();
    for (const u of units) disposeUnit(u);
    units.length = 0;
    for (const v of activeVfx) scene.remove(v.mesh);
    activeVfx.length = 0;
    for (const p of activeProjectiles) scene.remove(p.mesh);
    activeProjectiles.length = 0;
    for (const fl of floatLabels) fl.el.remove();
    floatLabels.length = 0;
    for (const tp of transientProps) {
      scene.remove(tp.mesh);
      if (tp.onDone) tp.onDone();
    }
    transientProps.length = 0;
    for (const st of activeSentries) scene.remove(st.group);
    activeSentries.length = 0;
    orbitalLaserActive = false;
    rageTimer = 0;
    hordeRageTimer = 0;
    squadShieldTimer = 0;
    stormTemporaryTimer = 0;
    finalWaveActive = false;
    dramaticFocus = null;
    slowMoScale = 1.0;
    slowMoTimer = 0;
    cameraShake = 0;
    hitStopTimer = 0;
    applyWeatherPreset(baseWeatherId, false);
    setHumanBaseVisual(1.0);
  }

  async function initEnvironment() {
    applyWeatherPreset(baseWeatherId, false);

    const warGltf = await loadGLB(ENV_PATHS.warBattlefield);
    const envScene = warGltf.scene.clone(true);
    envScene.traverse((o) => {
      if (o.isMesh || o.isSkinnedMesh) {
        const nm = o.name || (o.parent ? o.parent.name : '');
        const noCast = nm.includes('Env_MuddyGround');
        o.castShadow = !noCast;
        o.receiveShadow = true;
        o.frustumCulled = true;
        const mats = Array.isArray(o.material) ? o.material : [o.material];
        for (const mt of mats) {
          if (mt && mt.name) {
            envMaterialRefs[mt.name] = mt;
            if (mt.roughnessMap && 'roughness' in mt) {
              mt.roughness = 1.0;
            }
            if (mt.name === 'Mat_Env_MudWet' || mt.name === 'Mat_Env_AsphaltCracked' || mt.name === 'Mat_Env_RoadStripe') {
              mt.metalness = 0.0;
              mt.envMapIntensity = 0.24;
            } else if (/Concrete|Brick|Plaster|Wood|Sandbag|Grass|Rust/.test(mt.name)) {
              mt.envMapIntensity = 0.28;
            } else if (/Steel|Wire|Metal|CarPaint|PoliceWhite|Hazard|Barrel|Glass/.test(mt.name)) {
              mt.envMapIntensity = 0.52;
            } else if ('envMapIntensity' in mt) {
              mt.envMapIntensity = 0.35;
            }
          }
        }
      }
    });
    envGroup.add(envScene);
    applyWeatherPreset(baseWeatherId, false);
  }

  // Main Animation & Render Loop
  let prevTimeMs = performance.now();
  let fpsTimer = 0;
  let fpsFrames = 0;
  let currentFps = 60;
  let rafId = 0;
  const externalTickCallbacks = [];

  function animate() {
    rafId = requestAnimationFrame(animate);
    const nowMs = performance.now();
    const rawDt = Math.min(0.05, (nowMs - prevTimeMs) * 0.001);
    prevTimeMs = nowMs;

    fpsFrames++;
    fpsTimer += rawDt;
    if (fpsTimer >= 0.5) {
      currentFps = Math.round(fpsFrames / fpsTimer);
      fpsFrames = 0;
      fpsTimer = 0;
    }

    if (hitStopTimer > 0) hitStopTimer = Math.max(0, hitStopTimer - rawDt);
    if (slowMoTimer > 0) {
      slowMoTimer = Math.max(0, slowMoTimer - rawDt);
      if (slowMoTimer <= 0) slowMoScale = 1.0;
    }
    const simDt = (paused || hitStopTimer > 0) ? 0.0 : rawDt * slowMoScale;

    if (manualOrbitPause > 0) manualOrbitPause = Math.max(0, manualOrbitPause - rawDt);
    if (rageTimer > 0 && simDt > 0) rageTimer = Math.max(0, rageTimer - simDt);
    if (hordeRageTimer > 0 && simDt > 0) hordeRageTimer = Math.max(0, hordeRageTimer - simDt);
    if (squadShieldTimer > 0 && simDt > 0) squadShieldTimer = Math.max(0, squadShieldTimer - simDt);
    if (stormTemporaryTimer > 0 && simDt > 0) {
      stormTemporaryTimer -= simDt;
      if (stormTemporaryTimer <= 0) {
        stormTemporaryTimer = 0;
        applyWeatherPreset(baseWeatherId, false);
      }
    }

    for (const fn of externalTickCallbacks) fn(simDt, rawDt);

    for (let i = units.length - 1; i >= 0; i--) {
      const u = units[i];
      updateUnitAI(u, simDt);
      if (u.dead && u.deadTimer > 5.4 && !u.corpseCleaned) {
        u.corpseCleaned = true;
        disposeUnit(u);
        units.splice(i, 1);
      }
    }
    resolveUnitSeparation(simDt);

    for (let i = pendingDeathImpacts.length - 1; i >= 0; i--) {
      const imp = pendingDeathImpacts[i];
      if (simDt > 0) imp.timer -= simDt;
      if (imp.timer <= 0) {
        pendingDeathImpacts.splice(i, 1);
        if (!imp.unit.dead) continue;
        const pos = new THREE.Vector3(imp.unit.group.position.x + imp.fwd.x * imp.shift, 0.018, imp.unit.group.position.z + imp.fwd.z * imp.shift);
        spawnExpandingRing(pos, imp.theme.dustColor || 0x6b533b, 0.45 * imp.theme.dustScale, 2.25 * imp.theme.dustScale, 0.46, 0.56);
        spawnBurstParticles(pos.clone().setY(0.10), null, [imp.theme.dustColor || 0x6b533b, 0x3b2a1e], 7, 0.85, true);
        cameraShake = Math.max(cameraShake, imp.theme.shake);
        audio.playDeathThud(imp.theme.shake);
      }
    }

    for (let i = deathParticles.length - 1; i >= 0; i--) {
      const dp = deathParticles[i];
      dp.life -= simDt;
      if (dp.life <= 0) {
        scene.remove(dp.mesh);
        dp.mesh.material.dispose();
        deathParticles.splice(i, 1);
        continue;
      }
      if (simDt > 0) {
        dp.vy -= (dp.lowDust ? 4.2 : 14.5) * simDt;
        dp.mesh.position.x += dp.vx * simDt;
        dp.mesh.position.y += dp.vy * simDt;
        dp.mesh.position.z += dp.vz * simDt;
        dp.mesh.rotation.x += dp.rx * simDt;
        dp.mesh.rotation.y += dp.ry * simDt;
        if (dp.mesh.position.y < 0.032) {
          dp.mesh.position.y = 0.032;
          dp.vy = Math.abs(dp.vy) * 0.24;
          dp.vx *= 0.52; dp.vz *= 0.52;
        }
        const frac = dp.life / dp.maxLife;
        if (dp.lowDust) dp.mesh.material.opacity = 0.72 * frac;
        else if (frac < 0.28) dp.mesh.scale.setScalar(dp.baseScale * Math.max(0.05, frac / 0.28));
      }
    }

    for (let i = deathDecals.length - 1; i >= 0; i--) {
      const dd = deathDecals[i];
      if (simDt > 0) dd.age += simDt;
      if (dd.kind === 'puddle') {
        const p = Math.min(1.0, dd.age / dd.growDur);
        dd.mesh.scale.setScalar(0.22 + (dd.targetScale - 0.22) * (1.0 - Math.pow(1.0 - p, 3.0)));
      } else if (dd.kind === 'scorch') {
        if (dd.coreMat) {
          const hotFrac = Math.max(0, 1.0 - dd.age / dd.hotDur);
          dd.coreMat.opacity = 0.70 * hotFrac;
          if (hotFrac <= 0.001 && dd.coreMesh) dd.coreMesh.visible = false;
        }
        const rem = dd.maxLife - dd.age;
        dd.mesh.material.opacity = rem < 3.0 ? dd.baseOpacity * Math.max(0, rem / 3.0) : dd.baseOpacity;
        if (dd.age >= dd.maxLife) {
          scene.remove(dd.mesh);
          dd.mesh.material.dispose();
          if (dd.coreMesh) {
            scene.remove(dd.coreMesh);
            dd.coreMat.dispose();
          }
          deathDecals.splice(i, 1);
        }
      } else {
        const p = Math.min(1.0, dd.age / dd.maxLife);
        dd.mesh.scale.setScalar(dd.startScale + (dd.endScale - dd.startScale) * p);
        dd.mesh.material.opacity = dd.baseOpacity * (1.0 - p);
        if (dd.age >= dd.maxLife) {
          scene.remove(dd.mesh);
          dd.mesh.material.dispose();
          deathDecals.splice(i, 1);
        }
      }
    }

    // Update Fortress Pillbox Auto-Sentry Turrets
    if (simDt > 0) {
      for (let i = activeSentries.length - 1; i >= 0; i--) {
        const st = activeSentries[i];
        st.life -= simDt;
        if (st.life <= 0) {
          spawnBurstParticles(st.group.position.clone().add(new THREE.Vector3(0, 0.4, 0)), null, [0x38bdf8, 0x94a3b8], 10, 0.9, false);
          scene.remove(st.group);
          activeSentries.splice(i, 1);
          continue;
        }

        let best = null;
        let bestD = 14.5;
        for (const e of units) {
          if (e.dead || e.team !== 'enemy') continue;
          const d = Math.hypot(e.group.position.x - st.group.position.x, e.group.position.z - st.group.position.z);
          if (d < bestD) { bestD = d; best = e; }
        }

        if (best) {
          const desiredYaw = Math.atan2(-(best.group.position.z - st.group.position.z), best.group.position.x - st.group.position.x);
          let diff = desiredYaw - st.yawPivot.rotation.y;
          while (diff > Math.PI) diff -= Math.PI * 2;
          while (diff < -Math.PI) diff += Math.PI * 2;
          st.yawPivot.rotation.y += diff * Math.min(1.0, simDt * 12.0);
        }

        st.cooldown -= simDt;
        if (best && st.cooldown <= 0) {
          st.cooldown = 0.26;
          st.barrelFlip *= -1;
          const cy = Math.cos(st.yawPivot.rotation.y);
          const sy = Math.sin(st.yawPivot.rotation.y);
          const latZ = 0.075 * st.barrelFlip;
          const muz = new THREE.Vector3(
            st.group.position.x + cy * 0.62 - sy * latZ,
            st.group.position.y + 0.40,
            st.group.position.z - sy * 0.62 + cy * latZ,
          );
          const aimPt = best.group.position.clone().add(new THREE.Vector3(0, best.height * 0.56, 0));
          triggerFlashLight(muz, 0x38bdf8, 4.4, 0.05);
          audio.playSentryShot();
          const tgtRef = best;
          spawnProjectile(muz, aimPt, 0x38bdf8, 38.0, () => {
            applyDamage(tgtRef, 28, null, 0.55, true, st.group.position);
          });
        }
      }
    }

    for (let i = transientProps.length - 1; i >= 0; i--) {
      const tp = transientProps[i];
      tp.age += rawDt;
      const frac = Math.min(1.0, tp.age / tp.maxAge);
      if (tp.onUpdate) tp.onUpdate(frac, rawDt, tp.age);
      if (tp.age >= tp.maxAge) {
        scene.remove(tp.mesh);
        if (tp.onDone) tp.onDone();
        transientProps.splice(i, 1);
      }
    }

    for (let i = activeVfx.length - 1; i >= 0; i--) {
      const v = activeVfx[i];
      v.life -= rawDt;
      if (v.life <= 0) {
        scene.remove(v.mesh);
        activeVfx.splice(i, 1);
      }
    }

    for (let i = activeProjectiles.length - 1; i >= 0; i--) {
      const p = activeProjectiles[i];
      const step = p.speed * simDt;
      p.mesh.position.addScaledVector(p.dir, step);
      p.distLeft -= step;
      if (p.distLeft <= 0) {
        scene.remove(p.mesh);
        if (!p.sharedGeo) p.mesh.geometry.dispose();
        p.mesh.material.dispose();
        activeProjectiles.splice(i, 1);
        if (p.onImpact) p.onImpact();
      }
    }

    // Animate Fortress Defense Gate Shield Visuals
    const tNow = nowMs * 0.001;
    if (humanBaseHpRatio < 0.28 && humanBaseHpRatio > 0.001) {
      const flash = 0.5 + 0.5 * Math.sin(tNow * 10.5);
      humanShieldMat.opacity = 0.16 + 0.34 * flash;
      humanSparkCooldown -= rawDt;
      if (humanSparkCooldown <= 0) {
        humanSparkCooldown = 0.65;
        spawnTimedVfx(VFX_PATHS.spark, new THREE.Vector3(HUMAN_BASE_X + 0.25, 1.0, (Math.random() - 0.5) * 1.8), new THREE.Vector3(1, 0, 0), { scale: 0.9, life: 0.22 });
      }
    } else {
      humanShieldMat.opacity = squadShieldTimer > 0 ? 0.36 : 0.22;
    }

    // Sweep Watchtower Searchlight across brown earth combat zone
    searchlightPivot.rotation.y = Math.sin(tNow * 0.55) * 0.38;

    // Gentle drift of moody East fog/mist sprites
    for (const m of roadMistMeta) {
      m.sprite.position.x = m.baseX + Math.sin(tNow * 0.28 + m.phase) * 0.45;
      m.sprite.position.z = m.baseZ + Math.cos(tNow * 0.22 + m.phase) * 0.28;
      m.sprite.material.opacity = m.baseOp * (0.85 + 0.15 * Math.sin(tNow * 0.55 + m.phase));
    }

    // Atmosphere & Weather FX
    skyUniforms.uTime.value = tNow;
    skyDome.position.set(camera.position.x, 0, camera.position.z);
    const wPreset = WEATHER_PRESETS[activeWeatherId] || WEATHER_PRESETS.war_dusk;
    const fBase = wPreset.fireInt;
    fortressFireLight.intensity = fBase * (0.86 + 0.14 * Math.sin(tNow * 8.4));
    midWreckFireLight.intensity = fBase * 0.76 * (0.86 + 0.14 * Math.cos(tNow * 9.2 + 0.8));
    fireHaloMatN.opacity = wPreset.fireHaloAlpha * (0.78 + 0.22 * Math.sin(tNow * 10.0));
    fireHaloMatS.opacity = wPreset.fireHaloAlpha * (0.78 + 0.22 * Math.cos(tNow * 10.4));
    fireHaloMatMidR.opacity = wPreset.fireHaloAlpha * 0.86 * (0.78 + 0.22 * Math.sin(tNow * 9.6 + 1.1));

    const sirenWave = Math.sin(tNow * 6.4);
    const sirenPeak = (activeWeatherId === 'war_dusk' || activeWeatherId === 'storm_rain') ? 0.45 : 0.20;
    policeHaloRed.material.opacity = sirenPeak * (0.14 + 0.86 * Math.pow(Math.max(0, sirenWave), 1.6));
    policeHaloBlue.material.opacity = sirenPeak * (0.14 + 0.86 * Math.pow(Math.max(0, -sirenWave), 1.6));

    if (wPreset.lightning) {
      lightningState.timer -= rawDt;
      if (lightningState.timer <= 0) {
        lightningState.flash = 1.0;
        lightningState.timer = 4.2 + Math.random() * 5.0;
      }
      if (lightningState.flash > 0.001) {
        lightningState.flash = Math.max(0.0, lightningState.flash - rawDt * 3.0);
        const fp = Math.max(0, lightningState.flash);
        skyUniforms.uFlash.value = fp;
        rimLight.intensity = wPreset.rimInt + fp * 2.2;
        hemi.intensity = wPreset.hemiInt + fp * 0.8;
      } else {
        skyUniforms.uFlash.value = 0;
        rimLight.intensity = finalWaveActive ? wPreset.rimInt + 0.45 : wPreset.rimInt;
        hemi.intensity = wPreset.hemiInt;
      }
    }

    const smArr = smokeGeo.attributes.position.array;
    for (let i = 0; i < SMOKE_COUNT; i++) {
      const sp = smokeMeta[i];
      sp.age += rawDt;
      if (sp.age >= sp.maxAge) sp.age = 0;
      const p = sp.age / sp.maxAge;
      const em = sp.emitter;
      smArr[i * 3 + 0] = em.x + sp.vx * sp.age + Math.sin(tNow * 1.4 + p * 4.0) * 0.22 * p;
      smArr[i * 3 + 1] = em.y + sp.age * 1.1;
      smArr[i * 3 + 2] = em.z + sp.vz * sp.age;
    }
    smokeGeo.attributes.position.needsUpdate = true;

    if (rainLines.visible) {
      const arr = rainGeo.attributes.position.array;
      for (let i = 0; i < RAIN_COUNT; i++) {
        const s3 = i * 3;
        let rx = rainSeeds[s3] + 2.8 * rawDt;
        let ry = rainSeeds[s3 + 1] - 20.0 * rawDt;
        let rz = rainSeeds[s3 + 2] + 0.7 * rawDt;
        if (ry < 0) {
          ry = 13.5 + Math.random() * 1.5;
          rx = (Math.random() - 0.5) * 38;
          rz = (Math.random() - 0.5) * 22;
        }
        if (rx > 19) rx -= 38;
        rainSeeds[s3] = rx; rainSeeds[s3 + 1] = ry; rainSeeds[s3 + 2] = rz;
        const i6 = i * 6;
        arr[i6] = rx; arr[i6 + 1] = ry; arr[i6 + 2] = rz;
        arr[i6 + 3] = rx - 0.10; arr[i6 + 4] = ry + 0.78; arr[i6 + 5] = rz - 0.03;
      }
      rainGeo.attributes.position.needsUpdate = true;
    }

    const drawN = Math.min(PARTICLE_MAX, wPreset.particleCount);
    const pArr = partGeo.attributes.position.array;
    for (let i = 0; i < drawN; i++) {
      const m = partMeta[i];
      const i3 = i * 3;
      pArr[i3 + 1] += (i % 3 === 0 ? m.spdY * 0.7 : -m.spdY * 0.4) * rawDt;
      pArr[i3] += m.spdX * rawDt;
      if (pArr[i3] > 16) pArr[i3] = -16;
      if (pArr[i3 + 1] < 0.05) pArr[i3 + 1] = 5.4;
      if (pArr[i3 + 1] > 6.2) pArr[i3 + 1] = 0.4;
    }
    partGeo.attributes.position.needsUpdate = true;

    // Smart 9:16 Director Camera (Opsi 1 Siege Lane default, Opsi 2 Diagonal 3/4, Opsi 3 Wide, Topdown + Live Zoom)
    if (manualOrbitPause <= 0) {
      const aliveSurvs = units.filter((u) => u.team === 'survivor' && !u.dead);
      const aliveEnms = units.filter((u) => u.team === 'enemy' && !u.dead);
      const hasBoss = aliveEnms.some((e) => e.isBoss);
      let targetFov = 53;
      let trackLerp = 0.06;

      if (dramaticFocus && dramaticFocus.timer > 0) {
        dramaticFocus.timer -= rawDt;
        const tx = THREE.MathUtils.clamp(dramaticFocus.targetPos.x, -3.5, 9.5);
        _desiredTarget.set(tx, 1.1, dramaticFocus.targetPos.z * 0.30);
        _desiredBasePos.set(tx - 7.4, 9.8, 1.2);
        targetFov = 52;
        trackLerp = 0.09;
      } else if (camMode === 'diagonal') {
        _desiredTarget.set(1.2, 1.0, -0.3);
        _desiredBasePos.set(-5.2, 10.6, 22.8);
        targetFov = 58;
      } else if (camMode === 'wide') {
        _desiredTarget.set(3.2, 0.2, 0.0);
        _desiredBasePos.set(-13.6, 19.6, 0.6);
        targetFov = 56;
      } else if (camMode === 'topdown') {
        _desiredTarget.set(3.2, 0.0, 0.0);
        _desiredBasePos.set(-2.2, 23.5, 0.3);
        targetFov = 54;
      } else if (camMode === 'fortress') {
        _desiredTarget.set(-2.0, 1.0, -0.2);
        _desiredBasePos.set(-9.2, 9.6, 3.8);
        targetFov = 54;
      } else if (camMode === 'auto') {
        const maxSurvX = aliveSurvs.length > 0 ? aliveSurvs.reduce((mx, u) => Math.max(mx, u.group.position.x), -3.5) : -2.8;
        const minEnmX = aliveEnms.length > 0 ? aliveEnms.reduce((mn, u) => Math.min(mn, u.group.position.x), 8.5) : 6.0;
        const frontX = THREE.MathUtils.clamp(0.5 * (maxSurvX + minEnmX), -1.5, 6.5);
        _desiredTarget.set(frontX + 2.8, 0.2, -0.05);
        _desiredBasePos.set(frontX - 11.4, hasBoss ? 17.4 : 16.2, 0.45);
        targetFov = 53;
      } else {
        // Default 'siege_lane' (Opsi 1: Vertical Over-the-Fortress Lane View, central pushed forward)
        _desiredTarget.set(3.4, 0.2, -0.05);
        _desiredBasePos.set(-11.4, 16.2, 0.45);
        targetFov = 53;
      }

      _desiredCamPos.copy(_desiredBasePos).sub(_desiredTarget).multiplyScalar(zoomScale).add(_desiredTarget);
      controls.target.lerp(_desiredTarget, trackLerp);
      camera.position.lerp(_desiredCamPos, trackLerp);
      if (Math.abs(camera.fov - targetFov) > 0.02) {
        camera.fov = THREE.MathUtils.lerp(camera.fov, targetFov, 0.08);
        camera.updateProjectionMatrix();
      }
    }

    if (combatFlash.timer > 0) {
      combatFlash.timer = Math.max(0, combatFlash.timer - rawDt);
      combatFlashLight.intensity = combatFlash.maxInt * (combatFlash.timer / combatFlash.dur);
    } else if (combatFlashLight.intensity > 0) {
      combatFlashLight.intensity = 0;
    }

    controls.update();

    const { w: stageW, h: stageH } = getStageSize();
    for (const u of units) {
      if (!u.hudEl) continue;
      if (u.dead && u.deadTimer > 1.8) {
        u.hudEl.style.display = 'none';
        continue;
      }
      let anchorH = u.height + 0.28;
      if (u.dead) anchorH = THREE.MathUtils.lerp(u.height + 0.25, 0.55, Math.min(1, u.deadTimer / 0.7));
      _tmpVec.set(u.group.position.x, u.group.position.y + anchorH, u.group.position.z).project(camera);
      if (_tmpVec.z > 1 || _tmpVec.x < -1.12 || _tmpVec.x > 1.12 || _tmpVec.y < -1.1 || _tmpVec.y > 1.1) {
        u.hudEl.style.display = 'none';
      } else {
        u.hudEl.style.display = 'block';
        u.hudEl.style.left = `${(_tmpVec.x * 0.5 + 0.5) * stageW}px`;
        u.hudEl.style.top = `${(-_tmpVec.y * 0.5 + 0.5) * stageH}px`;
        u.hpFillEl.style.width = `${Math.max(0, (u.hp / u.maxHp) * 100)}%`;
      }
    }

    for (let i = floatLabels.length - 1; i >= 0; i--) {
      const fd = floatLabels[i];
      fd.life -= rawDt;
      fd.pos.y += 1.15 * rawDt;
      if (fd.life <= 0) {
        fd.el.remove();
        floatLabels.splice(i, 1);
        continue;
      }
      _tmpVec.copy(fd.pos).project(camera);
      fd.el.style.left = `${(_tmpVec.x * 0.5 + 0.5) * stageW}px`;
      fd.el.style.top = `${(-_tmpVec.y * 0.5 + 0.5) * stageH}px`;
      fd.el.style.opacity = `${Math.max(0, fd.life / fd.maxLife)}`;
    }

    if (cameraShake > 0.002) {
      _shakeVec.set((Math.random() - 0.5) * cameraShake, (Math.random() - 0.5) * cameraShake * 0.65, (Math.random() - 0.5) * cameraShake);
      camera.position.add(_shakeVec);
      controls.target.addScaledVector(_shakeVec, 0.35);
      cameraShake = Math.max(0.0, cameraShake - rawDt * 0.85);
    } else {
      _shakeVec.set(0, 0, 0);
      cameraShake = 0;
    }

    if (bloomEnabled) composer.render();
    else renderer.render(scene, camera);

    if (_shakeVec.lengthSq() > 0) {
      camera.position.sub(_shakeVec);
      controls.target.addScaledVector(_shakeVec, -0.35);
    }
  }

  animate();

  return {
    initEnvironment,
    onTick(fn) { externalTickCallbacks.push(fn); },
    setPaused(val) { paused = Boolean(val); },
    isPaused() { return paused; },
    setCameraMode(mode) { camMode = mode; manualOrbitPause = 0; },
    setZoomScale(val) { zoomScale = THREE.MathUtils.clamp(Number(val) || 1.0, 0.60, 1.65); manualOrbitPause = 0; },
    setWeather(weatherId) { stormTemporaryTimer = 0; applyWeatherPreset(weatherId, false); },
    setBloom(val) { bloomEnabled = Boolean(val); syncBloomSkyMaterial(); },
    setFinalWave(val) { finalWaveActive = Boolean(val); applyWeatherPreset(activeWeatherId, activeWeatherId === 'storm_rain'); },
    setHumanBaseVisual,
    spawnSurvivor,
    upgradeSurvivor,
    spawnEnemy,
    evolveEnemy,
    triggerHealPulse,
    triggerRageAura,
    triggerHordeFrenzy,
    triggerSupplyDrop,
    triggerAirstrike,
    triggerOrbitalLaser,
    deploySentryTurret,
    triggerBioMortar,
    triggerStormCurse,
    resetUnitsAndFx,
    getUnits() { return units; },
    getDiagnostics() {
      const mud = envMaterialRefs.Mat_Env_MudWet;
      return {
        fps: currentFps,
        drawCalls: renderer.info.render.calls,
        triangles: renderer.info.render.triangles,
        textures: renderer.info.memory.textures,
        geometries: renderer.info.memory.geometries,
        bloomEnabled,
        activeWeatherId,
        activeSentries: activeSentries.length,
        orbitalLaserActive,
        scorchCount: deathDecals.filter((d) => d.kind === 'scorch').length,
        mudMat: mud ? {
          roughness: mud.roughness,
          metalness: mud.metalness,
          envMapIntensity: mud.envMapIntensity,
          hasRoughnessMap: Boolean(mud.roughnessMap),
          hasVertexColors: Boolean(mud.vertexColors),
        } : null,
      };
    },
    getStats() {
      let survAlive = 0, enmAlive = 0;
      let topBoss = null;
      let maxSurvX = HUMAN_BASE_X, minEnmX = ENEMY_SPAWN_MAX_X;
      for (const u of units) {
        if (u.dead) continue;
        if (u.team === 'survivor') {
          survAlive++;
          if (u.group.position.x > maxSurvX) maxSurvX = u.group.position.x;
        } else {
          enmAlive++;
          if (u.group.position.x < minEnmX) minEnmX = u.group.position.x;
          if (u.isBoss && (!topBoss || u.hp > topBoss.hp)) topBoss = u;
        }
      }
      return {
        fps: currentFps,
        survAlive,
        enmAlive,
        topBoss,
        rageActive: rageTimer > 0,
        hordeRageActive: hordeRageTimer > 0,
        shieldActive: squadShieldTimer > 0,
        stormActive: stormTemporaryTimer > 0,
        activeSentries: activeSentries.length,
        orbitalLaserActive,
      };
    },
    destroy() {
      cancelAnimationFrame(rafId);
      resizeObs.disconnect();
      window.removeEventListener('resize', handleResize);
      renderer.dispose();
    },
  };
}
