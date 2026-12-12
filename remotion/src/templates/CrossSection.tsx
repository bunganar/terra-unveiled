// Template: ground cross-section with a depth gauge, soil/rock layers, shafts and tunnels, leader callouts.
// All positions in px on the 1920x1080 frame; depths in feet (schematic, label "not to scale" in source).
import React from "react";
import { AbsoluteFill, interpolate, random, useCurrentFrame } from "remotion";
import { theme } from "../theme";
import { Finish, Leader, RockFilter, Source, clamp, ease, usePush } from "./look";

export type Layer = { fromFt: number; toFt: number; kind: "soil" | "rock" | "frozen"; name?: string };
export type Tunnel =
  | { kind: "run"; x1: number; x2: number; ft: number; h?: number; style: TunnelStyle; from: number; label?: string }
  | { kind: "bore"; x: number; ft: number; r?: number; style: TunnelStyle; from: number; label?: string }
  | { kind: "chamber"; x1: number; x2: number; ft: number; h: number; style: TunnelStyle; from: number; label?: string };
export type TunnelStyle = "teal" | "sepia" | "grey";   // water / historical / not yet in service
// up: the shaft rises from the tunnel (toFt) to the street instead of drawing down from the surface.
export type Shaft = { x: number; toFt: number; from: number; w?: number; style?: "teal" | "sepia" | "concrete"; up?: boolean };
export type SectionCallout = { ax: number; aFt: number; lx: number; ly: number; label: string; sub?: string; from: number; side?: "left" | "right" };
export type CrossSectionProps = {
  maxFt: number;                 // depth at the bottom of the frame
  ticks: number[];               // gauge labels (ft)
  layers: Layer[];
  shafts: Shaft[];
  tunnels: Tunnel[];
  callouts: SectionCallout[];
  city?: boolean;                // night skyline silhouette on the surface
  source: string;
  children?: React.ReactNode;    // extra SVG drawn above tunnels (use depthY for positions)
  sourceFrom?: number;           // frame where the source line fades in (default 0, e.g. later for a clean thumbnail frame)
};

const SURF = 300, BOTTOM = 960, GX = 230;
// y (px) of a depth in feet, for children of a CrossSection with the same maxFt.
export const depthY = (ft: number, maxFt: number) => SURF + (ft / maxFt) * (BOTTOM - SURF);
const TCOL = { teal: theme.teal, sepia: theme.sepia, grey: "#7d868f" } as const;
const LAYER = { soil: "#2a2219", rock: "#10161d", frozen: "#5f7280" } as const;

const Skyline: React.FC<{ reveal: number }> = ({ reveal }) => {
  const blocks = Array.from({ length: 34 }, (_, i) => {
    const w = 30 + random(`w${i}`) * 50;
    const h = 40 + random(`h${i}`) * 170;
    return { x: 240 + i * 50 + random(`x${i}`) * 12, w, h };
  });
  return (
    <g opacity={reveal}>
      {blocks.map((b, i) => (
        <g key={i}>
          <rect x={b.x} y={SURF - b.h} width={b.w} height={b.h} fill="#0b0f14" stroke="#1c242d" strokeWidth={1} />
          {Array.from({ length: Math.floor(b.h / 22) * 2 }, (_, k) => {
            const lit = random(`l${i}-${k}`) > 0.62;
            const col = k % 2, row = Math.floor(k / 2);
            return lit ? (
              <rect key={k} x={b.x + 7 + col * (b.w / 2 - 4)} y={SURF - b.h + 10 + row * 22} width={7} height={9} fill={theme.sepia} opacity={0.75} />
            ) : null;
          })}
        </g>
      ))}
    </g>
  );
};

const lastLayer = (i: number, n: number) => i === n - 1;

