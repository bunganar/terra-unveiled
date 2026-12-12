// EP010 Chicxulub: 2D scenes, one composition per beat (lengths from durations.json, rewritten on Colab from the real
// VO). Facts: episodes/ep010/research.md (LPI Chicxulub pages, Alvarez 1980, Schulte 2010, Expedition 364, 2024-2026 papers).
import React from "react";
import { Composition, Folder, interpolate, useCurrentFrame } from "remotion";
import { TitleCard } from "../templates/Graphics";
import { Bars, Chain, DateCard, ListCard, Shell, Stat } from "../templates/Cards";
import { MapScene, type LngLat, type MapLine } from "../MapScene";
import { clamp, ease } from "../templates/look";
import { theme } from "../theme";
import Dj from "./durations.json";

const D = Dj as Record<string, number>;
const base = { fps: 30, width: 1920, height: 1080 } as const;
const fade = (f: number, from: number, len = 18) => interpolate(f, [from, from + len], [0, 1], { ...clamp, easing: ease });
const SCHEM = "Schematic, not to scale";
const S = {
  h: "Source: Lunar and Planetary Institute, K-T boundary history",
  d: "Source: Lunar and Planetary Institute, Discovering the impact site",
  r: "Source: Lunar and Planetary Institute, Regional effects",
  g: "Source: Lunar and Planetary Institute, Global effects",
  alv: "Source: Alvarez et al. 1980, Science 208",
  sch: "Source: Schulte et al. 2010, Science 327",
  exp: "Source: ECORD/IODP-ICDP Expedition 364",
  mor: "Source: Morgan et al. 2016, Science 354",
  col: "Source: Collins et al. 2020, Nature Communications 11",
  fg: "Source: Fischer-Gödde et al. 2024, Science 385",
  sul: "Source: Nature Communications, 2025 (impact sulfur)",
  hyd: "Source: Communications Earth & Environment, 2026",
};
const IMPACT: LngLat = [-89.5, 21.3];          // approximate crater centre, offshore of Chicxulub Puerto

// Circle as a map line (km radius), for blast rings and the buried rim.
const ring = (id: string, km: number, from: number, color: string, arc = [0, 360], dashed = false): MapLine => {
  const pts: LngLat[] = [];
  for (let a = arc[0]; a <= arc[1]; a += 4) {
    const r = (a * Math.PI) / 180;
    const dLat = (km / 111) * Math.cos(r);
    const dLng = (km / (111 * Math.cos((IMPACT[1] * Math.PI) / 180))) * Math.sin(r);
    pts.push([IMPACT[0] + dLng, IMPACT[1] + dLat]);
  }
  return { id, coords: pts, color, dashed, from, to: from + 40 };
};

const Grain: React.FC<{ x: number; shocked?: boolean; from: number }> = ({ x, shocked, from }) => {
  const f = useCurrentFrame();
  const o = fade(f, from);
  const lines = shocked ? fade(f, from + 30, 40) : 0;
  const grain = `M ${x - 170} 540 L ${x - 60} 380 L ${x + 120} 400 L ${x + 180} 560 L ${x + 60} 700 L ${x - 120} 680 Z`;
  return (
    <g opacity={o}>
      <clipPath id={`g${x}`}><path d={grain} /></clipPath>
      <path d={`M ${x - 170} 540 L ${x - 60} 380 L ${x + 120} 400 L ${x + 180} 560 L ${x + 60} 700 L ${x - 120} 680 Z`}
        fill="#3a4a56" stroke={theme.white} strokeWidth={3} />
      <g clipPath={`url(#g${x})`}>{shocked ? [0, 1, 2, 3, 4, 5].map((i) => (
        <line key={i} x1={x - 150 + i * 50} y1={420 + i * 4} x2={x - 230 + i * 50 + 300 * lines} y2={700 - 280 * (1 - lines) + i * 4}
          stroke={theme.sepia} strokeWidth={4} opacity={0.9} />)) : null}</g>
      <text x={x} y={790} fill={theme.white} fontSize={40} fontWeight={600} textAnchor="middle">{shocked ? "Shocked quartz" : "Unshocked quartz"}</text>
      <text x={x} y={845} fill={theme.dim} fontSize={30} textAnchor="middle">{shocked ? "planar features: crystal turned to glass" : "a normal grain"}</text>
    </g>
  );
};

const Quartz: React.FC = () => (
  <Shell source={`${SCHEM}. ${S.d}`}>
    <svg width={1920} height={1080} style={{ position: "absolute" }}>
      <Grain x={560} from={5} />
      <Grain x={1360} shocked from={25} />
    </svg>
  </Shell>
);

