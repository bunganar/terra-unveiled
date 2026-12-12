// Test (ep004 prep): the same TBM shot made two ways, to compare.
//   test-tbm-sculta: Sculta model (tools/sculta/tbm.sculta -> public/test3d/tbm.glb) in a three.js scene, orbiting camera.
//   test-tbm-pure:   pure Remotion 2.5D SVG, no 3D model.
import React, { useEffect, useState } from "react";
import { AbsoluteFill, Composition, continueRender, delayRender, interpolate, staticFile, useCurrentFrame } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Finish, clamp, ease, usePush } from "../templates/look";
import { FPS, H, W, theme } from "../theme";

const DUR = 180;
const ROTATING = ["head", "spokes", "cutters", "cutters2", "hub"]; // cutterhead parts (names from tbm.sculta)

const Label: React.FC = () => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [30, 55], [0, 1], clamp);
  return (
    <div style={{ position: "absolute", left: 120, top: 120, opacity: a, color: theme.white, fontFamily: theme.font }}>
      <div style={{ fontSize: 30, letterSpacing: 6, color: theme.teal }}>TUNNEL BORING MACHINE</div>
      <div style={{ fontSize: 84, fontWeight: 800, marginTop: 10 }}>Cutterhead 7.18 m</div>
    </div>
  );
};

// ---------- A: Sculta GLB in three.js ----------
const useGlb = (file: string) => {
  const [scene, setScene] = useState<THREE.Group | null>(null);
  const [handle] = useState(() => delayRender(`load ${file}`));
  useEffect(() => {
    new GLTFLoader().load(staticFile(file), (g) => { setScene(g.scene); continueRender(handle); },
      undefined, (e) => { throw e; });
  }, [file, handle]);
  return scene;
};

const TbmModel: React.FC<{ scene: THREE.Group }> = ({ scene }) => {
  const frame = useCurrentFrame();
  scene.traverse((o) => {
    if (ROTATING.includes(o.name)) o.rotation.y = frame * 0.02;   // GLB is Y-up: Sculta's z axis (machine axis) is Y
    const m = (o as THREE.Mesh).material as THREE.MeshStandardMaterial | undefined;
    if (m && "envMapIntensity" in m) m.envMapIntensity = 1;
  });
  return <primitive object={scene} rotation={[0, 0, -Math.PI / 2]} position={[-5, 0, 0]} />;  // machine axis along +X
};

const CameraRig: React.FC = () => {
  const frame = useCurrentFrame();
  const { camera } = useThree();
  const t = interpolate(frame, [0, DUR], [0, 1], { ...clamp, easing: ease });
  const ang = interpolate(t, [0, 1], [0.55, 1.05]);           // orbit around the cutterhead
  const dist = interpolate(t, [0, 1], [19, 15]);
  camera.position.set(3 + Math.sin(ang) * dist, 2.2, Math.cos(ang) * dist);
  camera.lookAt(1.5, 0, 0);
  return null;
};

export const TbmSculta: React.FC = () => {
  const scene = useGlb("test3d/tbm.glb");
  return (
    <AbsoluteFill style={{ background: theme.bg }}>
      <ThreeCanvas width={W} height={H} camera={{ fov: 35, position: [14, 2.2, 10] }}>
        <CameraRig />
        <ambientLight intensity={0.35} />
        <hemisphereLight args={["#bcd6e6", "#0a0e13", 0.6]} />
        <directionalLight position={[12, 10, 8]} intensity={2.2} />
        <pointLight position={[-6, 3, -6]} color={theme.teal} intensity={40} distance={30} />
        {scene ? <TbmModel scene={scene} /> : null}
      </ThreeCanvas>
      <Label />
      <Finish />
    </AbsoluteFill>
  );
};

// ---------- B: pure Remotion 2.5D (SVG) ----------
export const TbmPure: React.FC = () => {
  const frame = useCurrentFrame();
  const rot = frame * 0.02;
  const cx = 1250, cy = 600, ry = 280, rx = 105;                      // front face ellipse (3/4 view)
  const ring = (n: number, r: number, size: number) => Array.from({ length: n }).map((_, i) => {
    const a = rot + (i / n) * Math.PI * 2;
    return <ellipse key={`${r}-${i}`} cx={cx + Math.cos(a) * r * rx} cy={cy + Math.sin(a) * r * ry}
      rx={size * 0.4} ry={size} fill="#26282c" stroke="#55585d" strokeWidth={2} />;
  });
  return (
    <AbsoluteFill style={{ background: theme.bg }}>
      <AbsoluteFill style={{ transform: `scale(${usePush(1.06)})` }}>
        <svg width={W} height={H}>
          <defs>
            <linearGradient id="steel" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#8d9399" /><stop offset="0.35" stopColor="#c3c8cc" />
              <stop offset="0.7" stopColor="#5f656b" /><stop offset="1" stopColor="#2b2f34" />
            </linearGradient>
            <radialGradient id="face" cx="0.4" cy="0.35" r="0.8">
              <stop offset="0" stopColor="#e2a637" /><stop offset="1" stopColor="#8a5a10" />
            </radialGradient>
          </defs>
          <ellipse cx={420} cy={cy} rx={rx * 0.95} ry={ry * 0.97} fill="#2b2f34" />
          <rect x={420} y={cy - ry * 0.97} width={830} height={ry * 1.94} fill="url(#steel)" />
          <line x1={720} y1={cy - ry * 0.97} x2={720} y2={cy + ry * 0.97} stroke="#3a3f45" strokeWidth={4} />
          <ellipse cx={cx} cy={cy} rx={rx} ry={ry} fill="url(#face)" stroke="#5a3c0a" strokeWidth={4} />
          {Array.from({ length: 6 }).map((_, i) => {
            const a = rot + (i / 6) * Math.PI * 2;
            return <line key={i} x1={cx} y1={cy} x2={cx + Math.cos(a) * rx * 0.95} y2={cy + Math.sin(a) * ry * 0.95}
              stroke="#b9800f" strokeWidth={22} strokeLinecap="round" />;
          })}
          {ring(18, 0.36, 14)}
          {ring(24, 0.72, 14)}
          <ellipse cx={cx} cy={cy} rx={rx * 0.27} ry={ry * 0.27} fill="#2f3135" stroke="#55585d" strokeWidth={3} />
        </svg>
      </AbsoluteFill>
      <Label />
      <Finish />
    </AbsoluteFill>
  );
};

export const ModelCompare: React.FC = () => (
  <>
    <Composition id="test-tbm-sculta" component={TbmSculta} durationInFrames={DUR} fps={FPS} width={W} height={H} />
    <Composition id="test-tbm-pure" component={TbmPure} durationInFrames={DUR} fps={FPS} width={W} height={H} />
  </>
);
