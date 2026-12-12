// Template library (series look). One file per family; see README section in CLAUDE.md.
export { CrossSection, type CrossSectionProps } from "./CrossSection";
export { ArchiveParallax, CostChart, LowerThird, ScaleCompare, Timeline, TitleCard } from "./Graphics";
export type { ArchiveParallaxProps, CostChartProps, LowerThirdProps, ScaleCompareProps, TimelineProps, TitleCardProps } from "./Graphics";
// Route maps: MapScene (MapLibre + OpenFreeMap dark tiles), re-exported under the template name.
export { MapScene as RouteMap, type MapSceneProps as RouteMapProps } from "../MapScene";
export * from "./look";
