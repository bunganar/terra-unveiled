import React from "react";
import { AbsoluteFill, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "./theme";

// Bold label + lighter sub-line, thin teal rule. Fades/slides in at `from` (frames).
export const Callout: React.FC<{
  label: string;
  sub?: string;
  from?: number;
  x: number;
  y: number;
  align?: "left" | "right";
  color?: string;
}> = ({ label, sub, from = 0, x, y, align = "left", color = theme.teal }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const p = spring({ frame: frame - from, fps, config: { damping: 200 } });
  return (
    <div
      style={{
        position: "absolute",
        left: align === "left" ? x : undefined,
        right: align === "right" ? 1920 - x : undefined,
        top: y,
        opacity: p,
        transform: `translateY(${(1 - p) * 14}px)`,
        fontFamily: theme.font,
        color: theme.white,
        textAlign: align,
      }}
    >
      <div style={{ fontSize: 46, fontWeight: 700, lineHeight: 1.1 }}>{label}</div>
      <div
        style={{
          height: 3,
          width: interpolate(p, [0, 1], [0, 120]),
          background: color,
          margin: align === "left" ? "12px 0" : "12px 0 12px auto",
        }}
      />
      {sub ? <div style={{ fontSize: 32, fontWeight: 400, color: theme.dim }}>{sub}</div> : null}
    </div>
  );
};

// Small source/credit line, bottom left. Always on.
export const SourceLine: React.FC<{ text: string }> = ({ text }) => (
  <div
    style={{
      position: "absolute",
      left: 80,
      bottom: 48,
      fontFamily: theme.font,
      fontSize: 22,
      color: theme.dim,
    }}
  >
    {text}
  </div>
);

// Gentle vignette over everything (series look).
export const Vignette: React.FC = () => (
  <AbsoluteFill
    style={{
      background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 55%, rgba(0,0,0,0.55) 100%)",
      pointerEvents: "none",
    }}
  />
);
