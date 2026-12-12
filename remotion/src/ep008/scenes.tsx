// EP008 Elwha dam removal: 2D/3D scenes, one composition per beat (lengths from durations.json, rewritten on Colab from
// the real VO). Facts: episodes/ep008/research.md (National Park Service). Model: tools/sculta/ep008_glines.sculta.
import React from "react";
import { Composition, Folder, interpolate, useCurrentFrame } from "remotion";
import { Timeline, TitleCard } from "../templates/Graphics";
import { Bars, Chain, DateCard, ListCard, Shell, Stat } from "../templates/Cards";
import { MapScene } from "../MapScene";
import { Model3D, type Model3DProps } from "../templates/Model3D";
import { Leader, clamp, ease } from "../templates/look";
import { theme } from "../theme";
import Dj from "./durations.json";

const D = Dj as Record<string, number>;
const base = { fps: 30, width: 1920, height: 1080 } as const;
const fade = (f: number, from: number, len = 18) => interpolate(f, [from, from + len], [0, 1], { ...clamp, easing: ease });
const SCHEM = "Schematic, not to scale";
const S = {
  h: "Source: National Park Service, History of the Elwha",
  r: "Source: National Park Service, Elwha River Restoration",
  d: "Source: National Park Service, Dam Removal",
  c: "Source: National Park Service, Restoration and Current Research",
};
const glines = (p: Partial<Model3DProps>): Model3DProps => ({ file: "ep008/glines.glb", target: [0, 32, 0],
  orbit: { from: -0.35, to: 0.25, dist: [190, 160], height: 10 }, source: `${SCHEM}. ${S.d}`, ...p });

const Ladder: React.FC<{ miles?: boolean }> = ({ miles }) => {
  const f = useCurrentFrame();
  const swim = interpolate(f, [10, 70], [200, 760], { ...clamp, easing: ease });
  return (
    <Shell source={`${SCHEM}. ${S.h}`}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 0 760 L 1920 760 L 1920 1080 L 0 1080 Z" fill="#2c2721" />
        <rect x={0} y={640} width={860} height={120} fill="#1d5c63" opacity={0.75} />
        <rect x={860} y={300} width={140} height={460} fill="#8f8f8a" />
        <rect x={1000} y={360} width={920} height={400} fill="#1d5c63" opacity={0.75} />
        {miles ? <>
          <rect x={0} y={800} width={360} height={30} fill={theme.teal} opacity={fade(f, 20)} />
          <rect x={360} y={800} width={1560} height={30} fill={theme.grey} opacity={fade(f, 40)} />
        </> : null}
        <path d={`M ${swim} 700 l 60 -18 l 0 36 Z M ${swim + 60} 700 l 30 -14 l 0 28 Z`} fill={theme.sepia} />
      </svg>
      <Leader ax={930} ay={330} lx={1080} ly={200} label="No fish passage" sub="no ladder, no way past" from={40} />
      {miles ? <Leader ax={180} ay={815} lx={260} ly={910} label="5 miles open to salmon" sub="from the river mouth to the lower dam" from={50} /> : null}
    </Shell>
  );
};

const Sediment: React.FC = () => {
  const f = useCurrentFrame();
  const pile = fade(f, 10, 90);
  return (
    <Shell source={`${SCHEM}. ${S.h}`}>
      <svg width={1920} height={1080} style={{ position: "absolute" }}>
        <path d="M 0 760 L 1920 760 L 1920 1080 L 0 1080 Z" fill="#2c2721" />
        <rect x={0} y={420} width={860} height={340} fill="#1d5c63" opacity={0.7} />
        <path d={`M 0 760 L 0 ${760 - 260 * pile} Q 600 ${760 - 230 * pile} 860 ${760 - 120 * pile} L 860 760 Z`} fill="#8a7650" />
        <rect x={860} y={380} width={140} height={380} fill="#8f8f8a" />
        <path d={`M 1000 700 Q 1400 ${700 + 30 * pile} 1920 ${700 + 50 * pile} L 1920 760 L 1000 760 Z`} fill="#1d5c63" opacity={0.7} />
      </svg>
      <Leader ax={400} ay={640} lx={300} ly={230} label="Sediment trapped" sub="sand and gravel held behind the dam" from={40} />
      <Leader ax={1500} ay={740} lx={1150} ly={230} label="Downstream" sub="banks erode, spawning gravel lost" from={80} />
    </Shell>
  );
};

