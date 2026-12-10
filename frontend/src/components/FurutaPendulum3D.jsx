/**
 * FurutaPendulum3D Component - Ultra-Smooth Professional 3D Visualization
 *
 * Premium Three.js visualization featuring:
 * - Buttery smooth frame interpolation (60fps regardless of data rate)
 * - Motion trail effects with fading ghost spheres
 * - Premium PBR materials with environment reflections
 * - Dynamic glow and pulsing effects
 * - Smooth orbit controls with damping
 * - Professional lighting and shadows
 */

import React, { useRef, useEffect, useCallback, useState, useMemo } from 'react';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass';

// Smooth interpolation utilities
const lerp = (a, b, t) => a + (b - a) * t;
const lerpAngle = (a, b, t) => {
  let diff = b - a;
  while (diff > Math.PI) diff -= Math.PI * 2;
  while (diff < -Math.PI) diff += Math.PI * 2;
  return a + diff * t;
};
const smoothstep = (t) => t * t * (3 - 2 * t);
const easeOutQuart = (t) => 1 - Math.pow(1 - t, 4);

/**
 * Furuta Pendulum 3D Visualization with Ultra-Smooth Animation
 */
function FurutaPendulum3D({ visualization3D, isStable, onFrameChange }) {
  const containerRef = useRef(null);
  const rendererRef = useRef(null);
  const composerRef = useRef(null);
  const sceneRef = useRef(null);
  const cameraRef = useRef(null);
  const controlsRef = useRef(null);
  const clockRef = useRef(new THREE.Clock());
  const objectsRef = useRef({});
  const animationStateRef = useRef({
    currentPhi: 0,
    currentTheta: 0,
    targetPhi: 0,
    targetTheta: 0,
    velocity: { phi: 0, theta: 0 },
  });
  const trailRef = useRef([]);
  const glowPulseRef = useRef(0);
  const physicsStateRef = useRef({
    currentSpeed: 0,
    currentEnergy: 0,
    normalizedEnergy: 0,
    maxSpeed: 1,
    maxEnergy: 1,
  });

  // Animation state
  const [isPlaying, setIsPlaying] = useState(false);
  const [currentFrame, setCurrentFrame] = useState(0);
  const [animationSpeed, setAnimationSpeed] = useState(1.0);
  const [totalFrames, setTotalFrames] = useState(0);
  const frameRef = useRef(0);
  const lastFrameTimeRef = useRef(0);

  // Color palette - refined, non-neon
  const COLORS = useMemo(() => ({
    // Primary elements
    arm: 0xdc6a2a,           // Tangerine (textbook accent)
    armEmissive: 0x000000,
    pendulum: 0x1d3f6e,      // Navy (textbook accent-2)
    pendulumEmissive: 0x000000,
    pivot: 0x0e1626,         // Ink
    pivotMetal: 0x3a4252,    // Ink-2 (base plate)

    // Mass - dynamic (energy reactive)
    mass: 0xb5810f,          // Golden ochre
    massEmissive: 0x000000,
    massGlow: 0xcf9e3a,
    massHighEnergy: 0xb8372f, // Brick when high energy
    massLowEnergy: 0x2f7a4b, // Forest when stabilized

    // Environment - printed page
    ground: 0xebe5d2,        // Paper-2
    groundAccent: 0xddd5b8,  // Paper-3
    gridMain: 0x9aa0ad,      // Ink-4 grid
    gridSecondary: 0xc8ccd6, // Rule

    // Trail effects - gradient
    trailStart: 0x1d3f6e,    // Navy (newest)
    trailMid: 0x6d4a9c,      // Plum (middle)
    trailEnd: 0xdc6a2a,      // Tangerine (oldest)

    // Status
    stable: 0x2f7a4b,        // Forest
    unstable: 0xb8372f,      // Brick

    // Accent colors for physics viz
    velocityArrow: 0xb5810f, // Ochre velocity
    forceArrow: 0xb8372f,    // Brick force
    energyHigh: 0xb8372f,    // Brick high energy
    energyLow: 0x2f7a4b,     // Forest low energy

    // Background - the page itself
    background: 0xf4f0e3,    // Paper
  }), []);

  // Enhanced motion trail configuration
  const TRAIL_LENGTH = 20;
  const TRAIL_OPACITY_START = 0.85;
  const TRAIL_SIZE_START = 0.018;

  // Initialize Three.js scene with premium setup
  const initScene = useCallback(() => {
    if (!containerRef.current) return;

    const width = containerRef.current.clientWidth;
    const height = containerRef.current.clientHeight;

    // Scene with fog for depth
    const scene = new THREE.Scene();
    scene.background = new THREE.Color(COLORS.ground);
    scene.fog = new THREE.Fog(COLORS.ground, 3, 8);
    sceneRef.current = scene;

    // Camera with cinematic FOV
    const camera = new THREE.PerspectiveCamera(35, width / height, 0.01, 100);
    camera.position.set(0.85, 0.55, 0.85);
    camera.lookAt(0, 0.15, 0);
    cameraRef.current = camera;

    // High-quality renderer
    const renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
    renderer.setSize(width, height);
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.shadowMap.enabled = true;
    renderer.shadowMap.type = THREE.PCFSoftShadowMap;
    renderer.toneMapping = THREE.NoToneMapping;  // printed palette: colours as specified (ACES washed paper and inks out)
    renderer.toneMappingExposure = 1.0;
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    containerRef.current.appendChild(renderer.domElement);
    rendererRef.current = renderer;

    // Post-processing: bloom
    const composer = new EffectComposer(renderer);
    composer.addPass(new RenderPass(scene, camera));
    const bloomPass = new UnrealBloomPass(
      new THREE.Vector2(width, height), 0.2, 0.3, 0.85
    );
    composer.addPass(bloomPass);
    composer.addPass(new OutputPass());
    composerRef.current = composer;

    // Smooth orbit controls
    const controls = new OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;
    controls.dampingFactor = 0.08;
    controls.rotateSpeed = 0.5;
    controls.zoomSpeed = 0.8;
    controls.minDistance = 0.35;
    controls.maxDistance = 2.0;
    controls.maxPolarAngle = Math.PI / 2 + 0.15;
    controls.target.set(0, 0.12, 0);
    controls.update();
    controlsRef.current = controls;

    // Setup scene elements
    setupPremiumLighting(scene);
    setupEnvironment(scene);
    buildPremiumPendulum(scene);
    createMotionTrail(scene);
    addAxisIndicators(scene);

    // Start render loop
    clockRef.current.start();
    const renderLoop = () => {
      const delta = clockRef.current.getDelta();
      const elapsed = clockRef.current.getElapsedTime();

      // Update controls smoothly
      controls.update();

      // Animate glow effects
      updateGlowEffects(elapsed);

      // Smooth position interpolation
      updateSmoothPositions(delta);

      // Update motion trail
      updateMotionTrail();

      composer.render();
      requestAnimationFrame(renderLoop);
    };
    renderLoop();
  }, [COLORS]);

  // Clean studio lighting
  const setupPremiumLighting = (scene) => {
    scene.add(new THREE.AmbientLight(0xffffff, 0.35));
    scene.add(new THREE.HemisphereLight(0xfffaf0, 0xddd5b8, 0.35));

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.0);
    keyLight.position.set(3, 6, 4);
    keyLight.castShadow = true;
    keyLight.shadow.mapSize.width = 2048;
    keyLight.shadow.mapSize.height = 2048;
    keyLight.shadow.camera.near = 0.1;
    keyLight.shadow.camera.far = 20;
    keyLight.shadow.camera.left = -1.5;
    keyLight.shadow.camera.right = 1.5;
    keyLight.shadow.camera.top = 1.5;
    keyLight.shadow.camera.bottom = -1.5;
    keyLight.shadow.bias = -0.0003;
    keyLight.shadow.radius = 3;
    scene.add(keyLight);

    const fill = new THREE.DirectionalLight(0xfff5e6, 0.3);
    fill.position.set(-4, 2, 2);
    scene.add(fill);
  };

  // Enhanced environment
  const setupEnvironment = (scene) => {
    // One continuous sheet: the ground is unlit and exactly the background
    // colour, so there is no horizon or "sky"; a transparent shadow catcher
    // on top keeps the contact shadows.
    const groundGeometry = new THREE.CircleGeometry(40, 64);
    const groundMaterial = new THREE.MeshBasicMaterial({ color: COLORS.ground });
    const ground = new THREE.Mesh(groundGeometry, groundMaterial);
    ground.rotation.x = -Math.PI / 2;
    ground.position.y = -0.002;
    scene.add(ground);

    const shadowCatcher = new THREE.Mesh(
      new THREE.CircleGeometry(1.8, 64),
      new THREE.ShadowMaterial({ opacity: 0.16 })
    );
    shadowCatcher.rotation.x = -Math.PI / 2;
    shadowCatcher.position.y = -0.001;
    shadowCatcher.receiveShadow = true;
    scene.add(shadowCatcher);

    // Inner highlight circle
    const highlightGeometry = new THREE.RingGeometry(0, 0.5, 64);
    const highlightMaterial = new THREE.MeshBasicMaterial({
      color: COLORS.groundAccent,
      transparent: true,
      opacity: 0.35,
    });
    const highlight = new THREE.Mesh(highlightGeometry, highlightMaterial);
    highlight.rotation.x = -Math.PI / 2;
    highlight.position.y = 0.001;
    scene.add(highlight);

    // Radial grid lines
    const gridGroup = new THREE.Group();
    for (let i = 0; i < 16; i++) {
      const angle = (i / 16) * Math.PI * 2;
      const isMain = i % 4 === 0;
      const points = [
        new THREE.Vector3(0.04, 0.003, 0),
        new THREE.Vector3(0.48, 0.003, 0),
      ];
      const geometry = new THREE.BufferGeometry().setFromPoints(points);
      const material = new THREE.LineBasicMaterial({
        color: isMain ? COLORS.gridMain : COLORS.gridSecondary,
        transparent: true,
        opacity: isMain ? 0.45 : 0.2,
      });
      const line = new THREE.Line(geometry, material);
      line.rotation.y = angle;
      gridGroup.add(line);
    }

    // Concentric circles
    [0.12, 0.24, 0.36, 0.48].forEach((r, i) => {
      const isAccent = i === 2;
      const segments = 64;
      const points = [];
      for (let j = 0; j <= segments; j++) {
        const theta = (j / segments) * Math.PI * 2;
        points.push(new THREE.Vector3(Math.cos(theta) * r, 0.003, Math.sin(theta) * r));
      }
      const geometry = new THREE.BufferGeometry().setFromPoints(points);
      const material = new THREE.LineBasicMaterial({
        color: isAccent ? COLORS.gridMain : COLORS.gridSecondary,
        transparent: true,
        opacity: isAccent ? 0.55 : 0.25,
      });
      gridGroup.add(new THREE.Line(geometry, material));
    });
    scene.add(gridGroup);

    // Outer glow ring
    const glowRingGeometry = new THREE.RingGeometry(0.52, 0.56, 64);
    const glowRingMaterial = new THREE.MeshBasicMaterial({
      color: COLORS.gridMain,
      transparent: true,
      opacity: 0.12,
      side: THREE.DoubleSide,
    });
    const outerGlow = new THREE.Mesh(glowRingGeometry, glowRingMaterial);
    outerGlow.rotation.x = -Math.PI / 2;
    outerGlow.position.y = 0.002;
    objectsRef.current.outerGlowRing = outerGlow;
    scene.add(outerGlow);
  };

  // Premium pendulum with ultra-vibrant materials
  const buildPremiumPendulum = (scene) => {
    // Base plate - metallic with cyan edge glow
    const basePlateGeometry = new THREE.CylinderGeometry(0.066, 0.072, 0.016, 40);
    const basePlateMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.pivotMetal,
      roughness: 0.55,
      metalness: 0.1,
    });
    const basePlate = new THREE.Mesh(basePlateGeometry, basePlateMaterial);
    basePlate.position.y = 0.007;
    basePlate.castShadow = true;
    basePlate.receiveShadow = true;
    scene.add(basePlate);

    // Base glow ring
    const baseRingGeometry = new THREE.TorusGeometry(0.069, 0.005, 16, 56);
    const baseRingMaterial = new THREE.MeshBasicMaterial({
      color: COLORS.gridMain,
      transparent: true,
      opacity: 0.5,
    });
    const baseRing = new THREE.Mesh(baseRingGeometry, baseRingMaterial);
    baseRing.rotation.x = -Math.PI / 2;
    baseRing.position.y = 0.014;
    objectsRef.current.baseRing = baseRing;
    scene.add(baseRing);

    // Motor housing
    const motorGeometry = new THREE.CylinderGeometry(0.042, 0.047, 0.032, 32);
    const motorMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.pivot,
      roughness: 0.5,
      metalness: 0.15,
    });
    const motor = new THREE.Mesh(motorGeometry, motorMaterial);
    motor.position.y = 0.03;
    motor.castShadow = true;
    scene.add(motor);

    // Shaft with chrome finish
    const shaftGeometry = new THREE.CylinderGeometry(0.013, 0.013, 0.022, 20);
    const shaftMaterial = new THREE.MeshStandardMaterial({
      color: 0x9aa0ad,
      roughness: 0.35,
      metalness: 0.3,
    });
    const shaft = new THREE.Mesh(shaftGeometry, shaftMaterial);
    shaft.position.y = 0.057;
    shaft.castShadow = true;
    scene.add(shaft);

    // Arm group (rotates around Y)
    const armGroup = new THREE.Group();
    armGroup.position.y = 0.068;
    objectsRef.current.armGroup = armGroup;
    scene.add(armGroup);

    // Arm hub with intense magenta glow
    const hubGeometry = new THREE.CylinderGeometry(0.026, 0.026, 0.018, 28);
    const hubMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.arm,
      roughness: 0.45,
      metalness: 0.08,
      emissive: COLORS.armEmissive,
      emissiveIntensity: 0.15,
    });
    const hub = new THREE.Mesh(hubGeometry, hubMaterial);
    hub.castShadow = true;
    objectsRef.current.hub = hub;
    armGroup.add(hub);

    // Arm rod - hot magenta with glow
    const armLength = 0.2;
    const armGeometry = new THREE.CylinderGeometry(0.013, 0.015, armLength, 20);
    const armMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.arm,
      roughness: 0.45,
      metalness: 0.08,
    });
    const arm = new THREE.Mesh(armGeometry, armMaterial);
    arm.rotation.z = Math.PI / 2;
    arm.position.x = armLength / 2;
    arm.castShadow = true;
    objectsRef.current.arm = arm;
    objectsRef.current.armMaterial = armMaterial;
    armGroup.add(arm);

    // Joint sphere - bright white
    const jointGeometry = new THREE.SphereGeometry(0.021, 28, 28);
    const jointMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.pivot,
      roughness: 0.4,
      metalness: 0.2,
    });
    const joint = new THREE.Mesh(jointGeometry, jointMaterial);
    joint.position.set(armLength, 0, 0);
    joint.castShadow = true;
    objectsRef.current.joint = joint;
    armGroup.add(joint);

    // Decorative joint ring - cyan glow
    const jointRingGeometry = new THREE.TorusGeometry(0.027, 0.004, 12, 32);
    const jointRingMaterial = new THREE.MeshBasicMaterial({
      color: COLORS.gridMain,
      transparent: true,
      opacity: 0.5,
    });
    const jointRing = new THREE.Mesh(jointRingGeometry, jointRingMaterial);
    jointRing.position.set(armLength, 0, 0);
    jointRing.rotation.x = Math.PI / 2;
    objectsRef.current.jointRing = jointRing;
    armGroup.add(jointRing);

    // Pendulum group (swings around local X after arm rotation)
    const pendulumGroup = new THREE.Group();
    pendulumGroup.position.set(armLength, 0, 0);
    objectsRef.current.pendulumGroup = pendulumGroup;
    armGroup.add(pendulumGroup);

    // Pendulum rod - electric cyan
    const pendulumLength = 0.3;
    const pendulumGeometry = new THREE.CylinderGeometry(0.010, 0.012, pendulumLength, 20);
    const pendulumMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.pendulum,
      roughness: 0.45,
      metalness: 0.08,
    });
    const pendulum = new THREE.Mesh(pendulumGeometry, pendulumMaterial);
    pendulum.position.y = pendulumLength / 2;
    pendulum.castShadow = true;
    objectsRef.current.pendulum = pendulum;
    objectsRef.current.pendulumMaterial = pendulumMaterial;
    pendulumGroup.add(pendulum);

    // Mass bob - ENERGY REACTIVE (changes color with speed/energy)
    const massGeometry = new THREE.SphereGeometry(0.038, 40, 40);
    const massMaterial = new THREE.MeshStandardMaterial({
      color: COLORS.mass,
      roughness: 0.45,
      metalness: 0.05,
      emissive: COLORS.massEmissive,
      emissiveIntensity: 0.2,
    });
    const mass = new THREE.Mesh(massGeometry, massMaterial);
    mass.position.y = pendulumLength;
    mass.castShadow = true;
    objectsRef.current.mass = mass;
    objectsRef.current.massMaterial = massMaterial;
    pendulumGroup.add(mass);

    // Status ring (inner)
    const statusRingGeometry = new THREE.TorusGeometry(0.05, 0.005, 16, 56);
    const statusRingMaterial = new THREE.MeshBasicMaterial({
      color: isStable ? COLORS.stable : COLORS.unstable,
      transparent: true,
      opacity: 0.6,
    });
    const statusRing = new THREE.Mesh(statusRingGeometry, statusRingMaterial);
    statusRing.position.y = pendulumLength;
    statusRing.rotation.x = Math.PI / 2;
    objectsRef.current.statusRing = statusRing;
    pendulumGroup.add(statusRing);

    // Outer pulsing ring
    const outerStatusGeometry = new THREE.TorusGeometry(0.064, 0.0025, 12, 56);
    const outerStatusMaterial = new THREE.MeshBasicMaterial({
      color: isStable ? COLORS.stable : COLORS.unstable,
      transparent: true,
      opacity: 0.25,
    });
    const outerStatusRing = new THREE.Mesh(outerStatusGeometry, outerStatusMaterial);
    outerStatusRing.position.y = pendulumLength;
    outerStatusRing.rotation.x = Math.PI / 2;
    objectsRef.current.outerStatusRing = outerStatusRing;
    pendulumGroup.add(outerStatusRing);

    // Trajectory line (full path, dimmed)
    const trajectoryMaterial = new THREE.LineBasicMaterial({
      color: COLORS.trailStart,
      transparent: true,
      opacity: 0.15,
    });
    const trajectoryGeometry = new THREE.BufferGeometry();
    const trajectoryLine = new THREE.Line(trajectoryGeometry, trajectoryMaterial);
    objectsRef.current.trajectoryLine = trajectoryLine;
    scene.add(trajectoryLine);

    // Played trajectory (bright, follows playback)
    const playedMaterial = new THREE.LineBasicMaterial({
      color: COLORS.trailStart,
      transparent: true,
      opacity: 0.85,
      linewidth: 2,
    });
    const playedGeometry = new THREE.BufferGeometry();
    const playedLine = new THREE.Line(playedGeometry, playedMaterial);
    objectsRef.current.playedLine = playedLine;
    scene.add(playedLine);
  };

  // Create motion trail spheres with rainbow gradient
  const createMotionTrail = (scene) => {
    const trailGroup = new THREE.Group();
    trailRef.current = [];

    for (let i = 0; i < TRAIL_LENGTH; i++) {
      const t = i / TRAIL_LENGTH;
      const size = TRAIL_SIZE_START * (1 - t * 0.5);
      const opacity = TRAIL_OPACITY_START * Math.pow(1 - t, 0.7);

      // Rainbow gradient: cyan -> magenta -> orange
      const color = new THREE.Color();
      if (t < 0.5) {
        // Cyan to Magenta
        color.setHex(COLORS.trailStart);
        color.lerp(new THREE.Color(COLORS.trailMid), t * 2);
      } else {
        // Magenta to Orange
        color.setHex(COLORS.trailMid);
        color.lerp(new THREE.Color(COLORS.trailEnd), (t - 0.5) * 2);
      }

      const geometry = new THREE.SphereGeometry(size, 16, 16);
      const material = new THREE.MeshBasicMaterial({
        color: color,
        transparent: true,
        opacity: opacity,
      });
      const sphere = new THREE.Mesh(geometry, material);
      sphere.visible = false;
      trailGroup.add(sphere);
      trailRef.current.push({
        mesh: sphere,
        position: new THREE.Vector3(0, 0, 0),
        active: false,
        baseOpacity: opacity,
      });
    }

    objectsRef.current.trailGroup = trailGroup;
    scene.add(trailGroup);
  };

  // Update motion trail positions with speed-reactive opacity
  const updateMotionTrail = () => {
    if (!objectsRef.current.mass || !trailRef.current.length) return;

    // Get current mass world position
    const massWorldPos = new THREE.Vector3();
    objectsRef.current.mass.getWorldPosition(massWorldPos);

    // Get speed ratio for opacity boost
    const physics = physicsStateRef.current;
    const speedRatio = physics.maxSpeed > 0 ? physics.currentSpeed / physics.maxSpeed : 0;
    const opacityBoost = 0.6 + speedRatio * 0.4; // More visible when fast

    // Shift trail positions
    for (let i = TRAIL_LENGTH - 1; i > 0; i--) {
      trailRef.current[i].position.copy(trailRef.current[i - 1].position);
      trailRef.current[i].active = trailRef.current[i - 1].active;
    }

    // Add new position at front
    trailRef.current[0].position.copy(massWorldPos);
    trailRef.current[0].active = true;

    // Update mesh positions, visibility, and opacity
    trailRef.current.forEach((trail, i) => {
      trail.mesh.visible = trail.active && i > 0;
      if (trail.active) {
        trail.mesh.position.copy(trail.position);
        // Boost opacity based on speed
        trail.mesh.material.opacity = trail.baseOpacity * opacityBoost;
      }
    });
  };

  // Subtle glow effects with physics-reactive behavior
  const updateGlowEffects = (elapsed) => {
    glowPulseRef.current = elapsed;
    const physics = physicsStateRef.current;
    const speedRatio = physics.maxSpeed > 0 ? physics.currentSpeed / physics.maxSpeed : 0;

    // Pulse the outer status ring - subtle
    if (objectsRef.current.outerStatusRing) {
      const pulseSpeed = 3 + speedRatio * 2;
      const pulse = 0.15 + Math.sin(elapsed * pulseSpeed) * 0.05;
      objectsRef.current.outerStatusRing.material.opacity = pulse;
      const scale = 1 + Math.sin(elapsed * 2.5) * 0.05;
      objectsRef.current.outerStatusRing.scale.setScalar(scale);
    }

    // Dynamic mass color based on energy/speed
    if (objectsRef.current.massMaterial) {
      const massColor = new THREE.Color(COLORS.mass);
      if (speedRatio > 0.5) {
        massColor.lerp(new THREE.Color(COLORS.massHighEnergy), (speedRatio - 0.5) * 2);
      } else if (isStable && speedRatio < 0.2) {
        massColor.lerp(new THREE.Color(COLORS.massLowEnergy), (0.2 - speedRatio) * 5 * 0.5);
      }
      objectsRef.current.massMaterial.color.copy(massColor);
      objectsRef.current.massMaterial.emissiveIntensity = 0.15 + Math.sin(elapsed * 3) * 0.05;
    }

    // Base ring - subtle pulse
    if (objectsRef.current.baseRing) {
      const ringPulse = 0.35 + Math.sin(elapsed * 3) * 0.05;
      objectsRef.current.baseRing.material.opacity = ringPulse;
    }

    // Joint ring - subtle pulse
    if (objectsRef.current.jointRing) {
      const jRingPulse = 0.4 + Math.sin(elapsed * 4) * 0.05;
      objectsRef.current.jointRing.material.opacity = jRingPulse;
    }
  };

  // Smooth position interpolation for buttery animation
  const updateSmoothPositions = (delta) => {
    const state = animationStateRef.current;
    const smoothFactor = 1 - Math.pow(0.001, delta); // Framerate-independent smoothing

    // Smoothly interpolate arm rotation
    state.currentPhi = lerpAngle(state.currentPhi, state.targetPhi, smoothFactor);

    // Smoothly interpolate pendulum angle
    state.currentTheta = lerp(state.currentTheta, state.targetTheta, smoothFactor);

    // Apply smoothed rotations
    if (objectsRef.current.armGroup) {
      objectsRef.current.armGroup.rotation.y = state.currentPhi;
    }
    if (objectsRef.current.pendulumGroup) {
      objectsRef.current.pendulumGroup.rotation.x = state.currentTheta;
    }
  };

  // Axis indicators
  const addAxisIndicators = (scene) => {
    const axisLength = 0.08;
    const axisGroup = new THREE.Group();
    axisGroup.position.set(0.45, 0.01, -0.45);

    const createAxis = (dir, color) => {
      const points = [new THREE.Vector3(0, 0, 0), dir.clone().multiplyScalar(axisLength)];
      const geometry = new THREE.BufferGeometry().setFromPoints(points);
      const material = new THREE.LineBasicMaterial({ color, transparent: true, opacity: 0.7 });
      return new THREE.Line(geometry, material);
    };

    axisGroup.add(createAxis(new THREE.Vector3(1, 0, 0), 0xf87171));
    axisGroup.add(createAxis(new THREE.Vector3(0, 1, 0), 0x4ade80));
    axisGroup.add(createAxis(new THREE.Vector3(0, 0, 1), 0x60a5fa));

    scene.add(axisGroup);
  };

  // Update target positions from trajectory data
  const updateTargetPositions = useCallback((viz3D, frameIndex) => {
    if (!viz3D?.arm_trajectory || !viz3D?.pendulum_trajectory) return;

    const { arm_trajectory, pendulum_trajectory, arm_length, pendulum_length,
            velocities, energies, max_speed, max_energy, min_energy } = viz3D;

    const trajectoryLength = arm_trajectory.length;
    if (trajectoryLength === 0) return;

    // Clamp frame index to valid range
    const safeFrameIndex = Math.max(0, Math.min(frameIndex, trajectoryLength - 1));

    // Update physics state from trajectory data with bounds checking
    const floorFrameForPhysics = Math.floor(safeFrameIndex);
    const safePhysicsIndex = Math.min(floorFrameForPhysics, trajectoryLength - 1);

    if (velocities && velocities.length > safePhysicsIndex && velocities[safePhysicsIndex]) {
      const vel = velocities[safePhysicsIndex];
      physicsStateRef.current.currentSpeed = vel[3] || 0; // speed is index 3
      physicsStateRef.current.maxSpeed = max_speed || 1;
    }
    if (energies && energies.length > safePhysicsIndex && energies[safePhysicsIndex] !== undefined) {
      physicsStateRef.current.currentEnergy = energies[safePhysicsIndex];
      physicsStateRef.current.maxEnergy = max_energy || 1;
      const range = (max_energy || 1) - (min_energy || 0);
      physicsStateRef.current.normalizedEnergy = range > 0
        ? (energies[safePhysicsIndex] - (min_energy || 0)) / range
        : 0;
    }

    // Interpolate between frames for ultra-smooth animation
    const floorFrame = Math.max(0, Math.min(Math.floor(safeFrameIndex), trajectoryLength - 1));
    const ceilFrame = Math.min(floorFrame + 1, trajectoryLength - 1);
    const t = safeFrameIndex - floorFrame;

    const armPosFloor = arm_trajectory[floorFrame];
    const armPosCeil = arm_trajectory[ceilFrame];
    const pendPosFloor = pendulum_trajectory[floorFrame];
    const pendPosCeil = pendulum_trajectory[ceilFrame];

    if (!armPosFloor || !pendPosFloor) return;

    // Interpolate arm position
    const armX = lerp(armPosFloor[0], armPosCeil?.[0] ?? armPosFloor[0], t);
    const armY = lerp(armPosFloor[1], armPosCeil?.[1] ?? armPosFloor[1], t);

    // Interpolate pendulum position
    const pendX = lerp(pendPosFloor[0], pendPosCeil?.[0] ?? pendPosFloor[0], t);
    const pendY = lerp(pendPosFloor[1], pendPosCeil?.[1] ?? pendPosFloor[1], t);
    const pendZ = lerp(pendPosFloor[2], pendPosCeil?.[2] ?? pendPosFloor[2], t);

    // Calculate target angles
    const phi = Math.atan2(armY, armX);
    const dx = pendX - armX;
    const dy = pendY - armY;
    const horizontalDist = Math.sqrt(dx * dx + dy * dy);
    const theta = Math.atan2(horizontalDist, pendZ);

    // Determine swing direction
    const perpX = -Math.sin(phi);
    const perpY = Math.cos(phi);
    const dotProduct = dx * perpX + dy * perpY;

    // Set target values for smooth interpolation
    animationStateRef.current.targetPhi = phi;
    animationStateRef.current.targetTheta = dotProduct >= 0 ? theta : -theta;

    // Update geometry scales
    if (arm_length && objectsRef.current.arm) {
      const armScale = arm_length / 0.2;
      objectsRef.current.arm.scale.y = armScale;
      objectsRef.current.arm.position.x = arm_length / 2;
      if (objectsRef.current.joint) {
        objectsRef.current.joint.position.x = arm_length;
      }
      if (objectsRef.current.jointRing) {
        objectsRef.current.jointRing.position.x = arm_length;
      }
      objectsRef.current.pendulumGroup.position.x = arm_length;
    }

    if (pendulum_length && objectsRef.current.pendulum) {
      const pendScale = pendulum_length / 0.3;
      objectsRef.current.pendulum.scale.y = pendScale;
      objectsRef.current.pendulum.position.y = pendulum_length / 2;
      objectsRef.current.mass.position.y = pendulum_length;
      objectsRef.current.statusRing.position.y = pendulum_length;
      objectsRef.current.outerStatusRing.position.y = pendulum_length;
    }

    // Update trajectory visualizations with error handling
    try {
      if (pendulum_trajectory.length > 1 && objectsRef.current.trajectoryLine) {
        const fullPoints = pendulum_trajectory
          .filter(pos => pos && pos.length >= 3)
          .map(pos => new THREE.Vector3(pos[0], pos[2], pos[1]));
        if (fullPoints.length > 0) {
          objectsRef.current.trajectoryLine.geometry.dispose();
          objectsRef.current.trajectoryLine.geometry = new THREE.BufferGeometry().setFromPoints(fullPoints);
        }
      }

      if (pendulum_trajectory.length > 1 && floorFrame > 0 && objectsRef.current.playedLine) {
        const endIndex = Math.min(floorFrame + 1, pendulum_trajectory.length);
        const playedPoints = pendulum_trajectory.slice(0, endIndex)
          .filter(pos => pos && pos.length >= 3)
          .map(pos => new THREE.Vector3(pos[0], pos[2], pos[1]));
        if (playedPoints.length > 0) {
          objectsRef.current.playedLine.geometry.dispose();
          objectsRef.current.playedLine.geometry = new THREE.BufferGeometry().setFromPoints(playedPoints);
        }
      }
    } catch (e) {
      // Silently handle geometry update errors during rapid data changes
      console.debug('Trajectory update skipped:', e.message);
    }

    // Update status ring colors
    const statusColor = isStable ? COLORS.stable : COLORS.unstable;
    if (objectsRef.current.statusRing) {
      objectsRef.current.statusRing.material.color.setHex(statusColor);
    }
    if (objectsRef.current.outerStatusRing) {
      objectsRef.current.outerStatusRing.material.color.setHex(statusColor);
    }
  }, [isStable, COLORS]);

  // Animation loop with smooth frame advancement
  useEffect(() => {
    if (!isPlaying || totalFrames === 0) return;

    let animationId;
    let isRunning = true;

    const animate = (timestamp) => {
      if (!isRunning) return;

      if (!lastFrameTimeRef.current) lastFrameTimeRef.current = timestamp;

      const deltaTime = Math.min(timestamp - lastFrameTimeRef.current, 100); // Cap delta to prevent jumps
      lastFrameTimeRef.current = timestamp;

      // Smooth frame advancement (real-time playback)
      const frameAdvance = (deltaTime / 1000) * 50 * animationSpeed; // 50 fps source data

      frameRef.current += frameAdvance;

      // Clamp and loop with current totalFrames value
      const currentTotalFrames = totalFrames;
      if (currentTotalFrames > 0) {
        if (frameRef.current >= currentTotalFrames) {
          frameRef.current = 0; // Loop
        }
        if (frameRef.current < 0) {
          frameRef.current = 0;
        }
      }

      setCurrentFrame(Math.max(0, frameRef.current));
      animationId = requestAnimationFrame(animate);
    };

    animationId = requestAnimationFrame(animate);

    return () => {
      isRunning = false;
      if (animationId) cancelAnimationFrame(animationId);
    };
  }, [isPlaying, totalFrames, animationSpeed]);

  // Update positions when frame changes
  useEffect(() => {
    if (visualization3D) {
      updateTargetPositions(visualization3D, currentFrame);
    }
  }, [currentFrame, visualization3D, updateTargetPositions]);

  // Track trajectory changes - use data signature to detect actual changes
  const prevDataSignatureRef = useRef(null);
  const dataVersionRef = useRef(0);

  useEffect(() => {
    if (!visualization3D?.pendulum_trajectory || visualization3D.pendulum_trajectory.length === 0) {
      return;
    }

    const trajectory = visualization3D.pendulum_trajectory;
    const newLength = trajectory.length;

    // Create a signature from first, middle, and last positions to detect data changes
    const first = trajectory[0];
    const mid = trajectory[Math.floor(newLength / 2)];
    const last = trajectory[newLength - 1];
    const newSignature = first && mid && last
      ? `${first[0].toFixed(4)}_${first[2].toFixed(4)}_${mid[0].toFixed(4)}_${last[0].toFixed(4)}_${last[2].toFixed(4)}`
      : null;

    const prevSignature = prevDataSignatureRef.current;
    const dataChanged = newSignature !== prevSignature;

    setTotalFrames(newLength);

    if (prevSignature === null) {
      // First load - auto-play from start
      frameRef.current = 0;
      setCurrentFrame(0);
      setIsPlaying(true);
      dataVersionRef.current++;
    } else if (dataChanged) {
      // Parameter changed - RESET animation to start and auto-play
      frameRef.current = 0;
      setCurrentFrame(0);
      lastFrameTimeRef.current = 0; // Reset time reference
      setIsPlaying(true); // Auto-play new simulation
      dataVersionRef.current++;

      // Reset physics state for new data
      physicsStateRef.current = {
        currentSpeed: 0,
        currentEnergy: 0,
        normalizedEnergy: 0,
        maxSpeed: visualization3D.max_speed || 1,
        maxEnergy: visualization3D.max_energy || 1,
      };

      // Reset animation interpolation state for immediate response
      animationStateRef.current = {
        currentPhi: 0,
        currentTheta: 0,
        targetPhi: 0,
        targetTheta: 0,
        velocity: { phi: 0, theta: 0 },
      };

      // Clear motion trail for fresh start
      if (trailRef.current) {
        trailRef.current.forEach(trail => {
          trail.active = false;
          trail.mesh.visible = false;
        });
      }
    }

    prevDataSignatureRef.current = newSignature;
  }, [visualization3D]);

  // Resize handler
  const handleResize = useCallback(() => {
    if (!containerRef.current || !rendererRef.current || !cameraRef.current) return;
    const width = containerRef.current.clientWidth;
    const height = containerRef.current.clientHeight;
    cameraRef.current.aspect = width / height;
    cameraRef.current.updateProjectionMatrix();
    rendererRef.current.setSize(width, height);
    if (composerRef.current) composerRef.current.setSize(width, height);
  }, []);

  // Update status ring colors whenever isStable changes
  useEffect(() => {
    const statusColor = isStable ? COLORS.stable : COLORS.unstable;
    if (objectsRef.current.statusRing) {
      objectsRef.current.statusRing.material.color.setHex(statusColor);
    }
    if (objectsRef.current.outerStatusRing) {
      objectsRef.current.outerStatusRing.material.color.setHex(statusColor);
    }
  }, [isStable, COLORS]);

  // Notify parent of frame changes for dynamic info panel updates
  useEffect(() => {
    if (onFrameChange && visualization3D) {
      onFrameChange(Math.floor(currentFrame), totalFrames);
    }
  }, [currentFrame, totalFrames, onFrameChange, visualization3D]);

  // Initialize scene
  useEffect(() => {
    initScene();
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (sceneRef.current) {
        sceneRef.current.traverse((obj) => {
          if (obj.geometry) obj.geometry.dispose();
          if (obj.material) {
            if (Array.isArray(obj.material)) obj.material.forEach(m => m.dispose());
            else obj.material.dispose();
          }
        });
      }
      if (composerRef.current) composerRef.current.dispose();
      if (rendererRef.current && containerRef.current) {
        containerRef.current.removeChild(rendererRef.current.domElement);
        rendererRef.current.dispose();
      }
      if (controlsRef.current) controlsRef.current.dispose();
    };
  }, [initScene, handleResize]);

  // Control handlers
  const togglePlayPause = () => {
    lastFrameTimeRef.current = 0;
    setIsPlaying(prev => !prev);
  };

  const resetAnimation = () => {
    frameRef.current = 0;
    setCurrentFrame(0);
    setIsPlaying(false);
    // Reset smooth interpolation state
    animationStateRef.current = {
      currentPhi: 0,
      currentTheta: 0,
      targetPhi: 0,
      targetTheta: 0,
    };
  };

  const handleScrubberChange = (e) => {
    const newFrame = parseFloat(e.target.value);
    frameRef.current = newFrame;
    setCurrentFrame(newFrame);
    setIsPlaying(false);
  };

  const handleSpeedChange = (e) => setAnimationSpeed(parseFloat(e.target.value));

  const formatTime = (frame) => {
    const time = (frame * 0.02).toFixed(2); // 50 fps = 0.02s per frame
    return `${time}s`;
  };

  return (
    <div className="furuta-3d-wrapper">
      <div className="furuta-3d-container" ref={containerRef}>
        <div className="furuta-3d-overlay">
          <span className={`status-badge ${isStable ? 'stable' : 'unstable'}`}>
            {isStable ? '● STABLE' : '○ UNSTABLE'}
          </span>
        </div>
        <div className="camera-hint">
          <span>Drag to rotate • Scroll to zoom</span>
        </div>
      </div>

      <div className="animation-controls">
        <div className="controls-row">
          <button
            className={`control-btn play-btn ${isPlaying ? 'playing' : ''}`}
            onClick={togglePlayPause}
            aria-label={isPlaying ? 'Pause' : 'Play'}
            style={{ minWidth: '40px', minHeight: '40px' }}
          >
            {isPlaying ? (
              <span style={{ fontSize: '18px', lineHeight: 1 }}>⏸</span>
            ) : (
              <span style={{ fontSize: '18px', lineHeight: 1 }}>▶</span>
            )}
          </button>

          <button
            className="control-btn reset-btn"
            onClick={resetAnimation}
            aria-label="Reset"
            style={{ minWidth: '40px', minHeight: '40px' }}
          >
            <span style={{ fontSize: '16px', lineHeight: 1 }}>↺</span>
          </button>

          <div className="time-display">
            <span className="current-time">{formatTime(currentFrame)}</span>
            <span className="time-separator">/</span>
            <span className="total-time">{formatTime(totalFrames)}</span>
          </div>

          <div className="speed-control">
            <label htmlFor="speed-slider">Speed:</label>
            <select
              id="speed-slider"
              value={animationSpeed}
              onChange={handleSpeedChange}
              className="speed-select"
            >
              <option value="0.25">0.25x</option>
              <option value="0.5">0.5x</option>
              <option value="1">1x</option>
              <option value="2">2x</option>
              <option value="4">4x</option>
            </select>
          </div>
        </div>

        <div className="timeline-row">
          <input
            type="range"
            min="0"
            max={Math.max(totalFrames - 1, 1)}
            step="0.1"
            value={currentFrame}
            onChange={handleScrubberChange}
            className="timeline-scrubber"
            aria-label="Animation timeline"
          />
        </div>
      </div>
    </div>
  );
}

export default FurutaPendulum3D;
