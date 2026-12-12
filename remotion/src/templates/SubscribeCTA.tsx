// Mid-video subscribe banner (owner request 2026-12-13, every episode from EP010). Layout after the Mixkit
// "YouTube channel banner with buttons" (302) template, rebuilt here in the TERRA look; the .mogrt itself needs
// Premiere. Rendered once with a transparent background to assets/subscribe_cta.webm (tools/make_cta.sh);
// rough_cut.py lays it over any beat tagged [CTA] and mixes assets/click.wav at CLICKS (seconds).
import React from "react";
import { AbsoluteFill, Composition, interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";
import { clamp, ease } from "./look";
import { theme } from "../theme";

export const CTA_W = 1000, CTA_H = 220, CTA_FRAMES = 150;   // 5 s at 30 fps
export const CLICKS = [1.4, 2.4];                            // subscribe, bell (keep in sync with rough_cut.py)
const RED = "#CC0000";

const Thumb: React.FC<{ on: boolean }> = ({ on }) => (
  <svg width={46} height={46} viewBox="0 0 24 24">
    <path d="M2 21h4V9H2v12zm20-11a2 2 0 0 0-2-2h-6.3l1-4.6v-.3c0-.4-.2-.8-.4-1.1L13.2 1 6.6 7.6C6.2 7.9 6 8.4 6 9v10a2 2 0 0 0 2 2h9c.8 0 1.5-.5 1.8-1.2l3-7.1c.1-.2.2-.5.2-.7v-2z"
      fill={on ? "#2E8CA3" : "#6b7680"} />
  </svg>
);

const Bell: React.FC<{ on: boolean }> = ({ on }) => (
  <svg width={46} height={46} viewBox="0 0 24 24">
    <path d="M12 22a2 2 0 0 0 2-2h-4a2 2 0 0 0 2 2zm6-6V11c0-3.1-1.6-5.6-4.5-6.3V4a1.5 1.5 0 0 0-3 0v.7C7.6 5.4 6 7.9 6 11v5l-2 2v1h16v-1l-2-2z"
      fill={on ? "#101720" : "none"} stroke="#101720" strokeWidth={on ? 0 : 1.8} />
  </svg>
);

const Cursor: React.FC = () => (
  <svg width={40} height={40} viewBox="0 0 24 24">
    <path d="M5 2l14 11-6.5.6 3.8 7.4-2.6 1.3-3.8-7.5L5 19z" fill="#fff" stroke="#000" strokeWidth={1.2} />
  </svg>
);

export const SubscribeCTA: React.FC = () => {
  const f = useCurrentFrame();
  const { fps } = useVideoConfig();
  const inS = spring({ frame: f, fps, config: { damping: 14 } });
  const out = interpolate(f, [126, 144], [1, 0], { ...clamp, easing: ease });
  const subbed = f >= CLICKS[0] * fps, rung = f >= CLICKS[1] * fps;
  // cursor path: off right -> subscribe button -> bell -> away
  const cx = interpolate(f, [15, 38, 52, 68, 100, 120], [1040, 745, 745, 898, 898, 1040], { ...clamp, easing: ease });
  const cy = interpolate(f, [15, 38, 52, 68, 100, 120], [230, 112, 112, 108, 108, 230], { ...clamp, easing: ease });
  const press = (t: number) => (Math.abs(f - t * fps) < 4 ? 0.88 : 1);
  return (
    <AbsoluteFill style={{ background: "transparent", fontFamily: theme.font }}>
      <div style={{ position: "absolute", left: 20, top: 40, width: 940, height: 150, borderRadius: 75, background: "#fff",
        boxShadow: "0 10px 40px rgba(0,0,0,0.35)", transform: `scale(${inS * out})`, transformOrigin: "120px 75px",
        display: "flex", alignItems: "center", padding: "0 34px", boxSizing: "border-box", gap: 22 }}>
        <div style={{ width: 96, height: 96, borderRadius: 48, background: theme.bg, display: "flex", alignItems: "center",
          justifyContent: "center", color: theme.sepia, fontWeight: 800, fontSize: 38, letterSpacing: 1 }}>TU</div>
        <div style={{ flex: 1, minWidth: 0 }}>
          <div style={{ fontSize: 40, fontWeight: 800, color: "#101720", letterSpacing: 0.5 }}>TERRA UNVEILED</div>
          <div style={{ fontSize: 26, color: "#5b6670", marginTop: 2 }}>@TerraUnveiledFilms</div>
        </div>
        <Thumb on={subbed} />
        <div style={{ transform: `scale(${press(CLICKS[0])})`, background: subbed ? "#e3e5e8" : RED, color: subbed ? "#30363d" : "#fff",
          fontWeight: 800, fontSize: 26, letterSpacing: 1, padding: "18px 30px", borderRadius: 40 }}>{subbed ? "SUBSCRIBED" : "SUBSCRIBE"}</div>
        <div style={{ transform: `scale(${press(CLICKS[1])}) rotate(${rung ? Math.sin((f - CLICKS[1] * fps) / 2) * 14 * Math.max(0, 1 - (f - CLICKS[1] * fps) / 20) : 0}deg)` }}>
          <Bell on={rung} />
        </div>
      </div>
      <div style={{ position: "absolute", left: cx, top: cy, opacity: out }}><Cursor /></div>
    </AbsoluteFill>
  );
};

export const SubscribeCTAComp: React.FC = () => (
  <Composition id="subscribe-cta" component={SubscribeCTA} durationInFrames={CTA_FRAMES} fps={30} width={CTA_W} height={CTA_H} />
);
