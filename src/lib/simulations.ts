import type { MapSimulationData, SimulationBaseMap } from './types';

const mapModules = import.meta.glob('../data/simulations/*-base-map.json', { eager: true });
const simModules = import.meta.glob(['../data/s1/simulations/*.json', '../data/s2/simulations/*.json', '../data/s3/simulations/*.json'], { eager: true });

function unwrap<T>(mod: unknown): T {
  return ((mod as { default?: T }).default ?? mod) as T;
}

export const simulationMaps: Record<string, SimulationBaseMap> = {};
for (const mod of Object.values(mapModules)) {
  const map = unwrap<SimulationBaseMap>(mod);
  simulationMaps[map.id] = map;
}

export const mapSimulations: MapSimulationData[] = Object.values(simModules)
  .map((mod) => unwrap<MapSimulationData>(mod))
  .sort((a, b) => a.id.localeCompare(b.id));

export const simulationsById = new Map(mapSimulations.map((item) => [item.id, item]));
export const simulationsByTopic = new Map<string, MapSimulationData[]>();
export const simulationsBySection = new Map<string, MapSimulationData[]>();
for (const simulation of mapSimulations) {
  const list = simulationsByTopic.get(simulation.topicId) ?? [];
  list.push(simulation);
  simulationsByTopic.set(simulation.topicId, list);
  for (const section of [simulation.section, ...(simulation.alsoSections ?? [])]) {
    const key = `${simulation.topicId}:${section}`;
    const sectionList = simulationsBySection.get(key) ?? [];
    sectionList.push(simulation);
    simulationsBySection.set(key, sectionList);
  }
}

export function simulationsForFigure(figureId: string): MapSimulationData[] {
  return mapSimulations.filter((simulation) =>
    simulation.phases.some((phase) => phase.relatedFigures?.includes(figureId)),
  );
}

export function getSimulationMap(id?: string): SimulationBaseMap {
  const map = simulationMaps[id || Object.keys(simulationMaps)[0]];
  if (!map) throw new Error(`Unknown simulation map: ${id}`);
  return map;
}

export function getMapSimulation(id: string): MapSimulationData {
  const simulation = simulationsById.get(id);
  if (!simulation) throw new Error(`Unknown simulation: ${id}`);
  return simulation;
}
