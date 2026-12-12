// Template: a Sculta model (GLB in remotion/public/) in a three.js scene, series look, orbiting camera, optional
// spinning parts and an HTML label. CPU-rendered on Colab (REMOTION_GL=swangle). Source models: tools/sculta/*.sculta.
// Sculta is Z-up; GLB is Y-up (Sculta z -> GLB y). `rotation` turns the whole model (radians, GLB axes).
import React, { useEffect, useState } from "react";
import { AbsoluteFill, continueRender, delayRender, interpolate, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { ThreeCanvas } from "@remotion/three";
import { useThree } from "@react-three/fiber";
import * as THREE from "three";
import { GLTFLoader } from "three/examples/jsm/loaders/GLTFLoader.js";
import { Finish, Source, clamp, ease } from "./look";
import { H, W, theme } from "../theme";

export type Model3DProps = {
  file: string;                          // path under remotion/public, e.g. "ep004/shaft.glb"
  target: [number, number, number];      // point the camera looks at (scene units, after rotation/position)
  orbit: { from: number; to: number; dist: [number, number]; height: number };   // angle in radians around Y
  rotation?: [number, number, number];
  position?: [number, number, number];
  spin?: { parts: string[]; axis: "x" | "y" | "z"; speed: number };            // radians per frame
  kicker?: string;
  label?: string;
  sub?: string;
  source: string;
};

const useGlb = (file: string) => {
  const [scene, setScene] = useState<THREE.Group | null>(null);
  const [handle] = useState(() => delayRender(`load ${file}`));
  useEffect(() => {
    new GLTFLoader().load(staticFile(file), (g) => { setScene(g.scene); continueRender(handle); }, undefined, (e) => { throw e; });
  }, [file, handle]);
  return scene;
};

const Rig: React.FC<Pick<Model3DProps, "target" | "orbit">> = ({ target, orbit }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const { camera } = useThree();
  const t = interpolate(frame, [0, durationInFrames], [0, 1], { ...clamp, easing: ease });
  const a = interpolate(t, [0, 1], [orbit.from, orbit.to]);
  const d = interpolate(t, [0, 1], orbit.dist);
  camera.position.set(target[0] + Math.sin(a) * d, target[1] + orbit.height, target[2] + Math.cos(a) * d);
  camera.lookAt(...target);
  return null;
};

const Model: React.FC<{ scene: THREE.Group } & Pick<Model3DProps, "rotation" | "position" | "spin">> = ({ scene, rotation, position, spin }) => {
  const frame = useCurrentFrame();
  if (spin) scene.traverse((o) => { if (spin.parts.includes(o.name)) o.rotation[spin.axis] = frame * spin.speed; });
  return <primitive object={scene} rotation={rotation ?? [0, 0, 0]} position={position ?? [0, 0, 0]} />;
};

export const Model3D: React.FC<Model3DProps> = (p) => {
  const frame = useCurrentFrame();
  const scene = useGlb(p.file);
  const a = interpolate(frame, [20, 45], [0, 1], clamp);
  return (
    <AbsoluteFill style={{ background: theme.bg }}>
      <ThreeCanvas width={W} height={H} camera={{ fov: 35, near: 0.1, far: 2000 }}>
        <Rig target={p.target} orbit={p.orbit} />
        <ambientLight intensity={0.45} />
        <hemisphereLight args={["#bcd6e6", "#0a0e13", 0.8]} />
        <directionalLight position={[30, 40, 25]} intensity={2.4} />
        <pointLight position={[-20, 10, -15]} color={theme.teal} intensity={60} distance={120} />
        {scene ? <Model scene={scene} rotation={p.rotation} position={p.position} spin={p.spin} /> : null}
      </ThreeCanvas>
      {p.label ? (
        <div style={{ position: "absolute", left: 120, top: 110, opacity: a, color: theme.white, fontFamily: theme.font }}>
          {p.kicker ? <div style={{ fontSize: 30, letterSpacing: 6, color: theme.teal }}>{p.kicker}</div> : null}
          <div style={{ fontSize: 76, fontWeight: 800, marginTop: 8 }}>{p.label}</div>
          {p.sub ? <div style={{ fontSize: 38, color: theme.dim, marginTop: 6 }}>{p.sub}</div> : null}
        </div>
      ) : null}
      <Finish />
      <Source text={p.source} />
    </AbsoluteFill>
  );
};
