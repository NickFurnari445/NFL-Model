export interface Team {
  code: string;
  name: string;
  color: string;
  offense: number;
  defense: number;
  success: number;
  explosive: number;
  power: number;
  dvoa?: number;
}
export interface Game {
  away: Team;
  home: Team;
  slot: string;
}
export interface Prediction extends Game {
  a: number;
  h: number;
  win: number;
  line: number;
  total: number;
  odds: number;
}
export interface Player {
  name: string;
  team: Team;
  position: string;
  passing: number;
  rushing: number;
  receiving: number;
  td: number;
  catches: number;
  snaps: number;
}
export interface SchemeStats {
  closed: number;
  man: number;
  blitz: number;
  cover3: number;
  eleven: number;
  zone: number;
  vsMan: number;
  vsZone: number;
}
