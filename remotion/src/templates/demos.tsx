// Template compositions with example props. Facts from episodes/ep001/research.md only.
import React from "react";
import { Composition, Folder } from "remotion";
import { FPS, H, W } from "../theme";
import { ArchiveParallax, CostChart, CrossSection, LowerThird, RouteMap, ScaleCompare, Timeline, TitleCard } from "./index";
import type { CrossSectionProps } from "./CrossSection";

// EP001 example: City Water Tunnel No. 3, Manhattan section (DEP 10-45, 2010: 8.5 mi, 10 shafts, average depth 540 ft).
export const wt3Section: CrossSectionProps = {
  maxFt: 900,
  ticks: [0, 250, 540, 800],
  layers: [{ fromFt: 0, toFt: 60, kind: "soil" }, { fromFt: 60, toFt: 900, kind: "rock" }],
  shafts: [{ x: 560, toFt: 540, from: 30 }, { x: 1180, toFt: 540, from: 38 }, { x: 1700, toFt: 540, from: 46 }],
  tunnels: [{ kind: "run", x1: 300, x2: 1820, ft: 540, h: 36, style: "teal", from: 78 }],
  callouts: [
    { ax: 560, aFt: 250, lx: 640, ly: 440, label: "Supply shafts", sub: "10 on the Manhattan section", from: 70 },
    { ax: 900, aFt: 540, lx: 980, ly: 840, label: "City Water Tunnel No. 3", sub: "average depth 540 ft", from: 112 },
  ],
  city: true,
  source: "Schematic, not to scale. Source: NYC DEP press release 10-45 (2010)",
};

const s = (sec: number) => Math.round(sec * FPS);
const base = { fps: FPS, width: W, height: H } as const;

export const TemplateDemos: React.FC = () => (
  <Folder name="templates">
    <Composition id="tpl-cross-section-wt3" component={CrossSection} durationInFrames={s(6)} {...base} defaultProps={wt3Section} />
    {/* Public-domain basemap test: pins only (dam locations), no route line drawn. */}
    <Composition id="tpl-route-map-usgs" component={RouteMap} durationInFrames={s(6)} {...base}
      defaultProps={{ basemap: "usgs-imagery", center: [-112.6, 36.45], zoom: 7.2, lines: [], title: "The Colorado River",
        pins: [{ coord: [-111.484, 36.937], label: "Glen Canyon Dam", sub: "Lake Powell", from: 15 },
               { coord: [-114.737, 36.016], label: "Hoover Dam", sub: "Lake Mead", from: 35, side: "left" }],
        source: "Map test" }} />
    <Composition id="tpl-route-map-relief" component={RouteMap} durationInFrames={s(6)} {...base}
      defaultProps={{ basemap: "usgs-relief", center: [-112.6, 36.45], zoom: 7.2, lines: [], title: "The Colorado River",
        pins: [{ coord: [-111.484, 36.937], label: "Glen Canyon Dam", sub: "Lake Powell", from: 15 },
               { coord: [-114.737, 36.016], label: "Hoover Dam", sub: "Lake Mead", from: 35, side: "left" }],
        source: "Map test" }} />
    <Composition id="tpl-route-map-pd" component={RouteMap} durationInFrames={s(6)} {...base}
      defaultProps={{ basemap: "pd-vector", center: [148.4, -36.3], zoom: 6.3, lines: [], title: "Snowy Mountains",
        pins: [{ coord: [149.13, -35.28], label: "Canberra", from: 15 }, { coord: [151.21, -33.87], label: "Sydney", from: 25 },
               { coord: [144.96, -37.81], label: "Melbourne", from: 35, side: "left" }],
        source: "Map test" }} />
    <Composition id="tpl-timeline" component={Timeline} durationInFrames={s(8)} {...base}
      defaultProps={{ title: "The moving deadline", source: "Sources: NYC Mayor's Office 1998; NYC DEP 2001, 2013; Gothamist 2021; DEP testimony 2024",
        events: [{ year: "1970", text: "construction starts" }, { year: "1998", text: "Stage 1 in service" }, { year: "2008", text: "promised", promise: true },
          { year: "2013", text: "Manhattan in service" }, { year: "2020", text: "promised", promise: true }, { year: "2032", text: "current target", now: true }] }} />
    <Composition id="tpl-cost-chart" component={CostChart} durationInFrames={s(7)} {...base}
      defaultProps={{ title: "What it cost", source: "Sources: NYC Mayor's Office 1998; NYC DEP 2013",
        bars: [{ label: "Stage 1", value: 1, text: "$1 billion", color: "sepia" }, { label: "Committed by the Bloomberg administration", value: 4.5, text: "$4.5 billion", color: "teal" }] }} />
    <Composition id="tpl-scale-compare" component={ScaleCompare} durationInFrames={s(7)} {...base}
      defaultProps={{ direction: "down", title: "How deep", source: "Sources: NYC DEP 2010; Gothamist 2021",
        items: [{ label: "Manhattan section", sub: "average 540 ft", value: 540, color: "teal" }, { label: "Queens shafts", sub: "more than 600 ft", value: 600, color: "grey" }] }} />
    <Composition id="tpl-lower-third" component={LowerThird} durationInFrames={s(5)} {...base}
      defaultProps={{ label: "Hillview Reservoir", sub: "Yonkers, New York", accent: "teal" }} />
    <Composition id="tpl-title-card" component={TitleCard} durationInFrames={s(5)} {...base}
      defaultProps={{ kicker: "The Last Shift", title: "THE RACE UNDER MANHATTAN", sub: "City Water Tunnel No. 3" }} />
    <Composition id="tpl-archive-parallax" component={ArchiveParallax} durationInFrames={s(6)} {...base}
      defaultProps={{ src: "archive/S13_haer_kensico.jpg", focusX: 50, focusY: 55, sepia: true, caption: "Kensico Dam",
        credit: "HAER, Library of Congress (David W. Haas, 2001)" }} />
  </Folder>
);
