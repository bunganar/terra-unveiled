// Template cards in the series look, reused by batch episodes: Quote, Stat, ListCard, Bars, Chain, DateCard.
// Every number on screen needs a source line (prop `source`).
import React from "react";
import { AbsoluteFill, interpolate, useCurrentFrame } from "remotion";
import { Finish, Source, clamp, ease, usePush } from "./look";
import { theme } from "../theme";

const T: React.CSSProperties = { fontFamily: theme.font, color: theme.white };
const fade = (f: number, from: number, len = 18) => interpolate(f, [from, from + len], [0, 1], { ...clamp, easing: ease });
export const Shell: React.FC<{ children: React.ReactNode; source: string; push?: number; haze?: string }> = ({ children, source, push = 1.05, haze }) => (
  <AbsoluteFill style={{ background: theme.bg, ...T }}>
    <AbsoluteFill style={{ transform: `scale(${usePush(push)})` }}>{children}</AbsoluteFill>
    <Finish haze={haze} />
    <Source text={source} />
  </AbsoluteFill>
);

export const Quote: React.FC<{ text: string; who: string; kicker?: string; source: string; sepia?: boolean }> = ({ text, who, kicker, source, sepia }) => {
  const f = useCurrentFrame();
  const c = sepia ? theme.sepia : theme.teal;
  return (
    <Shell source={source} haze={sepia ? theme.sepia : undefined}>
      {kicker ? <div style={{ position: "absolute", left: 200, top: 220, fontSize: 30, letterSpacing: 6, color: c, opacity: fade(f, 5) }}>{kicker}</div> : null}
      <div style={{ position: "absolute", left: 200, top: 290, width: 1450, fontSize: 64, fontWeight: 700, lineHeight: 1.25, opacity: fade(f, 12, 30) }}>
        <span style={{ color: c }}>“</span>{text}<span style={{ color: c }}>”</span></div>
      <div style={{ position: "absolute", left: 200, top: 800, fontSize: 38, color: theme.dim, opacity: fade(f, 45) }}>— {who}</div>
    </Shell>
  );
};

export const Stat: React.FC<{ big: string; label: string; sub?: string; source: string; color?: string }> = ({ big, label, sub, source, color = theme.teal }) => {
  const f = useCurrentFrame();
  return (
    <Shell source={source}>
      <div style={{ position: "absolute", left: 170, top: 300, fontSize: 190, fontWeight: 800, color, opacity: fade(f, 8), transform: `translateY(${(1 - fade(f, 8)) * 20}px)` }}>{big}</div>
      <div style={{ position: "absolute", left: 180, top: 560, fontSize: 60, fontWeight: 700, opacity: fade(f, 30) }}>{label}</div>
      {sub ? <div style={{ position: "absolute", left: 180, top: 650, fontSize: 40, color: theme.dim, opacity: fade(f, 45) }}>{sub}</div> : null}
    </Shell>
  );
};

export const ListCard: React.FC<{ kicker?: string; title: string; items: string[]; source: string; strike?: number[]; step?: number }> = ({ kicker, title, items, source, strike = [], step = 30 }) => {
  const f = useCurrentFrame();
  return (
    <Shell source={source}>
      {kicker ? <div style={{ position: "absolute", left: 170, top: 170, fontSize: 30, letterSpacing: 6, color: theme.sepia, opacity: fade(f, 5) }}>{kicker}</div> : null}
      <div style={{ position: "absolute", left: 170, top: 220, fontSize: 74, fontWeight: 800, opacity: fade(f, 10) }}>{title}</div>
      {items.map((it, i) => (
        <div key={it} style={{ position: "absolute", left: 180, top: 400 + i * 105, fontSize: 50, opacity: fade(f, 30 + i * step) }}>
          <span style={{ color: theme.teal }}>— </span>{it}
          {strike.includes(i) ? <div style={{ position: "absolute", left: 0, top: 34, height: 6, width: 1300 * fade(f, 60 + i * step, 25), background: "#c0452b" }} /> : null}
        </div>))}
    </Shell>
  );
};

export const Bars: React.FC<{ title: string; bars: { label: string; value: number; text: string; color?: string }[]; source: string; vertical?: boolean }> = ({ title, bars, source }) => {
  const f = useCurrentFrame();
  const max = Math.max(...bars.map((b) => b.value));
  return (
    <Shell source={source}>
      <div style={{ position: "absolute", left: 170, top: 150, fontSize: 58, fontWeight: 800, opacity: fade(f, 5) }}>{title}</div>
      {bars.map((b, i) => {
        const p = interpolate(f, [20 + i * 35, 80 + i * 35], [0, 1], { ...clamp, easing: ease });
        const y = 330 + i * Math.min(170, 560 / bars.length);
        return (
          <div key={b.label}>
            <div style={{ position: "absolute", left: 170, top: y, fontSize: 38, color: theme.dim, opacity: p }}>{b.label}</div>
            <div style={{ position: "absolute", left: 170, top: y + 56, height: 60, width: 1250 * (b.value / max) * p, background: b.color ?? theme.teal }} />
            <div style={{ position: "absolute", left: 195 + 1250 * (b.value / max) * p, top: y + 58, fontSize: 52, fontWeight: 800, opacity: p }}>{b.text}</div>
          </div>
        );
      })}
    </Shell>
  );
};

export const Chain: React.FC<{ steps: string[]; source: string; upTo?: number }> = ({ steps, source, upTo }) => {
  const f = useCurrentFrame();
  const n = upTo ?? steps.length;
  return (
    <Shell source={source}>
      {steps.slice(0, n).map((s, i) => {
        const x = 120 + (i % 3) * 590, y = 260 + Math.floor(i / 3) * 330;
        const p = fade(f, 15 + i * 35);
        return (
          <div key={s} style={{ position: "absolute", left: x, top: y, width: 470, height: 200, border: `2px solid ${i === n - 1 ? theme.teal : theme.grey}`,
            background: "rgba(255,255,255,0.03)", opacity: p, display: "flex", alignItems: "center", justifyContent: "center", textAlign: "center",
            fontSize: 44, fontWeight: 700, padding: 20, boxSizing: "border-box" }}>{s}{i < n - 1 ? <span style={{ position: "absolute", right: -80, fontSize: 60, color: theme.teal }}>→</span> : null}</div>
        );
      })}
    </Shell>
  );
};

export const DateCard: React.FC<{ date: string; title: string; sub?: string; source: string }> = ({ date, title, sub, source }) => {
  const f = useCurrentFrame();
  return (
    <Shell source={source} haze={theme.sepia}>
      <div style={{ position: "absolute", left: 170, top: 300, fontSize: 40, letterSpacing: 6, color: theme.sepia, opacity: fade(f, 5) }}>{date}</div>
      <div style={{ position: "absolute", left: 170, top: 370, fontSize: 96, fontWeight: 800, width: 1500, opacity: fade(f, 15) }}>{title}</div>
      {sub ? <div style={{ position: "absolute", left: 175, top: 600, fontSize: 44, color: theme.dim, opacity: fade(f, 40) }}>{sub}</div> : null}
    </Shell>
  );
};