const ElwhaSteps: React.FC = () => (
  <ListCard kicker="ELWHA DAM, 2011" title="Taking out the lower dam" source={S.d}
    items={["Reservoir lowered about 15 ft (from June 1)", "Diversion channel through the spillway", "Cofferdams keep the work dry", "Concrete removed; channel restored"]} step={35} />
);

const map = (park?: boolean) => ({
  basemap: "usgs-imagery" as const, center: [-123.57, 48.05] as [number, number], zoom: park ? 9.6 : 10.4, lines: [],
  title: park ? "Olympic National Park" : "The Elwha River", source: `${S.h}. Locations approximate`,
  pins: [{ coord: [-123.43, 48.118] as [number, number], label: "Port Angeles", from: 10 },
    { coord: [-123.555, 48.098] as [number, number], label: "Elwha Dam site", sub: "1913", from: 30, side: "left" as const },
    { coord: [-123.6, 48.0] as [number, number], label: "Glines Canyon Dam site", sub: "1927 · 8 miles upstream", from: 50 }],
});

const C: [string, React.FC][] = [
  ["b3", () => <Ladder />],
  ["b5", () => <TitleCard kicker="The Last Shift" title="UNDAMMED" sub="The Elwha River, 1910 to today" />],
  ["b7", () => <ListCard kicker="TEN RUNS OF SEA-RUN FISH" title="All five Pacific salmon" source={S.h} items={["Chinook · coho · pink · chum · sockeye", "Winter and summer steelhead", "Bull trout · Dolly Varden · sea-run cutthroat"]} />],
  ["b9", () => <DateCard date="1910" title="The Olympic Power Company" sub="Thomas Aldwell, with Chicago investors" source={S.h} />],
  ["b10", () => <MapScene {...map()} />],
  ["b13", () => <Ladder miles />],
  ["b14", () => <Bars title="River open to returning salmon" source={`${S.h}; ${S.c}`} bars={[{ label: "With the dams", value: 5, text: "5 miles", color: theme.sepia }, { label: "After removal", value: 70, text: "more than 70 miles" }]} />],
  ["b16", Sediment],
  ["b18", () => <MapScene {...map(true)} />],
  ["b20", () => <DateCard date="1992" title="Elwha River Ecosystem and Fisheries Restoration Act" sub="Public Law 102-495: acquire both dams, restore the river" source={S.h} />],
  ["b22", () => <Timeline title="From law to removal" source={S.r} events={[{ year: "1992", text: "Act of Congress" }, { year: "2008", text: "water plants begin" }, { year: "2011", text: "removal begins", now: true }]} />],
  ["b23", () => <ListCard kicker="BEFORE ANY CONCRETE CAME DOWN" title="Protect the town's water" source={S.d} items={["Two water treatment facilities: $79 million", "149 jobs", "Finished April 2010, 10 months early"]} />],
  ["b26", ElwhaSteps],
  ["b28", () => <Model3D {...glines({ kicker: "GLINES CANYON DAM", label: "First 17 ft: hydraulic hammers", sub: "from barges on Lake Mills" })} />],
  ["b29", () => <Model3D {...glines({ orbit: { from: 0.1, to: -0.3, dist: [150, 130], height: 25 }, label: "Notching", sub: "173 more feet, on alternating sides" })} />],
  ["b33", () => <ListCard kicker="WHERE THE SEDIMENT WENT" title="The river mouth" source={S.c} items={["More than 1 m of new sediment in the estuary", "The delta grew by more than 400 m"]} />],
  ["b35", () => <Bars title="River open to returning salmon" source={S.c} bars={[{ label: "Before", value: 5, text: "5 miles", color: theme.grey }, { label: "After removal", value: 70, text: "more than 70 miles" }]} />],
  ["b36", () => <ListCard kicker="RECOVERY SO FAR" title="Not every species at once" source={S.c} items={["Chinook: most successful returns", "Steelhead: strong recovery", "Pink and chum: still critically low"]} />],
  ["b38", () => <Stat big="130+" label="species fed by salmon" sub="insects, birds, fish and mammals" source={S.c} />],
  ["b40", () => <Chain steps={["Power for a town", "No fish passage", "5 miles left", "A park, a licence", "1992 Act", "Removed 2011–2014"]} source={`${S.h}; ${S.r}`} />],
];

export const Ep008Scenes: React.FC = () => (
  <Folder name="ep008">
    {C.map(([id, comp]) => <Composition key={id} id={`ep008-${id}`} component={comp} durationInFrames={Math.max(30, D[id] ?? 300)} {...base} />)}
  </Folder>
);