const Label: React.FC<{ x: number; y: number; t: string; sub?: string; from: number; anchor?: "start" | "middle" | "end"; gold?: boolean }> = ({ x, y, t, sub, from, anchor = "start", gold }) => {
  const f = useCurrentFrame();
  return (
    <g opacity={fade(f, from)}>
      <text x={x} y={y} fill={gold ? theme.sepia : theme.white} fontSize={40} fontWeight={600} textAnchor={anchor}>{t}</text>
      {sub ? <text x={x} y={y + 46} fill={theme.dim} fontSize={30} textAnchor={anchor}>{sub}</text> : null}
    </g>
  );
};

const Borehole: React.FC = () => {
  const f = useCurrentFrame();
  const drill = interpolate(f, [10, 70], [300, 900], { ...clamp, easing: ease });
  return (
    <Shell source={`${SCHEM}. ${S.d}`}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={0} y={300} width={1920} height={260} fill="#5b4f3e" />
        <rect x={0} y={560} width={1920} height={520} fill="#3b3530" />
        <rect x={946} y={300} width={28} height={drill - 300} fill={theme.white} opacity={0.85} />
        <circle cx={960} cy={780} r={16} fill={theme.sepia} opacity={fade(f, 70)} />
        <circle cx={960} cy={860} r={16} fill={theme.sepia} opacity={fade(f, 85)} />
      <Label x={960} y={240} t="Yucatán-6 exploration well (PEMEX)" from={5} anchor="middle" />
      <Label x={1010} y={790} t="1.2 km: shocked quartz, shocked feldspar" from={75} gold />
      <Label x={1010} y={880} t="1.3 km: impact melt rock" sub="not a volcano: an impact crater" from={90} gold />
      </svg>
    </Shell>
  );
};

const Angle: React.FC = () => {
  const f = useCurrentFrame();
  const t = interpolate(f, [15, 75], [0, 1], { ...clamp, easing: ease });
  const x = 1500 - 560 * t, y = 160 + 560 * t;
  return (
    <Shell source={`${SCHEM}. ${S.col}`}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <rect x={0} y={720} width={1920} height={360} fill="#2c2721" />
        <line x1={1500} y1={160} x2={940} y2={720} stroke={theme.sepia} strokeWidth={4} strokeDasharray="14 12" opacity={0.6} />
        <circle cx={x} cy={y} r={26} fill={theme.sepia} />
        <path d="M 1100 720 A 160 160 0 0 0 1053 607" stroke={theme.white} strokeWidth={4} fill="none" opacity={fade(f, 60)} />
        <line x1={940} y1={720} x2={1400} y2={720} stroke={theme.white} strokeWidth={2} opacity={0.4} />
      <Label x={1130} y={660} t="45–60°" sub="steep, from the northeast" from={60} gold />
      <Label x={140} y={900} t="A low angle (below 30°) is ruled out" from={90} />
      </svg>
    </Shell>
  );
};

const PeakRing: React.FC<{ porous?: boolean }> = ({ porous }) => {
  const f = useCurrentFrame();
  const g = fade(f, 10, 40);
  return (
    <Shell source={`${SCHEM}. ${S.mor}`}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 0 560 L 200 560 Q 360 520 460 600 Q 760 760 960 760 Q 1160 760 1460 600 Q 1560 520 1720 560 L 1920 560 L 1920 1080 L 0 1080 Z" fill="#3b3530" />
        <path d={`M 560 ${720 - 90 * g} Q 640 ${640 - 90 * g} 720 ${720 - 60 * g} L 720 820 L 560 820 Z`} fill={theme.sepia} opacity={0.85} />
        <path d={`M 1200 ${720 - 60 * g} Q 1280 ${640 - 90 * g} 1360 ${720 - 90 * g} L 1360 820 L 1200 820 Z`} fill={theme.sepia} opacity={0.85} />
        <line x1={640} y1={300} x2={640} y2={760} stroke={theme.white} strokeWidth={6} opacity={fade(f, 40)} />
        {porous ? [0, 1, 2, 3, 4, 5, 6].map((i) => <circle key={i} cx={600 + (i % 3) * 30} cy={680 + i * 14} r={5} fill={theme.bg} opacity={fade(f, 30)} />) : null}
      <Label x={640} y={260} t="Expedition 364 drill site" from={40} anchor="middle" />
      <Label x={1240} y={460} t="Peak ring" sub="uplifted, shocked granite-type rock" from={55} gold />
      <Label x={140} y={960} t="The only unequivocal peak ring known on Earth" from={80} />
      </svg>
    </Shell>
  );
};

