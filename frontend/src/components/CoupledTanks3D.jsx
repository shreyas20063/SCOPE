/**
 * CoupledTanks3D — Holographic Lab 3D visualization.
 *
 * Two glass tanks with refraction, neon rim glow, bloom post-processing,
 * animated water with surface ripple, droplet particles, flow spheres,
 * star-field backdrop, and state-reactive visual effects.
 *
 * Props:
 *   animation: { t, h1, h2, q1, q2, dt, num_frames, tank_area, orifice_area,
 *                h1_ref, h2_ref, is_stable, overflow_1, overflow_2, any_saturated, q2_eq }
 *   isStable: boolean
 */

import React, { useRef, useEffect, useCallback, useState, useMemo } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass';

const lerp = (a, b, t) => a + (b - a) * t;
const SPEED_OPTIONS = [0.5, 1, 2, 4];
const MAX_TANK_HEIGHT = 2.5;
const TANK_RADIUS = 0.5;
const TANK_GAP = 1.8;
const NUM_DROPLETS = 20;

function CoupledTanks3D({ animation, isStable, isDark = true }) {
  const containerRef = useRef(null);
  const rendererRef = useRef(null);
  const composerRef = useRef(null);
  const sceneRef = useRef(null);
  const cameraRef = useRef(null);
  const controlsRef = useRef(null);
  const clockRef = useRef(new THREE.Clock());
  const objectsRef = useRef({});

  const frameRef = useRef(0);
  const lastFrameTimeRef = useRef(0);
  const playingRef = useRef(true);
  const speedRef = useRef(1);
  const animationRef = useRef(null);

  const [isPlaying, setIsPlaying] = useState(true);
  const [currentTime, setCurrentTime] = useState(0);
  const [speed, setSpeed] = useState(1);

  useEffect(() => { playingRef.current = isPlaying; }, [isPlaying]);
  useEffect(() => { speedRef.current = speed; }, [speed]);

  const COLORS = useMemo(() => isDark ? {
    tank1Water: 0x3b82f6,
    tank2Water: 0x8b5cf6,
    tankGlass: 0x94a3b8,
    pipe: 0x64748b,
    pipeEmissive: 0x475569,
    inflow1: 0x3b82f6,
    inflow2: 0x8b5cf6,
    droplet1: 0x60a5fa,
    droplet2: 0xa78bfa,
    ground: 0x080e1a,
    gridMain: 0x334155,
    gridSecondary: 0x1a2744,
    background: 0x060c18,
    refLine: 0x34d399,
    overflow: 0xf59e0b,
    unstableRim: 0xef4444,
    rim1: 0x3b82f6,
    rim2: 0x8b5cf6,
    couplingRing: 0x94a3b8,
    ambientIntensity: 0.35,
    hemiIntensity: 0.25,
    keyIntensity: 1.0,
    fogNear: 10,
    fogFar: 25,
    glassOpacity: 0.08,
    groundRoughness: 0.85,
    toneExposure: 1.3,
  } : {
    // Textbook paper palette (the app is pinned to data-theme="light").
    // Water matches the h1/h2 traces (steel, berry), inflow pipes the pump
    // traces q1/q2 (navy, orchid); slate rims and pipes, one paper sheet.
    tank1Water: 0x4d7fb3,    // Steel  = h1 trace
    tank2Water: 0xa8456f,    // Berry  = h2 trace
    tankGlass: 0xc8ccd6,     // Rule grey: the glass wall reads on paper
    pipe: 0x3a4252,          // Ink-2 (slate)
    pipeEmissive: 0x000000,
    inflow1: 0x1d3f6e,       // Navy   = q1 trace
    inflow2: 0x8e4f9e,       // Orchid = q2 trace
    droplet1: 0x7fa3c9,
    droplet2: 0xc77b9b,
    ground: 0xebe5d2,        // Paper floor; background and fog use the same colour
    gridMain: 0x9aa0ad,
    gridSecondary: 0xc8ccd6,
    background: 0xebe5d2,
    refLine: 0x2f7a4b,       // Forest
    overflow: 0xb5810f,      // Ochre
    unstableRim: 0xb8372f,   // Brick
    rim1: 0x3a4252,
    rim2: 0x3a4252,
    couplingRing: 0x6a7080,  // Ink-3
    ambientIntensity: 0.35,
    hemiIntensity: 0.35,
    keyIntensity: 1.0,
    fogNear: 14,
    fogFar: 30,
    glassOpacity: 0.1,
    groundRoughness: 0.6,
    toneExposure: 1.0,
  }, [isDark]);

  const initScene = useCallback(() => {
    if (!containerRef.current) return;
    const width = containerRef.current.clientWidth;
    const height = containerRef.current.clientHeight;

    // Scene
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(COLORS.ground);
    scene.fog = new THREE.Fog(COLORS.ground, COLORS.fogNear, COLORS.fogFar);
    sceneRef.current = scene;

    // Camera
    const camera = new THREE.PerspectiveCamera(40, width / height, 0.01, 100);
    // Framed so the full 2.5 m tanks and the inflow pipes above them fit.
    camera.position.set(3.4, 2.8, 4.2);
    camera.lookAt(0, 1.15, 0);
    cameraRef.current = camera;

    // Renderer
    const renderer = new THREE.WebGLRenderer({
      antialias: true, alpha: true, powerPreference: 'high-performance',
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    // No tone mapping on paper: ACES filmic bleaches paper and printed inks.
    renderer.toneMapping = isDark ? THREE.ACESFilmicToneMapping : THREE.NoToneMapping;
    renderer.toneMappingExposure = COLORS.toneExposure;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    containerRef.current.appendChild(renderer.domElement);
    rendererRef.current = renderer;

    // No bloom: on a paper background (luminance ~0.94, above the 0.85
    // threshold) it washed the whole frame. OutputPass does the sRGB output.
    const composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));
    composer.addPass(new OutputPass());
    composerRef.current = composer;

    // Controls
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.rotateSpeed = 0.5;
    controls.zoomSpeed = 0.8;
    controls.minDistance = 1.5;
    controls.maxDistance = 8.0;
    controls.maxPolarAngle = Math.PI * 0.85;
    controls.target.set(0, 1.15, 0);
    controls.update();
    controlsRef.current = controls;

    setupLighting(scene);
    setupEnvironment(scene);
    buildTanks(scene);
    buildPipes(scene);
    createDroplets(scene);

    // Resize handler
    const onResize = () => {
      if (!containerRef.current) return;
      const w = containerRef.current.clientWidth;
      const h = containerRef.current.clientHeight;
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
      renderer.setSize(w, h);
      composer.setSize(w, h);
    };
    const resizeObs = new ResizeObserver(onResize);
    resizeObs.observe(containerRef.current);

    // Render loop
    clockRef.current.start();
    let animId;
    const renderLoop = (ts) => {
      const anim = animationRef.current;
      if (anim && anim.num_frames >= 2 && playingRef.current) {
        const frameDt = (anim.dt || 0.04) * 1000;
        const elapsed = ts - lastFrameTimeRef.current;
        const adjusted = frameDt / speedRef.current;
        if (elapsed >= adjusted) {
          lastFrameTimeRef.current = ts;
          frameRef.current = (frameRef.current + 1) % anim.num_frames;
          setCurrentTime(anim.t[frameRef.current] || 0);
        }
      }
      if (anim) updatePositions(anim, frameRef.current);

      controls.update();
      updateGlowEffects(clockRef.current.getElapsedTime());
      composer.render();
      animId = requestAnimationFrame(renderLoop);
    };
    animId = requestAnimationFrame(renderLoop);

    return () => {
      cancelAnimationFrame(animId);
      resizeObs.disconnect();
      if (controlsRef.current) {
        controlsRef.current.dispose();
        controlsRef.current = null;
      }
      composer.dispose();
      renderer.dispose();
      scene.traverse((obj) => {
        if (obj.geometry) obj.geometry.dispose();
        if (obj.material) {
          if (Array.isArray(obj.material)) obj.material.forEach(m => m.dispose());
          else obj.material.dispose();
        }
      });
      if (containerRef.current && renderer.domElement.parentNode === containerRef.current) {
        containerRef.current.removeChild(renderer.domElement);
      }
    };
  }, [COLORS, isDark]);

  // ── Lighting ──────────────────────────────────────────────────────
  const setupLighting = (scene) => {
    scene.add(new THREE.AmbientLight(0xffffff, COLORS.ambientIntensity));
    scene.add(new THREE.HemisphereLight(
      isDark ? 0xb0d0ff : 0xfffaf0,
      isDark ? 0x404040 : 0xddd5b8,
      COLORS.hemiIntensity
    ));

    const key = new THREE.DirectionalLight(0xffffff, COLORS.keyIntensity);
    key.position.set(3, 6, 4);
    key.castShadow = true;
    key.shadow.mapSize.set(2048, 2048);
    key.shadow.camera.near = 0.1;
    key.shadow.camera.far = 20;
    key.shadow.camera.left = -4;
    key.shadow.camera.right = 4;
    key.shadow.camera.top = 4;
    key.shadow.camera.bottom = -1;
    key.shadow.bias = -0.0003;
    scene.add(key);

    const fill = new THREE.DirectionalLight(0xfff5e6, 0.3);
    fill.position.set(-3, 3, 2);
    scene.add(fill);
  };

  // ── Environment ───────────────────────────────────────────────────
  const setupEnvironment = (scene) => {
    // One continuous sheet: the floor is unlit and exactly the background
    // colour, so there is no horizon; a shadow catcher keeps contact shadows.
    const ground = new THREE.Mesh(
      new THREE.CircleGeometry(40, 64),
      new THREE.MeshBasicMaterial({ color: COLORS.ground })
    );
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.006;
    scene.add(ground);

    const shadowCatcher = new THREE.Mesh(
      new THREE.PlaneGeometry(10, 10),
      new THREE.ShadowMaterial({ opacity: 0.16 })
    );
    shadowCatcher.rotation.x = -Math.PI / 2;
    // 5 mm below the water's base: coplanar with it, the shadow map acned.
    shadowCatcher.position.y = -0.005;
    shadowCatcher.receiveShadow = true;
    scene.add(shadowCatcher);

    // Grid lines
    const gridGroup = new THREE.Group();
    gridGroup.position.y = 0.001;
    for (let i = -5; i <= 5; i++) {
      const pts = [new THREE.Vector3(i * 0.5, 0, -5), new THREE.Vector3(i * 0.5, 0, 5)];
      const geo = new THREE.BufferGeometry().setFromPoints(pts);
      const mat = new THREE.LineBasicMaterial({
        color: i === 0 ? COLORS.gridMain : COLORS.gridSecondary,
        transparent: true, opacity: i === 0 ? (isDark ? 0.25 : 0.45) : (isDark ? 0.08 : 0.2),
      });
      gridGroup.add(new THREE.Line(geo, mat));
    }
    for (let i = -5; i <= 5; i++) {
      const pts = [new THREE.Vector3(-5, 0, i * 0.5), new THREE.Vector3(5, 0, i * 0.5)];
      const geo = new THREE.BufferGeometry().setFromPoints(pts);
      const mat = new THREE.LineBasicMaterial({
        color: COLORS.gridSecondary, transparent: true, opacity: isDark ? 0.06 : 0.18,
      });
      gridGroup.add(new THREE.Line(geo, mat));
    }
    scene.add(gridGroup);
  };


  // ── Tanks ─────────────────────────────────────────────────────────
  const buildTanks = (scene) => {
    const obj = objectsRef.current;
    const tankX1 = -TANK_GAP / 2;
    const tankX2 = TANK_GAP / 2;

    // Glass cylinders with refraction
    const tankGeo = new THREE.CylinderGeometry(TANK_RADIUS, TANK_RADIUS, MAX_TANK_HEIGHT, 32, 1, true);

    const glassMat1 = new THREE.MeshPhysicalMaterial({
      color: isDark ? 0xddeeff : COLORS.tankGlass,
      transparent: true,
      opacity: COLORS.glassOpacity,
      roughness: 0.05,
      metalness: 0.05,
      side: THREE.FrontSide,
      depthWrite: false,
    });
    const tank1 = new THREE.Mesh(tankGeo, glassMat1);
    tank1.position.set(tankX1, MAX_TANK_HEIGHT / 2, 0);
    tank1.renderOrder = 10;
    scene.add(tank1);

    const glassMat2 = glassMat1.clone();
    const tank2 = new THREE.Mesh(tankGeo.clone(), glassMat2);
    tank2.position.set(tankX2, MAX_TANK_HEIGHT / 2, 0);
    tank2.renderOrder = 10;
    scene.add(tank2);

    // Neon rim rings — thicker, more emissive
    const ringGeo = new THREE.TorusGeometry(TANK_RADIUS, 0.025, 12, 32);

    const rimMat1 = new THREE.MeshStandardMaterial({
      color: COLORS.rim1, emissive: COLORS.rim1, emissiveIntensity: isDark ? 0.3 : 0.1,
      roughness: isDark ? 0.2 : 0.45, metalness: isDark ? 0.6 : 0.15,
    });
    const topRing1 = new THREE.Mesh(ringGeo, rimMat1);
    topRing1.rotation.x = Math.PI / 2;
    topRing1.position.set(tankX1, MAX_TANK_HEIGHT, 0);
    scene.add(topRing1);
    obj.topRing1 = topRing1;
    obj.rimMat1 = rimMat1;

    const botRing1 = new THREE.Mesh(ringGeo.clone(), rimMat1.clone());
    botRing1.rotation.x = Math.PI / 2;
    botRing1.position.set(tankX1, 0, 0);
    scene.add(botRing1);
    obj.botRing1 = botRing1;

    const rimMat2 = new THREE.MeshStandardMaterial({
      color: COLORS.rim2, emissive: COLORS.rim2, emissiveIntensity: isDark ? 0.3 : 0.1,
      roughness: isDark ? 0.2 : 0.45, metalness: isDark ? 0.6 : 0.15,
    });
    const topRing2 = new THREE.Mesh(ringGeo.clone(), rimMat2);
    topRing2.rotation.x = Math.PI / 2;
    topRing2.position.set(tankX2, MAX_TANK_HEIGHT, 0);
    scene.add(topRing2);
    obj.topRing2 = topRing2;
    obj.rimMat2 = rimMat2;

    const botRing2 = new THREE.Mesh(ringGeo.clone(), rimMat2.clone());
    botRing2.rotation.x = Math.PI / 2;
    botRing2.position.set(tankX2, 0, 0);
    scene.add(botRing2);
    obj.botRing2 = botRing2;

    // Water volumes
    const waterGeo = new THREE.CylinderGeometry(TANK_RADIUS * 0.95, TANK_RADIUS * 0.95, 1, 32);

    const waterMat1 = new THREE.MeshPhysicalMaterial({
      color: COLORS.tank1Water, transparent: true, opacity: 0.7,
      roughness: 0.2, metalness: 0.0, side: THREE.DoubleSide,
      depthWrite: false,
    });
    const water1 = new THREE.Mesh(waterGeo, waterMat1);
    water1.position.set(tankX1, 0.5, 0);
    water1.castShadow = true;
    water1.renderOrder = 1;
    scene.add(water1);
    obj.water1 = water1;
    obj.waterMat1 = waterMat1;

    const waterMat2 = new THREE.MeshPhysicalMaterial({
      color: COLORS.tank2Water, transparent: true, opacity: 0.7,
      roughness: 0.2, metalness: 0.0, side: THREE.DoubleSide,
      depthWrite: false,
    });
    const water2 = new THREE.Mesh(waterGeo.clone(), waterMat2);
    water2.position.set(tankX2, 0.5, 0);
    water2.castShadow = true;
    water2.renderOrder = 1;
    scene.add(water2);
    obj.water2 = water2;
    obj.waterMat2 = waterMat2;

    // Water surface glow discs
    const surfGeo = new THREE.CircleGeometry(TANK_RADIUS * 0.95, 32);
    const surfMat1 = new THREE.MeshBasicMaterial({
      color: COLORS.tank1Water, transparent: true, opacity: 0.25, side: THREE.DoubleSide,
    });
    const surface1 = new THREE.Mesh(surfGeo, surfMat1);
    surface1.rotation.x = -Math.PI / 2;
    surface1.position.set(tankX1, 1.0, 0);
    surface1.renderOrder = 5;
    scene.add(surface1);
    obj.surface1 = surface1;
    obj.surfMat1 = surfMat1;

    const surfMat2 = new THREE.MeshBasicMaterial({
      color: COLORS.tank2Water, transparent: true, opacity: 0.25, side: THREE.DoubleSide,
    });
    const surface2 = new THREE.Mesh(surfGeo.clone(), surfMat2);
    surface2.rotation.x = -Math.PI / 2;
    surface2.position.set(tankX2, 1.0, 0);
    surface2.renderOrder = 5;
    scene.add(surface2);
    obj.surface2 = surface2;
    obj.surfMat2 = surfMat2;

    // Reference level markers
    const refGeo = new THREE.TorusGeometry(TANK_RADIUS * 1.02, 0.012, 10, 48);
    const refMat = new THREE.MeshBasicMaterial({
      color: COLORS.refLine, transparent: true, opacity: 0.6,
    });
    const ref1 = new THREE.Mesh(refGeo, refMat);
    ref1.rotation.x = Math.PI / 2;
    ref1.position.set(tankX1, 1.0, 0);
    scene.add(ref1);
    obj.ref1 = ref1;

    const ref2 = new THREE.Mesh(refGeo.clone(), refMat.clone());
    ref2.rotation.x = Math.PI / 2;
    ref2.position.set(tankX2, 0.5, 0);
    scene.add(ref2);
    obj.ref2 = ref2;

    obj.tankX1 = tankX1;
    obj.tankX2 = tankX2;
  };

  // ── Pipes ─────────────────────────────────────────────────────────
  const buildPipes = (scene) => {
    const obj = objectsRef.current;
    const tankX1 = -TANK_GAP / 2;
    const tankX2 = TANK_GAP / 2;

    const pipeY = 0.15;
    const pipeMat = new THREE.MeshStandardMaterial({
      color: COLORS.pipe, emissive: COLORS.pipeEmissive, emissiveIntensity: isDark ? 0.3 : 0.05,
      roughness: isDark ? 0.2 : 0.45, metalness: isDark ? 0.8 : 0.15,
    });
    obj.pipeMat = pipeMat;

    // Horizontal connecting pipe
    const pipeLen = TANK_GAP - TANK_RADIUS * 2;
    const pipeGeo = new THREE.CylinderGeometry(0.045, 0.045, pipeLen, 20);
    const connPipe = new THREE.Mesh(pipeGeo, pipeMat);
    connPipe.rotation.z = Math.PI / 2;
    connPipe.position.set(0, pipeY, 0);
    scene.add(connPipe);

    // Pipe connection rings
    const cRingGeo = new THREE.TorusGeometry(0.06, 0.014, 12, 24);
    const cRingMat = new THREE.MeshStandardMaterial({
      color: COLORS.couplingRing, emissive: COLORS.couplingRing, emissiveIntensity: isDark ? 0.15 : 0,
      roughness: isDark ? 0.3 : 0.45, metalness: isDark ? 0.7 : 0.15,
    });
    [tankX1 + TANK_RADIUS, tankX2 - TANK_RADIUS].forEach(xPos => {
      const ring = new THREE.Mesh(cRingGeo, cRingMat);
      ring.rotation.y = Math.PI / 2;
      ring.position.set(xPos, pipeY, 0);
      scene.add(ring);
    });

    // Flow indicator spheres
    const flowSpheres = [];
    for (let i = 0; i < 5; i++) {
      const sGeo = new THREE.SphereGeometry(0.026, 12, 12);
      const sMat = new THREE.MeshBasicMaterial({
        color: COLORS.tank1Water, transparent: true, opacity: 0.6,
      });
      const sphere = new THREE.Mesh(sGeo, sMat);
      sphere.position.set(0, pipeY, 0);
      sphere.visible = false;
      scene.add(sphere);
      flowSpheres.push({ mesh: sphere, mat: sMat, phase: i / 5 });
    }
    obj.flowSpheres = flowSpheres;
    obj.pipeY = pipeY;

    // Top inflow pipes
    const inflowGeo = new THREE.CylinderGeometry(0.042, 0.042, 0.6, 20);
    const inflowMat1 = new THREE.MeshStandardMaterial({
      color: COLORS.inflow1, emissive: COLORS.inflow1, emissiveIntensity: isDark ? 0.15 : 0.03,
      roughness: isDark ? 0.3 : 0.45, metalness: isDark ? 0.6 : 0.1,
    });
    const inflow1 = new THREE.Mesh(inflowGeo, inflowMat1);
    inflow1.position.set(tankX1, MAX_TANK_HEIGHT + 0.3, 0);
    scene.add(inflow1);
    obj.inflowMat1 = inflowMat1;

    const inflowMat2 = new THREE.MeshStandardMaterial({
      color: COLORS.inflow2, emissive: COLORS.inflow2, emissiveIntensity: isDark ? 0.15 : 0.03,
      roughness: isDark ? 0.3 : 0.45, metalness: isDark ? 0.6 : 0.1,
    });
    const inflow2 = new THREE.Mesh(inflowGeo.clone(), inflowMat2);
    inflow2.position.set(tankX2, MAX_TANK_HEIGHT + 0.3, 0);
    scene.add(inflow2);
    obj.inflowMat2 = inflowMat2;

    // Drain pipe from tank 2
    const drainGeo = new THREE.CylinderGeometry(0.042, 0.042, 0.3, 20);
    const drainMat = new THREE.MeshStandardMaterial({
      color: COLORS.pipe, emissive: COLORS.pipeEmissive, emissiveIntensity: isDark ? 0.2 : 0,
      roughness: isDark ? 0.3 : 0.45, metalness: isDark ? 0.7 : 0.15,
    });
    const drain = new THREE.Mesh(drainGeo, drainMat);
    drain.position.set(tankX2, -0.15, 0);
    scene.add(drain);
  };

  // ── Droplets ──────────────────────────────────────────────────────
  const createDroplets = (scene) => {
    const obj = objectsRef.current;
    const tankX1 = -TANK_GAP / 2;
    const tankX2 = TANK_GAP / 2;

    const droplets1 = [];
    const droplets2 = [];

    const dropletGeoTemplate = new THREE.SphereGeometry(0.02, 10, 10);
    for (let i = 0; i < NUM_DROPLETS; i++) {
      const dMat1 = new THREE.MeshBasicMaterial({
        color: COLORS.droplet1, transparent: true, opacity: 0.7,
      });
      const d1 = new THREE.Mesh(dropletGeoTemplate.clone(), dMat1);
      d1.position.set(tankX1, MAX_TANK_HEIGHT, 0);
      d1.visible = false;
      scene.add(d1);
      droplets1.push({ mesh: d1, mat: dMat1, phase: i / NUM_DROPLETS, active: false });

      const dMat2 = new THREE.MeshBasicMaterial({
        color: COLORS.droplet2, transparent: true, opacity: 0.7,
      });
      const d2 = new THREE.Mesh(dropletGeoTemplate.clone(), dMat2);
      d2.position.set(tankX2, MAX_TANK_HEIGHT, 0);
      d2.visible = false;
      scene.add(d2);
      droplets2.push({ mesh: d2, mat: dMat2, phase: i / NUM_DROPLETS, active: false });
    }
    dropletGeoTemplate.dispose();

    obj.droplets1 = droplets1;
    obj.droplets2 = droplets2;
  };

  // ── Glow effects (per-frame ambient animation) ────────────────────
  const updateGlowEffects = (elapsed) => {
    const obj = objectsRef.current;

    // Surface disc ripple — gentle oscillation
    const pulse = 0.2 + Math.sin(elapsed * 3) * 0.05;
    if (obj.surfMat1) obj.surfMat1.opacity = pulse;
    if (obj.surfMat2) obj.surfMat2.opacity = pulse;

    // Surface position ripple
    if (obj.surface1) {
      obj.surface1.position.y += Math.sin(elapsed * 2) * 0.0003;
    }
    if (obj.surface2) {
      obj.surface2.position.y += Math.sin(elapsed * 2 + 1) * 0.0003;
    }

  };

  // ── Update positions (state-reactive) ─────────────────────────────
  const updatePositions = useCallback((anim, frameIdx) => {
    const obj = objectsRef.current;
    if (!obj.water1 || !obj.water2 || !anim) return;

    const idx = Math.min(frameIdx, anim.num_frames - 1);
    const h1 = Math.max(anim.h1[idx] || 0.01, 0.01);
    const h2 = Math.max(anim.h2[idx] || 0.01, 0.01);
    const q1 = anim.q1[idx] || 0;
    const q2 = anim.q2[idx] || 0;
    const h1Ref = anim.h1_ref || 1.0;
    const h2Ref = anim.h2_ref || 0.5;
    const isSystemStable = anim.is_stable;

    const tankX1 = obj.tankX1;
    const tankX2 = obj.tankX2;
    const elapsed = clockRef.current.getElapsedTime();

    // Water display — allow extending above tank for overflow visualization
    const dispH1 = Math.min(h1, MAX_TANK_HEIGHT + 0.3);
    const dispH2 = Math.min(h2, MAX_TANK_HEIGHT + 0.3);

    // Water scale and position
    obj.water1.scale.y = dispH1;
    obj.water1.position.y = dispH1 / 2;
    obj.water2.scale.y = dispH2;
    obj.water2.position.y = dispH2 / 2;

    // Surface discs follow water level
    if (obj.surface1) obj.surface1.position.y = dispH1;
    if (obj.surface2) obj.surface2.position.y = dispH2;


    // Reference rings
    if (obj.ref1) obj.ref1.position.y = Math.min(h1Ref, MAX_TANK_HEIGHT - 0.1);
    if (obj.ref2) obj.ref2.position.y = Math.min(h2Ref, MAX_TANK_HEIGHT - 0.1);

    // ── State-reactive visuals ──────────────────────────────────

    const err1 = Math.abs(h1 - h1Ref);
    const err2 = Math.abs(h2 - h2Ref);

    // Water opacity — slight increase with error
    if (obj.waterMat1) obj.waterMat1.opacity = 0.65 + Math.min(err1, 0.5) * 0.15;
    if (obj.waterMat2) obj.waterMat2.opacity = 0.65 + Math.min(err2, 0.5) * 0.15;


    // Overflow — surface turns amber
    if (obj.surfMat1) {
      if (h1 > MAX_TANK_HEIGHT) {
        obj.surfMat1.color.setHex(COLORS.overflow);
        obj.surfMat1.opacity = 0.4;
      } else {
        obj.surfMat1.color.setHex(COLORS.tank1Water);
      }
    }
    if (obj.surfMat2) {
      if (h2 > MAX_TANK_HEIGHT) {
        obj.surfMat2.color.setHex(COLORS.overflow);
        obj.surfMat2.opacity = 0.4;
      } else {
        obj.surfMat2.color.setHex(COLORS.tank2Water);
      }
    }

    // Unstable — rim rings turn red with faster pulse
    if (obj.rimMat1) {
      const baseEmissive = isDark ? 0.3 : 0.1;
      if (!isSystemStable) {
        const flash = (isDark ? 0.25 : 0.12) + Math.sin(elapsed * 2) * (isDark ? 0.1 : 0.05);
        obj.rimMat1.color.setHex(COLORS.unstableRim);
        obj.rimMat1.emissive.setHex(COLORS.unstableRim);
        obj.rimMat1.emissiveIntensity = flash;
        obj.rimMat2.color.setHex(COLORS.unstableRim);
        obj.rimMat2.emissive.setHex(COLORS.unstableRim);
        obj.rimMat2.emissiveIntensity = flash;
      } else {
        obj.rimMat1.color.setHex(COLORS.rim1);
        obj.rimMat1.emissive.setHex(COLORS.rim1);
        obj.rimMat1.emissiveIntensity = baseEmissive;
        obj.rimMat2.color.setHex(COLORS.rim2);
        obj.rimMat2.emissive.setHex(COLORS.rim2);
        obj.rimMat2.emissiveIntensity = baseEmissive;
      }
    }

    // Pump saturation — inflow pipe flash
    if (obj.inflowMat1 && obj.inflowMat2) {
      const u_max = anim.pump_capacity || 5.0;
      const q1Sat = q1 >= u_max - 0.01 || q1 <= 0.01;
      const q2Sat = q2 >= u_max - 0.01 || q2 <= 0.01;
      const satPulse = 0.2 + Math.sin(elapsed * 2 * Math.PI) * 0.15; // smooth 1Hz

      obj.inflowMat1.emissiveIntensity = q1Sat ? satPulse : 0.15;
      obj.inflowMat2.emissiveIntensity = q2Sat ? satPulse : 0.15;
    }

    // Near-empty — dim water
    if (h1 < 0.05 && obj.waterMat1) obj.waterMat1.opacity = 0.08;
    if (h2 < 0.05 && obj.waterMat2) obj.waterMat2.opacity = 0.08;

    // Connecting pipe glow — amber when unstable
    if (obj.pipeMat) {
      if (!isSystemStable) {
        obj.pipeMat.emissive.setHex(COLORS.overflow);
        obj.pipeMat.emissiveIntensity = isDark ? 0.4 : 0.15;
      } else {
        obj.pipeMat.emissive.setHex(COLORS.pipeEmissive);
        obj.pipeMat.emissiveIntensity = isDark ? 0.3 : 0.05;
      }
    }

    // ── Flow spheres in connecting pipe ─────────────────────────
    if (obj.flowSpheres) {
      const flowRate = Math.max(0, q1 * 0.3);
      obj.flowSpheres.forEach((fs) => {
        if (flowRate > 0.05) {
          fs.mesh.visible = true;
          const t = ((elapsed * flowRate * 2 + fs.phase) % 1);
          const x = lerp(tankX1 + TANK_RADIUS, tankX2 - TANK_RADIUS, t);
          fs.mesh.position.x = x;
          fs.mat.opacity = 0.4 + (1 - Math.abs(t - 0.5) * 2) * 0.4;
        } else {
          fs.mesh.visible = false;
        }
      });
    }

    // ── Inflow droplets ─────────────────────────────────────────
    if (obj.droplets1) {
      const rate1 = Math.min(Math.max(0, q1), 3.0);
      obj.droplets1.forEach((d) => {
        if (rate1 > 0.1) {
          d.mesh.visible = true;
          const t = ((elapsed * rate1 * 1.5 + d.phase) % 1);
          const y = lerp(MAX_TANK_HEIGHT, dispH1 + 0.05, t);
          const spread = 0.05 * Math.sin(d.phase * Math.PI * 6 + elapsed * 3);
          d.mesh.position.set(tankX1 + spread, y, spread * 0.7);
          d.mat.opacity = 0.6 * (1 - t * 0.5);
        } else {
          d.mesh.visible = false;
        }
      });
    }

    if (obj.droplets2) {
      const rate2 = Math.min(Math.max(0, q2), 3.0);
      obj.droplets2.forEach((d) => {
        if (rate2 > 0.1) {
          d.mesh.visible = true;
          const t = ((elapsed * rate2 * 1.5 + d.phase) % 1);
          const y = lerp(MAX_TANK_HEIGHT, dispH2 + 0.05, t);
          const spread = 0.05 * Math.sin(d.phase * Math.PI * 6 + elapsed * 3);
          d.mesh.position.set(tankX2 + spread, y, spread * 0.7);
          d.mat.opacity = 0.6 * (1 - t * 0.5);
        } else {
          d.mesh.visible = false;
        }
      });
    }
  }, [COLORS, isDark]);

  // ── Lifecycle ─────────────────────────────────────────────────────
  useEffect(() => {
    const cleanup = initScene();
    return cleanup;
  }, [initScene]);

  useEffect(() => {
    animationRef.current = animation;
    frameRef.current = 0;
    lastFrameTimeRef.current = performance.now();
    setCurrentTime(0);
    setIsPlaying(true);
  }, [animation]);

  const togglePlay = () => setIsPlaying(p => !p);
  const restart = () => {
    frameRef.current = 0;
    lastFrameTimeRef.current = performance.now();
    setCurrentTime(0);
  };
  const cycleSpeed = () => {
    setSpeed(s => {
      const i = SPEED_OPTIONS.indexOf(s);
      return SPEED_OPTIONS[(i + 1) % SPEED_OPTIONS.length];
    });
  };

  return (
    <div className="ct3d-animation-panel">
      <div ref={containerRef} className="ct3d-canvas-3d" role="img" aria-label="3D coupled tanks visualization">
        <div className="ct3d-3d-hint">
          Drag to rotate &middot; Scroll to zoom
        </div>
      </div>
      <div className="ct3d-animation-controls">
        <button className="ct3d-ctrl-btn" onClick={togglePlay} aria-label={isPlaying ? 'Pause animation' : 'Play animation'} title={isPlaying ? 'Pause' : 'Play'}>
          {isPlaying ? '\u23F8' : '\u25B6'}
        </button>
        <button className="ct3d-ctrl-btn" onClick={restart} aria-label="Restart animation" title="Restart">
          {'\u21BA'}
        </button>
        <button className="ct3d-ctrl-btn ct3d-speed-btn" onClick={cycleSpeed} aria-label={`Playback speed: ${speed}x`} title={`Speed: ${speed}x`}>
          {speed}&times;
        </button>
        <span className="ct3d-time-label">
          {currentTime.toFixed(2)} / {animation?.t?.[animation.num_frames - 1]?.toFixed(1) ?? '?'} s
        </span>
        <span className={`ct3d-stability-badge ${isStable ? 'stable' : 'unstable'}`}>
          {isStable ? 'STABLE' : 'UNSTABLE'}
        </span>
      </div>
    </div>
  );
}

export default CoupledTanks3D;
