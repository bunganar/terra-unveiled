// Templates: Timeline, CostChart, ScaleCompare, LowerThird, TitleCard, ArchiveParallax.
// Each one is props-driven; register a Composition per shot in Root.tsx with its own props.
import React from "react";
import { AbsoluteFill, Img, interpolate, spring, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import { theme } from "../theme";
import { Finish, Source, clamp, ease, usePush } from "./look";

const T = { fontFamily: theme.font, color: theme.white } as const;

// ---------- Timeline: dots draw left to right; "promise" dates get a sepia strike-through ----------
export type TimelineProps = { title?: string; events: { year: string; text: string; promise?: boolean; now?: boolean }[]; step?: number; source: string };
export const Timeline: React.FC<TimelineProps> = ({ title, events, step = 20, source }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const x0 = 160, x1 = 1760, y = 560;
  const line = interpolate(frame, [0, step * events.length], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ background: theme.bg, ...T }}>
      <AbsoluteFill style={{ transform: `scale(${usePush(1.04)})` }}>
        {title ? <div style={{ position: "absolute", left: x0, top: 120, fontSize: 56, fontWeight: 700 }}>{title}</div> : null}
        <div style={{ position: "absolute", left: x0, top: y - 1, width: (x1 - x0) * line, height: 2, background: theme.white, opacity: 0.5 }} />
        {events.map((e, i) => {
          const x = x0 + ((x1 - x0) * i) / Math.max(1, events.length - 1);
          const s = spring({ frame: frame - i * step, fps, config: { damping: 16 } });
          const strike = e.promise ? interpolate(frame, [i * step + 24, i * step + 38], [0, 1], clamp) : 0;
          const col = e.promise ? theme.sepia : e.now ? theme.teal : theme.white;
          const up = i % 2 === 0;
          return (
            <div key={i} style={{ position: "absolute", left: x, top: y, opacity: Math.min(1, s) }}>
              <div style={{ position: "absolute", left: -9, top: -9, width: 18, height: 18, borderRadius: 9, background: col, transform: `scale(${s})` }} />
              <div style={{ position: "absolute", left: 0, top: up ? -70 : 10, width: 2, height: 60, background: theme.white, opacity: 0.4 }} />
              <div style={{ position: "absolute", left: -150, width: 300, textAlign: "center", top: up ? -170 : 80 }}>
                <div style={{ fontSize: 50, fontWeight: 700, color: col, position: "relative", display: "inline-block" }}>
                  {e.year}
                  <div style={{ position: "absolute", left: 0, top: "54%", height: 4, width: `${strike * 100}%`, background: theme.sepia }} />
                </div>
                <div style={{ fontSize: 26, color: theme.dim }}>{e.text}</div>
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
      <Finish />
      <Source text={source} />
    </AbsoluteFill>
  );
};

// ---------- CostChart: horizontal bars grow in turn; value text counts up ----------
export type CostChartProps = { title: string; unit?: string; bars: { label: string; value: number; text: string; color?: "teal" | "sepia" | "grey" }[]; source: string };
export const CostChart: React.FC<CostChartProps> = ({ title, bars, source }) => {
  const frame = useCurrentFrame();
  const max = Math.max(...bars.map((b) => b.value));
  const col = { teal: theme.teal, sepia: theme.sepia, grey: theme.grey };
  return (
    <AbsoluteFill style={{ background: theme.bg, ...T }}>
      <AbsoluteFill style={{ transform: `scale(${usePush(1.04)})` }}>
        <div style={{ position: "absolute", left: 160, top: 140, fontSize: 56, fontWeight: 700 }}>{title}</div>
        {bars.map((b, i) => {
          const p = interpolate(frame, [15 + i * 25, 60 + i * 25], [0, 1], { ...clamp, easing: ease });
          const y = 320 + i * (560 / bars.length);
          return (
            <div key={i}>
              <div style={{ position: "absolute", left: 160, top: y, fontSize: 34, color: theme.dim, opacity: p }}>{b.label}</div>
              <div style={{ position: "absolute", left: 160, top: y + 52, height: 44, width: 1300 * (b.value / max) * p, background: col[b.color ?? "teal"] }} />
              <div style={{ position: "absolute", left: 180 + 1300 * (b.value / max) * p, top: y + 54, fontSize: 36, fontWeight: 700, opacity: p }}>{b.text}</div>
            </div>
          );
        })}
      </AbsoluteFill>
      <Finish />
      <Source text={source} />
    </AbsoluteFill>
  );
};

// ---------- ScaleCompare: vertical columns from a ground line (up for buildings, down for shafts) ----------
export type ScaleCompareProps = { title?: string; direction: "up" | "down"; items: { label: string; sub?: string; value: number; color?: "teal" | "sepia" | "grey" }[]; source: string };
export const ScaleCompare: React.FC<ScaleCompareProps> = ({ title, direction, items, source }) => {
  const frame = useCurrentFrame();
  const max = Math.max(...items.map((b) => b.value));
  const ground = direction === "up" ? 900 : 260, H = 560;
  const col = { teal: theme.teal, sepia: theme.sepia, grey: "#59626c" };
  const w = 1500 / items.length;
  return (
    <AbsoluteFill style={{ background: theme.bg, ...T }}>
      <AbsoluteFill style={{ transform: `scale(${usePush(1.05)})` }}>
        {title ? <div style={{ position: "absolute", left: 160, top: direction === "up" ? 120 : 960, fontSize: 52, fontWeight: 700 }}>{title}</div> : null}
        <div style={{ position: "absolute", left: 120, top: ground - 1, width: 1680, height: 3, background: theme.grey }} />
        {items.map((it, i) => {
          const p = interpolate(frame, [15 + i * 22, 70 + i * 22], [0, 1], { ...clamp, easing: ease });
          const h = H * (it.value / max) * p;
          const x = 210 + i * w;
          return (
            <div key={i}>
              <div style={{ position: "absolute", left: x, width: w * 0.5, top: direction === "up" ? ground - h : ground, height: h, background: col[it.color ?? "grey"], opacity: 0.9 }} />
              <div style={{ position: "absolute", left: x - 40, width: w * 0.5 + 80, textAlign: "center", top: direction === "up" ? ground - h - 100 : ground + h + 16, opacity: p }}>
                <div style={{ fontSize: 34, fontWeight: 700 }}>{it.label}</div>
                {it.sub ? <div style={{ fontSize: 26, color: theme.dim }}>{it.sub}</div> : null}
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
      <Finish />
      <Source text={source} />
    </AbsoluteFill>
  );
};

// ---------- LowerThird: transparent overlay for footage (render with --codec=prores --prores-profile=4444 or as PNG sequence) ----------
export type LowerThirdProps = { label: string; sub?: string; accent?: "teal" | "sepia" };
export const LowerThird: React.FC<LowerThirdProps> = ({ label, sub, accent = "teal" }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const p = interpolate(frame, [6, 22], [0, 1], { ...clamp, easing: ease });
  const out = interpolate(frame, [durationInFrames - 14, durationInFrames - 2], [1, 0], clamp);
  return (
    <AbsoluteFill style={{ ...T, opacity: out }}>
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: 320, background: "linear-gradient(transparent, rgba(0,0,0,0.55))", opacity: p }} />
      <div style={{ position: "absolute", left: 96, bottom: 150, opacity: p, transform: `translateY(${(1 - p) * 12}px)`, textShadow: "0 2px 10px rgba(0,0,0,0.6)" }}>
        <div style={{ fontSize: 48, fontWeight: 700 }}>{label}</div>
        <div style={{ height: 3, width: 140 * p, background: accent === "teal" ? theme.teal : theme.sepia, margin: "14px 0" }} />
        {sub ? <div style={{ fontSize: 32, color: theme.dim }}>{sub}</div> : null}
      </div>
    </AbsoluteFill>
  );
};

// ---------- TitleCard: episode or act title over a dark, hazy frame ----------
export type TitleCardProps = { kicker?: string; title: string; sub?: string };
export const TitleCard: React.FC<TitleCardProps> = ({ kicker, title, sub }) => {
  const frame = useCurrentFrame();
  const a = interpolate(frame, [8, 34], [0, 1], { ...clamp, easing: ease });
  const b = interpolate(frame, [26, 52], [0, 1], { ...clamp, easing: ease });
  return (
    <AbsoluteFill style={{ background: "#050709", ...T, alignItems: "center", justifyContent: "center" }}>
      <div style={{ transform: `scale(${usePush(1.05)})`, textAlign: "center" }}>
        {kicker ? <div style={{ fontSize: 30, letterSpacing: 8, color: theme.sepia, opacity: a, textTransform: "uppercase" }}>{kicker}</div> : null}
        <div style={{ fontSize: 104, fontWeight: 700, letterSpacing: 2, opacity: a, transform: `translateY(${(1 - a) * 14}px)`, marginTop: 18 }}>{title}</div>
        <div style={{ height: 3, width: 260 * b, background: theme.sepia, margin: "28px auto" }} />
        {sub ? <div style={{ fontSize: 40, color: theme.dim, opacity: b }}>{sub}</div> : null}
      </div>
      <Finish haze={theme.sepia} hazeStrength={0.8} />
    </AbsoluteFill>
  );
};

// ---------- ArchiveParallax: 2.5D move on an archive photo (HABS/HAER, LOC, NARA) ----------
// The photo sits on a blurred copy of itself; the sharp layer pushes in faster than the background, a soft mask
// isolates the focus point, and a light sepia grade + haze tie it to the series. src: file in remotion/public/.
export type ArchiveParallaxProps = { src: string; focusX?: number; focusY?: number; sepia?: boolean; caption?: string; credit: string };
export const ArchiveParallax: React.FC<ArchiveParallaxProps> = ({ src, focusX = 50, focusY = 50, sepia = true, caption, credit }) => {
  const frame = useCurrentFrame();
  const { durationInFrames } = useVideoConfig();
  const t = frame / durationInFrames;
  const bg = 1.08 + 0.04 * t, fg = 1.0 + 0.12 * t;
  const dx = (50 - focusX) * 0.25 * t, dy = (50 - focusY) * 0.25 * t;
  const grade = sepia ? "grayscale(1) sepia(0.45) contrast(1.08) brightness(0.92)" : "contrast(1.05) brightness(0.95)";
  const url = src.startsWith("http") ? src : staticFile(src);
  return (
    <AbsoluteFill style={{ background: "#07090c", overflow: "hidden" }}>
      <Img src={url} style={{ position: "absolute", width: "100%", height: "100%", objectFit: "cover", filter: `${grade} blur(18px) brightness(0.55)`, transform: `scale(${bg})` }} />
      <Img src={url}
        style={{
          position: "absolute", width: "100%", height: "100%", objectFit: "contain", filter: grade,
          transformOrigin: `${focusX}% ${focusY}%`, transform: `translate(${dx}%, ${dy}%) scale(${fg})`,
          WebkitMaskImage: `radial-gradient(ellipse 75% 80% at ${focusX}% ${focusY}%, black 60%, transparent 100%)`,
        }} />
      {caption ? (
        <div style={{ position: "absolute", left: 96, bottom: 110, ...T, fontSize: 40, fontWeight: 700, textShadow: "0 2px 10px rgba(0,0,0,0.7)",
          opacity: interpolate(frame, [10, 28], [0, 1], clamp) }}>{caption}</div>
      ) : null}
      <Finish haze={theme.sepia} hazeStrength={0.6} />
      <Source text={credit} />
    </AbsoluteFill>
  );
};
