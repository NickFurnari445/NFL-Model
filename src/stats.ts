import type { Player } from "./domain";
export const implied = (american: number) =>
  100 * (american < 0 ? -american / (100 - american) : 100 / (100 + american));
export const fantasy = (p: Player) =>
  p.passing / 25 +
  (p.rushing + p.receiving) / 10 +
  p.catches +
  p.td * (p.position === "QB" ? 4 : 6);
export const signed = (n: number) => (n > 0 ? "+" : "") + n;
