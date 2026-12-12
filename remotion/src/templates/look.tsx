// Series look for every 2D/2.5D template (CLAUDE.md): dark base, teal-cyan for water/flow, sepia for history,
// light haze, very low grain, gentle vignette, slow push-in, thin white leader-line callouts.
import React from "react";
import { AbsoluteFill, Easing, interpolate, random, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";

export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const ease = Easing.inOut(Easing.cubic);

// Slow push-in (and optional drift) across the whole shot, so no frame is a still.
export const usePush = (to = 1.06) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  return interpolate(frame, [0, durationInFrames], [1, to], { easing: Easing.out(Easing.quad) });
};

// 0..1 progress between two frames, eased.
export const useProgress = (from: number, to: number) => {
  const frame = useCurrentFrame();
  return interpolate(frame, [from, to], [0, 1], { ...clamp, easing: ease });
};

// Drifting haze: two soft radial glows that move slowly. color defaults to teal.
export const Haze: React.FC<{ color?: string; strength?: number }> = ({ color = theme.teal, strength = 1 }) => {
  const frame = useCurrentFrame();
  const a = 0.07 * strength, b = 0.05 * strength;
  const x1 = 30 + Math.sin(frame / 110) * 6, y1 = 40 + Math.cos(frame / 140) * 5;
  const x2 = 70 + Math.cos(frame / 120) * 6, y2 = 65 + Math.sin(frame / 90) * 4;
  const rgba = (o: number) => `color-mix(in srgb, ${color} ${Math.round(o * 100)}%, transparent)`;
  return (
    <AbsoluteFill
      style={{
        pointerEvents: "none",
        background: `radial-gradient(ellipse 50% 40% at ${x1}% ${y1}%, ${rgba(a)} 0%, transparent 70%),
                     radial-gradient(ellipse 45% 38% at ${x2}% ${y2}%, ${rgba(b)} 0%, transparent 70%)`,
      }}
    />
  );
};

// Very low film grain: a new noise seed every 2 frames, 3.5% opacity.
export const Grain: React.FC = () => {
  const frame = useCurrentFrame();
  const seed = Math.floor(random(`g${Math.floor(frame / 2)}`) * 1000);
  return (
    <AbsoluteFill style={{ pointerEvents: "none", opacity: 0.035, mixBlendMode: "screen" }}>
      <svg width="100%" height="100%">
        <filter id={`grain${seed}`}>
          <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves={2} seed={seed} />
          <feColorMatrix type="saturate" values="0" />
        </filter>
        <rect width="100%" height="100%" filter={`url(#grain${seed})`} />
      </svg>
    </AbsoluteFill>
  );
};

export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{ pointerEvents: "none", background: "radial-gradient(ellipse at center, transparent 55%, rgba(0,0,0,0.6) 100%)" }}
  />
);

// Finish layer: haze + vignette. Put it last inside the composition. Grain is left out (2026-12-12): at 3.5% it
// vanished in the final encode and cost 20-30% of every shot's render time on Colab's CPU.
export const Finish: React.FC<{ haze?: string; hazeStrength?: number }> = ({ haze, hazeStrength }) => (
  <>
    <Haze color={haze} strength={hazeStrength} />
    <Vignette />
  </>
);

// Small source line, bottom left (every on-screen number needs one).
export const Source: React.FC<{ text: string }> = ({ text }) => (
  <div style={{ position: "absolute", left: 80, bottom: 44, fontFamily: theme.font, fontSize: 22, color: theme.dim }}>{text}</div>
);

// Leader-line callout: a dot on the subject (ax, ay), a thin white line to an elbow, then the label.
// The line draws in first, the label follows. Label sits right of the elbow unless side="left".
export const Leader: React.FC<{
  ax: number; ay: number;          // anchor on the subject (px, 1920x1080 space)
  lx: number; ly: number;          // elbow where the label starts
  label: string; sub?: string;
  from: number; side?: "left" | "right"; accent?: string;
}> = ({ ax, ay, lx, ly, label, sub, from, side = "right", accent = theme.white }) => {
  const frame = useCurrentFrame();
  const line = interpolate(frame, [from, from + 14], [0, 1], { ...clamp, easing: ease });
  const text = interpolate(frame, [from + 10, from + 24], [0, 1], { ...clamp, easing: ease });
  const len = Math.hypot(lx - ax, ly - ay);
  const tail = 60 * (side === "right" ? 1 : -1);
  return (
    <>
      <svg width={1920} height={1080} style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <circle cx={ax} cy={ay} r={6 * line} fill={accent} />
        <line x1={ax} y1={ay} x2={ax + (lx - ax) * line} y2={ay + (ly - ay) * line} stroke={theme.white} strokeWidth={2} opacity={0.9} />
        <line x1={lx} y1={ly} x2={lx + tail * text} y2={ly} stroke={theme.white} strokeWidth={2} opacity={len ? 0.9 : 0} />
      </svg>
      <div
        style={{
          position: "absolute",
          left: side === "right" ? lx + 76 : undefined,
          right: side === "left" ? 1920 - lx + 76 : undefined,
          top: ly - 32,
          opacity: text,
          transform: `translateX(${(1 - text) * (side === "right" ? -10 : 10)}px)`,
          fontFamily: theme.font,
          color: theme.white,
          textAlign: side === "right" ? "left" : "right",
          textShadow: "0 2px 10px rgba(0,0,0,0.7)",
        }}
      >
        <div style={{ fontSize: 42, fontWeight: 700, lineHeight: 1.1 }}>{label}</div>
        {sub ? <div style={{ fontSize: 28, fontWeight: 400, color: theme.dim, marginTop: 6 }}>{sub}</div> : null}
      </div>
    </>
  );
};

// Bedrock texture for SVG fills (use with filter="url(#id)").
export const RockFilter: React.FC<{ id: string; seed?: number; tint?: [number, number, number] }> = ({ id, seed = 7, tint = [0.09, 0.11, 0.13] }) => (
  <filter id={id} x="0" y="0" width="100%" height="100%">
    <feTurbulence type="fractalNoise" baseFrequency="0.0025 0.045" numOctaves={5} seed={seed} />
    <feColorMatrix values={`0 0 0 0 ${tint[0]}  0 0 0 0 ${tint[1]}  0 0 0 0 ${tint[2]}  0 0 0 0.9 0`} />
    <feComposite in2="SourceGraphic" operator="in" />
  </filter>
);

// Wrap an older scene in the series look: slow push + Finish. Used to bring pre-template EP001 scenes in line.
export const withLook = (Scene: React.FC, push = 1.05): React.FC => {
  const Wrapped: React.FC = () => (
    <AbsoluteFill>
      <AbsoluteFill style={{ transform: `scale(${usePush(push)})` }}>
        <Scene />
      </AbsoluteFill>
      <Finish />
    </AbsoluteFill>
  );
  return Wrapped;
};
