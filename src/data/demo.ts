import type { Team, Prediction, Player, SchemeStats } from "../domain";
import { scores } from "../outputs/demo";
export const teams: Team[] = [
  "Austin Bolts",
  "Portland Peaks",
  "Brooklyn Knights",
  "Chicago Forge",
  "Seattle Orcas",
  "Miami Waves",
  "Denver Lynx",
  "Atlanta Comets",
  "Boston Oaks",
  "Dallas Starsmiths",
  "Phoenix Flames",
  "Detroit Motors",
].map((name, i) => ({
  name,
  code: [
    "AUS",
    "POR",
    "BKN",
    "CHI",
    "SEA",
    "MIA",
    "DEN",
    "ATL",
    "BOS",
    "DAL",
    "PHX",
    "DET",
  ][i],
  color:
    "#71a6ff #37dfba #bf95ff #ff9961 #91cbff #44d9df #ffc764 #ff787f #83daa4 #99adff #ff785c #82bdd9".split(
      " ",
    )[i],
  power: 95 - i * 2 + (i % 3) * 3,
  offense: (19 - i * 2) / 100,
  defense: (i * 3 - 14) / 100,
  success: 52 - i,
  explosive: 14 - i / 2,
}));
export function games(week: number): Prediction[] {
  return scores.map(([a, h, win, line, total, odds], i) => ({
    a,
    h,
    win,
    line,
    total,
    odds,
    away: teams[i * 2],
    home: teams[((i + week - 12 + 6) % 6) * 2 + 1],
    slot: [
      "Sun · 8:20 PM",
      "Thu · 8:15 PM",
      "Sun · 1:00 PM",
      "Sun · 1:00 PM",
      "Sun · 4:25 PM",
      "Mon · 8:15 PM",
    ][i],
  }));
}
export const players: Player[] = teams.flatMap((team, i) =>
  ["QB", "RB", "WR", "TE"].map((position, k) => ({
    team,
    position,
    name:
      ["Eli", "Cam", "Jules", "Tate"][k] +
      " " +
      "Vale Frost Reed North Stone Ash Lane Dale Winter Field Moss Holt".split(
        " ",
      )[i],
    passing: k ? 0 : 292 - 5 * i,
    rushing: k === 1 ? 95 - i * 3 : k ? 0 : 21 + i,
    receiving: k ? [0, 29, 90, 64][k] - i : 0,
    catches: k ? 7 - k - (i % 3) : 0,
    td: k ? 0.7 - i * 0.03 : 2.4 - i * 0.09,
    snaps: [100, 71, 88, 75][k],
  })),
);
export function scheme(t: Team): SchemeStats {
  const i = teams.indexOf(t);
  return {
    closed: 63 - i,
    man: 24 + i,
    blitz: 34 - i,
    cover3: 39 - i,
    eleven: 72 - i,
    zone: 46 + i,
    vsMan: (21 - i) / 100,
    vsZone: (10 + i) / 100,
  };
}
