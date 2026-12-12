import * as turf from "@turf/turf";
import * as maplibregl from "maplibre-gl";
import { type GeoJSONSource, type Map, type StyleSpecification } from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import React, { useEffect, useRef, useState } from "react";
import {
  AbsoluteFill,
  Easing,
  interpolate,
  spring,
  staticFile,
  useCurrentFrame,
  useDelayRender,
  useVideoConfig,
} from "remotion";
import { SourceLine, Vignette } from "./parts";
import { theme } from "./theme";

export type LngLat = [number, number];
export type MapLine = { id: string; coords: LngLat[]; color: string; dashed?: boolean; from: number; to: number };
export type MapPin = { coord: LngLat; label: string; sub?: string; from: number; color?: string; side?: "left" | "right" };
export type MapSceneProps = {
  center: LngLat;
  zoom: number;
  lines: MapLine[];
  pins: MapPin[];
  title?: string;
  titleSub?: string;
  source: string;
  // Basemap. Default "usgs-imagery" (public domain, US only). "pd-vector" = Natural Earth (public domain, worldwide,
  // files in remotion/public/ne/). "osm-dark" = OpenStreetMap (ODbL, attribution required): ep001 only.
  basemap?: Basemap;
};
export type Basemap = "usgs-imagery" | "usgs-relief" | "pd-vector" | "osm-dark";

const USGS = (svc: string) => `https://basemap.nationalmap.gov/arcgis/rest/services/${svc}/MapServer/tile/{z}/{y}/{x}`;
const raster = (tiles: string[], bright = 0.5): StyleSpecification => ({
  version: 8,
  sources: { base: { type: "raster", tiles, tileSize: 256, maxzoom: 16 },
    hydro: { type: "raster", tiles: [USGS("USGSHydroCached")], tileSize: 256, maxzoom: 16 } },
  layers: [
    { id: "bg", type: "background", paint: { "background-color": theme.bg } },
    // Series look: dark, cool, low saturation, so teal lines and white labels lead.
    { id: "base", type: "raster", source: "base",
      paint: { "raster-brightness-max": bright, "raster-saturation": -0.55, "raster-contrast": 0.1 } },
    { id: "hydro", type: "raster", source: "hydro", paint: { "raster-opacity": 0.35, "raster-saturation": -1 } },
  ],
});
const ne = (f: string) => staticFile(`ne/${f}.geojson`);
const pdVector = (): StyleSpecification => ({
  version: 8,
  sources: {
    land: { type: "geojson", data: ne("ne_10m_land") },
    lakes: { type: "geojson", data: ne("ne_10m_lakes") },
    rivers: { type: "geojson", data: ne("ne_10m_rivers_lake_centerlines") },
    a0: { type: "geojson", data: ne("ne_10m_admin_0_boundary_lines_land") },
    a1: { type: "geojson", data: ne("ne_10m_admin_1_states_provinces_lines") },
  },
  layers: [
    { id: "sea", type: "background", paint: { "background-color": "#070a0e" } },
    { id: "land", type: "fill", source: "land", paint: { "fill-color": "#141b23" } },
    { id: "coast", type: "line", source: "land", paint: { "line-color": "#3a4652", "line-width": 1.4 } },
    { id: "a1", type: "line", source: "a1", paint: { "line-color": "#2a333d", "line-width": 1 } },
    { id: "a0", type: "line", source: "a0", paint: { "line-color": "#3a434d", "line-width": 1.6 } },
    { id: "lakes", type: "fill", source: "lakes", paint: { "fill-color": "#0f2a2e" } },
    { id: "rivers", type: "line", source: "rivers", paint: { "line-color": "#1f4d52", "line-width": 1.4 } },
  ],
});
const BASEMAPS: Record<Basemap, { style: () => string | StyleSpecification; attrib: string }> = {
  "usgs-imagery": { style: () => raster([USGS("USGSImageryOnly")]), attrib: "Imagery: USDA NAIP / USGS The National Map (public domain)" },
  "usgs-relief": { style: () => raster([USGS("USGSShadedReliefOnly")], 0.22), attrib: "Relief: USGS The National Map, 3DEP (public domain)" },
  "pd-vector": { style: pdVector, attrib: "Map data: Natural Earth (public domain)" },
  "osm-dark": { style: () => "https://tiles.openfreemap.org/styles/dark", attrib: "© OpenFreeMap © OpenMapTiles © OpenStreetMap contributors" },
};

const sliced = (coords: LngLat[], p: number) => {
  const line = turf.lineString(coords);
  const len = turf.length(line);
  return turf.lineSliceAlong(line, 0, Math.max(0.001, len * Math.min(1, Math.max(0, p))));
};