export const CrossSection: React.FC<CrossSectionProps> = ({ maxFt, ticks, layers, shafts, tunnels, callouts, city, source, children, sourceFrom = 0 }) => {
  const frame = useCurrentFrame();
  const push = usePush(1.04);
  const ftY = (ft: number) => depthY(ft, maxFt);
  const wipe = interpolate(frame, [0, 28], [0, 1], { ...clamp, easing: ease });
  const gauge = interpolate(frame, [8, 50], [0, 1], { ...clamp, easing: ease });
  const flow = (frame * 4) % 120;
  return (
    <AbsoluteFill style={{ background: theme.bg }}>
      <AbsoluteFill style={{ transform: `scale(${push})`, transformOrigin: "50% 55%" }}>
        <svg width={1920} height={1080}>
          <defs>
            <RockFilter id="xsRock" />
            <RockFilter id="xsSoil" seed={3} tint={[0.16, 0.12, 0.08]} />
            <clipPath id="xsWipe"><rect x={0} y={0} width={1920} height={SURF + (1200 - SURF) * wipe} /></clipPath>
            <linearGradient id="xsBand" x1="0" y1="0" x2="1" y2="0">
              <stop offset="0" stopColor={theme.teal} stopOpacity={0.35} />
              <stop offset="0.5" stopColor={theme.teal} stopOpacity={0.9} />
              <stop offset="1" stopColor={theme.teal} stopOpacity={0.35} />
            </linearGradient>
            <pattern id="xsFlow" width={120} height={40} patternUnits="userSpaceOnUse" patternTransform={`translate(${flow} 0)`}>
              <rect width={120} height={40} fill="url(#xsBand)" />
            </pattern>
            <linearGradient id="xsSky" x1="0" y1="0" x2="0" y2="1">
              <stop offset="0" stopColor="#0a0e13" />
              <stop offset="1" stopColor="#141c26" />
            </linearGradient>
          </defs>
          <rect x={0} y={0} width={1920} height={SURF} fill="url(#xsSky)" />
          {city ? <Skyline reveal={interpolate(frame, [0, 20], [0, 1], clamp)} /> : null}
          <g clipPath="url(#xsWipe)">
            {layers.map((l, i) => (
              <g key={i}>
                <rect x={0} y={ftY(l.fromFt)} width={1920} height={(lastLayer(i, layers.length) ? 1200 : ftY(l.toFt)) - ftY(l.fromFt) + 1} fill={LAYER[l.kind]} />
                <rect x={0} y={ftY(l.fromFt)} width={1920} height={(lastLayer(i, layers.length) ? 1200 : ftY(l.toFt)) - ftY(l.fromFt) + 1}
                  filter={`url(#${l.kind === "soil" ? "xsSoil" : "xsRock"})`} opacity={l.kind === "frozen" ? 0.5 : 0.9} />
                {lastLayer(i, layers.length) ? null : <line x1={0} x2={1920} y1={ftY(l.toFt)} y2={ftY(l.toFt)} stroke="#2a333d" strokeWidth={2} />}
              </g>
            ))}
          </g>
          <line x1={0} x2={1920} y1={SURF} y2={SURF} stroke={theme.grey} strokeWidth={4} />
          {/* depth gauge */}
          {ticks.length ? <line x1={GX} x2={GX} y1={SURF} y2={SURF + (ftY(maxFt) - SURF) * gauge} stroke={theme.white} strokeWidth={2} opacity={0.8} /> : null}
          {ticks.map((t) => (
            <g key={t} opacity={interpolate(gauge, [t / maxFt - 0.06, t / maxFt], [0, 1], clamp)}>
              <line x1={GX - 16} x2={GX} y1={ftY(t)} y2={ftY(t)} stroke={theme.white} strokeWidth={2} />
              <text x={GX - 24} y={ftY(t) + 9} fill={theme.dim} fontFamily="Segoe UI, Inter, Arial" fontSize={26} textAnchor="end">{t} ft</text>
            </g>
          ))}
          {/* shafts: draw down from the surface */}
          {shafts.map((s, i) => {
            const p = interpolate(frame, [s.from, s.from + 40], [0, 1], { ...clamp, easing: ease });
            const w = s.w ?? 22;
            const col = s.style === "sepia" ? theme.sepia : s.style === "concrete" ? "#6b7075" : theme.teal;
            const len = (ftY(s.toFt) - SURF) * p, top = s.up ? ftY(s.toFt) - len : SURF;
            return (
              <g key={i}>
                <rect x={s.x - w / 2 - 5} y={top} width={w + 10} height={len} fill="#4b5054" />
                <rect x={s.x - w / 2} y={top} width={w} height={len} fill={col} opacity={0.85} />
                <rect x={s.x - w} y={SURF - 6} width={w * 2} height={6} fill={col} opacity={s.up ? (p >= 1 ? 1 : 0) : p} />
              </g>
            );
          })}
          {/* tunnels */}
          {tunnels.map((t, i) => {
            const p = interpolate(frame, [t.from, t.from + 30], [0, 1], { ...clamp, easing: ease });
            const teal = t.style === "teal", col = TCOL[t.style];
            if (t.kind === "chamber") {
              const w = (t.x2 - t.x1) * p, y = ftY(t.ft) - t.h / 2, cx = (t.x1 + t.x2) / 2;
              return (
                <g key={i} opacity={p > 0 ? 1 : 0}>
                  <rect x={cx - w / 2 - 30} y={y - 30} width={w + 60} height={t.h + 60} fill={col} opacity={0.08} rx={30} />
                  <rect x={cx - w / 2 - 8} y={y - 8} width={w + 16} height={t.h + 16} fill="#4b5054" rx={10} />
                  <rect x={cx - w / 2} y={y} width={w} height={t.h} fill="#0d1318" rx={6} />
                  <rect x={cx - w / 2} y={y + t.h * 0.55} width={w} height={t.h * 0.3} fill={teal ? "url(#xsFlow)" : col} opacity={0.9} />
                </g>
              );
            }
            if (t.kind === "run") {
              const h = t.h ?? 34, y = ftY(t.ft) - h / 2, x2 = t.x1 + (t.x2 - t.x1) * p;
              return (
                <g key={i} opacity={p > 0 ? 1 : 0}>
                  <rect x={t.x1 - 8} y={y - 40} width={x2 - t.x1 + 16} height={h + 80} fill={col} opacity={0.07} rx={40} />
                  <rect x={t.x1} y={y - 7} width={x2 - t.x1} height={h + 14} fill="#4b5054" rx={h / 2 + 7} />
                  <rect x={t.x1} y={y} width={x2 - t.x1} height={h} rx={h / 2} fill={teal ? "url(#xsFlow)" : col} opacity={teal ? 1 : 0.8} />
                </g>
              );
            }
            const r = (t.r ?? 60) * (0.8 + 0.2 * p);
            return (
              <g key={i} opacity={p}>
                <circle cx={t.x} cy={ftY(t.ft)} r={r + 40} fill={col} opacity={0.08} />
                <circle cx={t.x} cy={ftY(t.ft)} r={r + 10} fill="#4b5054" />
                <circle cx={t.x} cy={ftY(t.ft)} r={r} fill={col} opacity={teal ? 0.55 + 0.15 * Math.sin(frame / 8) : 0.7} />
              </g>
            );
          })}
          {children}
        </svg>
        {callouts.map((c, i) => (
          <Leader key={i} ax={c.ax} ay={ftY(c.aFt)} lx={c.lx} ly={c.ly} label={c.label} sub={c.sub} from={c.from} side={c.side} />
        ))}
      </AbsoluteFill>
      <Finish />
      <div style={{ opacity: interpolate(frame, [sourceFrom, sourceFrom + 15], [0, 1], clamp) }}><Source text={source} /></div>
    </AbsoluteFill>
  );
};