const gulf = { basemap: "pd-vector" as const, lines: [] as MapLine[] };

const C: [string, React.FC][] = [
  ["b3", () => <Stat big="75%" label="of species gone" sub="and more than 90% of ocean plankton · 66 million years ago" source={S.h} />],
  ["b5", () => <ListCard kicker="THREE QUESTIONS" title="The buried ring" step={45} source={S.h} items={["How do you find a crater nobody can see?", "What did it do in the first hours?", "What finally ended the age of dinosaurs?"]} />],
  ["b6", () => <TitleCard kicker="TERRA UNVEILED" title="THE BURIED RING" sub="Chicxulub, 66 million years ago" />],
  ["b7a", () => <ListCard kicker="THE LOST WORLD" title="Before the boundary" source={S.h} items={["Dinosaurs on land", "Plesiosaurs in the seas, up to 13 m", "Plankton: the base of the ocean food chain"]} />],
  ["b8", () => <Bars title="Iridium at the boundary, times the normal level" source={S.alv} bars={[{ label: "Italy", value: 30, text: "about 30×" }, { label: "Denmark", value: 160, text: "about 160×", color: theme.sepia }, { label: "New Zealand", value: 20, text: "about 20×" }]} />],
  ["b10", () => <ListCard kicker="ALVAREZ ET AL., 1980" title="A large asteroid hit the Earth" source={S.alv} items={["Dust in the stratosphere for years", "Darkness: photosynthesis stops", "Estimated size: 10 ± 4 km (about 6 miles)"]} />],
  ["b13", () => <MapScene {...gulf} center={[-88, 27]} zoom={3.7} title="Thicker means closer" source={`${S.d}. Locations approximate`}
    pins={[{ coord: [-104.5, 37.1], label: "Colorado / New Mexico", sub: "about 1 cm", from: 15 }, { coord: [-72.6, 18.4], label: "Beloc, Haiti", sub: "about 0.5 m", from: 45, color: theme.sepia }]} />],
  ["b14b", () => <Bars title="Thickness of the impact debris layer" source={S.d} bars={[{ label: "Colorado / New Mexico", value: 1, text: "about 1 cm", color: theme.grey }, { label: "Beloc, Haiti", value: 46, text: "about 46 cm", color: theme.sepia }]} />],
  ["b15", () => <ListCard kicker="HAITI, FEBRUARY 1990" title="Debris from an impact" source={S.d} items={["Glass beads: melted rock, quenched in the air", "Shocked quartz: made only by an impact", "Thick deposit: the crater was near"]} />],
  ["b15a", () => <ListCard kicker="THE GLASS BEADS" title="What they revealed" source={S.d} strike={[0]} items={["An impact into oceanic crust?", "Size: about 1 mm, some up to 10 mm", "Chemistry: continental crust"]} />],
  ["b15b", Quartz],
  ["b17", Borehole],
  ["b18", () => <DateCard date="1991" title="Chicxulub: an impact crater" sub="Lunar and Planetary Science Conference · Hildebrand et al., Geology" source={S.d} />],
  ["b20", () => <ListCard kicker="KRING & BOYNTON, NATURE, 1992" title="Haiti glass = Chicxulub melt rock" source={S.d} items={["Same chemistry", "Same age: exactly at the boundary"]} />],
  ["b20b", () => <MapScene {...gulf} center={[-89.6, 21.0]} zoom={6.4} title="A ring of cenotes outlines the crater" source={`${SCHEM}. ${S.d}. Rim drawn approximately (about 180 km wide)`}
    lines={[ring("rim", 90, 10, theme.white, [0, 360], true), ring("cenotes", 88, 50, theme.teal, [95, 265])]}
    pins={[{ coord: [-89.62, 20.97], label: "Mérida", from: 30, side: "left" }, { coord: [-89.66, 21.28], label: "Progreso", from: 40 }]} />],
  ["b22", () => <Stat big="100,000,000" label="megatons of TNT" sub="estimated energy of the impact" source={S.d} color={theme.sepia} />],
  ["b22a", () => <Stat big="about 10 km" label="estimated width of the asteroid" sub="about 6 miles, ± 4 km" source={S.alv} />],
  ["b22b", () => <Stat big="10,000+ km³" label="of debris thrown out of the crater" sub="breccias once called volcanic, across the Yucatán" source={S.d} />],
  ["b24", () => <MapScene {...gulf} center={[-89.5, 23]} zoom={3.2} title="Air-blast damage, estimated range" source={`${S.r}. Rings approximate`}
    lines={[ring("b900", 900, 10, theme.sepia), ring("b1500", 1500, 40, theme.white), ring("b1800", 1800, 70, theme.teal, [0, 360], true)]}
    pins={[{ coord: IMPACT, label: "Chicxulub", sub: "900 · 1,500 · 1,800 km", from: 5, color: theme.sepia }]} />],
  ["b26", Angle],
  ["b26b", () => <ListCard kicker="ABOVE THE ATMOSPHERE" title="Debris around the world" source={S.g} items={["Molten rock thrown above the atmosphere", "Glass beads fell back within hours to days", "Near the crater: rubble several hundred meters deep"]} />],
  ["b28", () => <MapScene {...gulf} center={[-92, 24]} zoom={4.4} title="Tsunami, estimated" source={`${S.r}. Locations approximate`}
    lines={[ring("w1", 500, 10, theme.teal, [180, 360]), ring("w2", 1000, 35, theme.teal, [180, 360], true)]}
    pins={[{ coord: IMPACT, label: "Chicxulub", from: 5, color: theme.sepia }, { coord: [-97.9, 23.5], label: "Gulf coast of Mexico", sub: "50–150 m, maybe up to 300 m", from: 40, side: "left" }, { coord: [-93.5, 30.0], label: "U.S. Gulf coast", sub: "may have reached 100+ km inland", from: 60 }]} />],
  ["b31", () => <Stat big="50–300 m" label="of impact debris, Campeche Bank" sub="350–600 km from the impact, logged in boreholes" source={S.r} />],
  ["b32", () => <ListCard kicker="WHAT ENDED THE AGE OF DINOSAURS?" title="Choose" step={45} source={S.sch} items={["A · The blast and the fires", "B · The tsunamis", "C · The darkness"]} />],
  ["b35", () => <ListCard kicker="SCHULTE ET AL., 2010 · 41 AUTHORS" title="C · Darkness and cooling" source={S.sch} strike={[0, 1]} items={["A · The blast and the fires", "B · The tsunamis", "C · One layer worldwide, at the moment extinctions begin"]} />],
  ["b37", () => <ListCard kicker="THE TARGET ROCK" title="Why the place mattered" source={S.g} items={["Thick anhydrite (calcium sulfate)", "Sulfur vapor into the stratosphere", "Sulfuric acid rain: probably 5–10 years"]} />],
  ["b39", () => <ListCard kicker="ALSO AT THAT TIME" title="Volcanoes in India" source={S.sch} items={["Deccan volcanism, still studied", "The review: the impact was the trigger"]} />],
  ["b40a", () => <ListCard kicker="EARLY 1990s" title="What we knew" source={S.d} strike={[]} items={["Found: the crater", "Known: the first hours", "Still open: what is inside the ring"]} />],
  ["b42", () => <DateCard date="2016" title="IODP-ICDP Expedition 364" sub="April 5 – May 31 · cores to about 1,500 m below the sea floor · co-chiefs Joanna Morgan, Sean Gulick" source={S.exp} />],
  ["b43", () => <PeakRing />],
  ["b44a", () => <PeakRing porous />],
  ["b46", () => <ListCard kicker="LATEST · 2024" title="Where the asteroid came from" source={S.fg} items={["Ruthenium isotopes in the boundary layer", "A carbonaceous asteroid", "Formed beyond the orbit of Jupiter"]} />],
  ["b47", () => <Bars title="Sulfur from the impact" source={S.sul} bars={[{ label: "Earlier models", value: 5, text: "about 5× higher", color: theme.grey }, { label: "Measured (2025)", value: 1, text: "67 ± 39 billion tonnes", color: theme.sepia }]} />],
  ["b48a", () => <Stat big="8+ million years" label="of hot water circulating in the crater" sub="at least; about 4 times longer than earlier estimates" source={S.hyd} />],
  ["b51", () => <Chain steps={["Iridium in Italy, 1980", "Thick layer in Haiti, 1990", "Borehole Yucatán-6", "Crater named, 1991", "Drilled, 2016", "Origin found, 2024"]} source={`${S.alv}; ${S.d}; ${S.exp}; ${S.fg}`} />],
];

export const Ep010Scenes: React.FC = () => (
  <Folder name="ep010">
    {C.map(([id, comp]) => <Composition key={id} id={`ep010-${id}`} component={comp} durationInFrames={Math.max(30, D[id] ?? 300)} {...base} />)}
  </Folder>
);