export const MapScene: React.FC<MapSceneProps> = ({ center, zoom, lines, pins, title, titleSub, source, basemap = "usgs-imagery" }) => {
  const bm = BASEMAPS[basemap];
  const ref = useRef<HTMLDivElement>(null);
  const frame = useCurrentFrame();
  const { fps, width, height, durationInFrames } = useVideoConfig();
  const { delayRender, continueRender } = useDelayRender();
  const [map, setMap] = useState<Map | null>(null);
  const [pinXY, setPinXY] = useState<{ x: number; y: number }[]>([]);
  const [handle] = useState(() => delayRender("Loading map", { timeoutInMilliseconds: 240000 })); // Natural Earth 10m files take a while on a CPU

  useEffect(() => {
    if (!ref.current) return;
    // Worker served from public/maplibre/ (copied from node_modules by render_folder.mjs / ensure_static.mjs):
    // no download from unpkg at render time.
    maplibregl.setWorkerUrl(staticFile("maplibre/maplibre-gl-worker.mjs"));
    const m = new maplibregl.Map({
      container: ref.current,
      style: bm.style(),
      center,
      zoom,
      interactive: false,
      attributionControl: false,
      fadeDuration: 0,
      canvasContextAttributes: { preserveDrawingBuffer: true },
    });
    m.on("load", () => {
      // Quiet the basemap so our lines and labels lead.
      for (const layer of m.getStyle().layers ?? []) {
        if (layer.type === "symbol") {
          m.setPaintProperty(layer.id, "text-opacity", 0.3);
          m.setPaintProperty(layer.id, "icon-opacity", 0.2);
        }
      }
      for (const l of lines) {
        m.addSource(l.id, { type: "geojson", data: sliced(l.coords, 0) });
        m.addLayer({
          id: l.id,
          type: "line",
          source: l.id,
          layout: { "line-cap": "round", "line-join": "round" },
          paint: {
            "line-color": l.color,
            "line-width": 7,
            ...(l.dashed ? { "line-dasharray": [1.5, 1.5] } : {}),
          },
        });
      }
      m.jumpTo({ center, zoom });
      m.once("idle", () => {
        setPinXY(pins.map((p) => m.project(p.coord)));
        setMap(m);
        continueRender(handle);
      });
    });
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!map) return;
    const h = delayRender("Map frame");
    for (const l of lines) {
      const p = interpolate(frame, [l.from, l.to], [0, 1], {
        extrapolateLeft: "clamp",
        extrapolateRight: "clamp",
        easing: Easing.inOut(Easing.cubic),
      });
      (map.getSource(l.id) as GeoJSONSource | undefined)?.setData(sliced(l.coords, p));
    }
    map.once("idle", () => continueRender(h));
    map.triggerRepaint();
  }, [continueRender, delayRender, frame, lines, map]);

  // Slow push-in on a fixed map plate (no per-frame camera moves).
  const scale = interpolate(frame, [0, durationInFrames], [1, 1.05]);

  return (
    <AbsoluteFill style={{ backgroundColor: theme.bg }}>
      <AbsoluteFill style={{ transform: `scale(${scale})` }}>
        <div ref={ref} style={{ width, height, position: "absolute" }} />
        {pins.map((p, i) => {
          const xy = pinXY[i];
          if (!xy) return null;
          const s = spring({ frame: frame - p.from, fps, config: { damping: 12, mass: 0.6 } });
          const right = p.side === "left";
          return (
            <div key={p.label} style={{ position: "absolute", left: xy.x, top: xy.y, opacity: Math.min(1, s) }}>
              <div
                style={{
                  position: "absolute",
                  width: 22,
                  height: 22,
                  left: -11,
                  top: -11,
                  borderRadius: 11,
                  background: p.color ?? theme.teal,
                  border: `3px solid ${theme.white}`,
                  transform: `scale(${s})`,
                }}
              />
              <div
                style={{
                  position: "absolute",
                  top: -24,
                  left: right ? undefined : 24,
                  right: right ? 24 : undefined,
                  whiteSpace: "nowrap",
                  textAlign: right ? "right" : "left",
                  fontFamily: theme.font,
                  color: theme.white,
                }}
              >
                <div style={{ fontSize: 34, fontWeight: 700 }}>{p.label}</div>
                {p.sub ? <div style={{ fontSize: 26, color: theme.dim }}>{p.sub}</div> : null}
              </div>
            </div>
          );
        })}
      </AbsoluteFill>
      <Vignette />
      <AbsoluteFill style={{ background: "linear-gradient(180deg, rgba(10,14,19,0.85) 0%, rgba(10,14,19,0) 28%)" }} />
      {title ? (
        <div style={{ position: "absolute", left: 80, top: 80, fontFamily: theme.font, color: theme.white }}>
          <div style={{ fontSize: 60, fontWeight: 700 }}>{title}</div>
          {titleSub ? <div style={{ fontSize: 34, color: theme.dim, marginTop: 8 }}>{titleSub}</div> : null}
        </div>
      ) : null}
      <SourceLine text={`${source} · ${bm.attrib}`} />
    </AbsoluteFill>
  );
};
