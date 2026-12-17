"use client";
import { useEffect, useState } from "react";
import meta from "../data/features.json";
import Table from "./Table";
type Row = (number | null)[];
type Cells = Record<string, Record<string, Row>>;
type SchemeRow = [string, number, number, number | null, number, number | null];
interface Snapshot {
  cutoff: string;
  rows: Cells;
  adj: Cells;
  schemes: Record<string, Record<string, SchemeRow[]>>;
}
const names: Record<string, string> = {
  ARI: "Arizona Cardinals",
  ATL: "Atlanta Falcons",
  BAL: "Baltimore Ravens",
  BUF: "Buffalo Bills",
  CAR: "Carolina Panthers",
  CHI: "Chicago Bears",
  CIN: "Cincinnati Bengals",
  CLE: "Cleveland Browns",
  DAL: "Dallas Cowboys",
  DEN: "Denver Broncos",
  DET: "Detroit Lions",
  GB: "Green Bay Packers",
  HOU: "Houston Texans",
  IND: "Indianapolis Colts",
  JAX: "Jacksonville Jaguars",
  KC: "Kansas City Chiefs",
  LA: "Los Angeles Rams",
  LAC: "Los Angeles Chargers",
  LV: "Las Vegas Raiders",
  MIA: "Miami Dolphins",
  MIN: "Minnesota Vikings",
  NE: "New England Patriots",
  NO: "New Orleans Saints",
  NYG: "New York Giants",
  NYJ: "New York Jets",
  PHI: "Philadelphia Eagles",
  PIT: "Pittsburgh Steelers",
  SEA: "Seattle Seahawks",
  SF: "San Francisco 49ers",
  TB: "Tampa Bay Buccaneers",
  TEN: "Tennessee Titans",
  WAS: "Washington Commanders",
};
const periods = [
  "Season to date",
  "Last 8 games",
  "Last 4 games",
  "Last 2 games",
  "Previous season",
  "Exponential",
  "Home",
  "Away",
  "Last known QB",
];
const definitions = [
  ["EPA/play", "Mean expected points added per eligible offensive play."],
  ["Pass EPA", "EPA per dropback including sacks and scrambles."],
  ["Rush EPA", "EPA per rushing attempt including scrambles."],
  ["Success", "Share of plays with positive EPA."],
  ["Pass success", "Positive EPA share on dropbacks."],
  ["Rush success", "Positive EPA share on rushing attempts."],
  ["Explosive", "At least 20 yards on a pass play or 10 on a run."],
  [
    "Pressure",
    "Share of pressure-charted dropbacks with pressure. Participation data is delayed.",
  ],
  ["Sacks", "Share of dropbacks ending in a sack."],
  ["Yards/play", "Mean scrimmage yards gained."],
  [
    "Drive points",
    "Six per offensive touchdown and three per made field goal on drives with an eligible play, divided by those drives.",
  ],
  ["Points/game", "Final points per game, including all phases."],
  ["Plays/game", "Eligible scrimmage plays per game."],
  ["PROE", "Mean pass rate over expected in percentage points."],
  ["Target depth", "Mean air yards per recorded throw."],
  [
    "Neutral pace",
    "Mean game-clock seconds since the prior event, same team and quarter, 1–45 seconds, margin at most seven through Q3.",
  ],
];
const dimensions: Record<string, string> = {
  coverage: "Coverage family",
  man_zone: "Man / zone",
  shell_proxy: "Safety shell proxy",
  off_personnel: "Offensive personnel",
  def_personnel: "Defensive personnel",
  formation: "Formation",
  motion: "Motion",
  play_action: "Play action",
  rpo: "RPO",
  blitz: "Blitz",
  pressure: "Pressure",
  box_participation: "Box · participation",
  box_ftn: "Box · FTN",
  rush_box: "Rush box · FTN",
  rush_box_participation: "Rush box · participation",
  pass_depth: "Pass depth",
  pass_location: "Pass location",
  direction: "Run direction",
  gap: "Run gap",
  shotgun: "Shotgun",
  qb_location: "QB alignment",
};
function fmt(v: number | null | undefined, pct = false) {
  return v == null ? "—" : pct ? (v * 100).toFixed(1) + "%" : v.toFixed(3);
}
function select(
  label: string,
  value: string,
  set: (val: string) => void,
  options: Record<string, string>,
) {
  return (
    <div>
      <small className="mb-1">{label}</small>
      <select
        aria-label={label}
        value={value}
        onChange={(e) => set(e.target.value)}
      >
        {Object.entries(options).map(([key, text]) => (
          <option key={key} value={key}>
            {text}
          </option>
        ))}
      </select>
    </div>
  );
}
function Rankings({ data }: { data: Snapshot }) {
  const [period, setPeriod] = useState("season"),
    [field, setField] = useState("epa"),
    [unit, setUnit] = useState("Offense");
  const j = meta.fields.indexOf(field),
    k = unit === "Offense" ? 0 : 2,
    pct = j >= 3 && j <= 8;
  const source = data.rows[period] ?? {};
  const list = meta.teams.map((t) => {
    const row = source[t],
      v = row?.[1 + 4 * j + k],
      n = row?.[2 + 4 * j + k];
    const rating = data.adj[field]?.[t];
    return {
      t,
      row,
      v,
      n,
      adjusted: rating?.[k / 2],
      sample: rating?.[2 + k / 2],
    };
  });
  // Descriptive ranking direction, with workload and pace sorted by volume/speed.
  const sign =
    j === 15 ? 1 : (k === 0 ? -1 : 1) * ([7, 8].includes(j) ? -1 : 1);
  list.sort((a, b) =>
    a.v == null ? (b.v == null ? 0 : 1) : b.v == null ? -1 : sign * (a.v - b.v),
  );
  const valid = list.flatMap((x) => (x.v == null ? [] : [x.v]));
  const mean = valid.length
    ? valid.reduce((a, b) => a + b, 0) / valid.length
    : null;
  return (
    <>
      <div className="flex flex-wrap gap-3 mb-5">
        {select("Unit", unit, setUnit, {
          Offense: "Offense",
          Defense: "Defense",
        })}
        {select(
          "Window",
          period,
          setPeriod,
          Object.fromEntries(meta.periods.map((v, i) => [v, periods[i]])),
        )}
        {select(
          "Rank by",
          field,
          setField,
          Object.fromEntries(meta.fields.map((v, i) => [v, definitions[i][0]])),
        )}
      </div>
      <section>
        <div className="flex flex-wrap justify-between gap-3">
          <h2>
            {definitions[j][0]} · {unit}
          </h2>
          <strong className="text-emerald-300">
            League mean {fmt(mean, pct)}
          </strong>
        </div>
        <p className="mt-2">
          {definitions[j][1]} Defense shows results allowed. League mean weights
          each reporting team equally. Δ is the difference from that mean. N is
          the metric denominator.
        </p>
        <p className="mt-2">
          Adjusted ratings use the current and prior season before cutoff with
          recency weighting, independent of the window. Available for EPA, pass
          EPA, rush EPA and overall success. Lower defensive EPA is better.
        </p>
      </section>
      <Table
        title={unit + " rankings"}
        columns="Rank|Team|Games|Value|N|Δ league|Pass EPA|Rush EPA|Success|Adjusted|Adj. N"
        rows={list.map(({ t, row, v, n, adjusted, sample }, i) => [
          v == null ? "—" : i + 1,
          names[t],
          row?.[0] ?? "—",
          fmt(v, pct),
          n ?? "—",
          fmt(v == null || mean == null ? null : v - mean, pct),
          fmt(row?.[5 + k]),
          fmt(row?.[9 + k]),
          fmt(row?.[13 + k], true),
          fmt(adjusted, pct),
          sample ?? "—",
        ])}
      />
      <details className="mb-6">
        <summary className="cursor-pointer">
          Eligibility and metric definitions
        </summary>
        <p className="my-3">
          Undeleted run and pass plays, excluding spikes, kneels and two-point
          tries. Missing observations are excluded. Windows span at most the
          current and preceding season. Exponential weights halve every four
          games. Last known QB uses the starter from the most recent completed
          game. Franchise names use present-day identities.
        </p>
        {definitions.map(([key, v]) => (
          <p key={key}>
            <b>{key}</b> · {v}
          </p>
        ))}
      </details>
    </>
  );
}
function Match({ data }: { data: Snapshot }) {
  const [a, setA] = useState("SF"),
    [d, setD] = useState("DET"),
    [dim, setDim] = useState("motion");
  const left = data.schemes["offensive" + a]?.[dim] ?? [],
    right = data.schemes["defensive" + d]?.[dim] ?? [];
  const keys = Array.from(new Set([...left, ...right].map((r) => r[0]))).sort();
  const stats = (v?: SchemeRow) =>
    v
      ? [
          fmt(v[1] / v[2], true),
          v[1] + " / " + v[2],
          fmt(v[3]),
          v[4],
          fmt(v[5], true),
        ]
      : ["—", "—", "—", "—", "—"];
  return (
    <>
      <div className="flex gap-3 flex-wrap mb-5">
        {select(
          "Offense",
          a,
          (t) => {
            if (t === d) setD(a);
            setA(t);
          },
          names,
        )}
        {select(
          "Defense",
          d,
          (t) => {
            if (t === a) setA(d);
            setD(t);
          },
          names,
        )}
        {select("Tendency", dim, setDim, dimensions)}
      </div>
      <section>
        <h2>
          {a} offense vs {d} defense
        </h2>
        <p className="mt-2">
          Season to date before the selected week. Frequency uses classified
          plays only. EPA and positive-EPA success use the displayed EPA sample.
          Defense shows performance allowed.
        </p>
        <p className="mt-2">
          Coverage is historical charting, available from 2018 through 2025 in
          this snapshot. Participation since 2023 arrives after the postseason.
          FTN motion, blitz and alignment are separate feeds starting in 2022.
        </p>
        {dim === "shell_proxy" && (
          <p className="mt-2">
            Derived proxy only. Cover 1/3 are classified closed and Cover
            2/4/two-man open. Other families remain ambiguous. This does not
            measure pre-snap safety alignment.
          </p>
        )}
        {dim.includes("personnel") && (
          <p>
            Position counts use RB + FB, TE, WR for offense and DL, LB, DB for
            defense. These are not front assignments.
          </p>
        )}
        {dim === "qb_location" && (
          <p>Pre-snap QB alignment · U under center, S shotgun, P pistol.</p>
        )}
      </section>
      {keys.length ? (
        <Table
          title={dimensions[dim]}
          columns={
            "Category|" +
            a +
            " rate|Off. plays|Off. EPA|Off. N|Off. success|" +
            d +
            " rate|Def. plays|Def. EPA|Def. N|Def. success"
          }
          rows={keys.map((key) => [
            key,
            ...stats(left.find((r) => r[0] === key)),
            ...stats(right.find((r) => r[0] === key)),
          ])}
        />
      ) : (
        <section>
          No observations for this selection. Try a later week or a season with
          published charting.
        </section>
      )}
    </>
  );
}
export default function Historical({ matchup }: { matchup: boolean }) {
  const [year, season] = useState(meta.latest[0]),
    [week, setWeek] = useState(meta.latest[1]);
  const weeks = (meta.seasons as Record<string, number[]>)[year];
  const [result, set] = useState<{ url: string; data?: Snapshot }>();
  const url = "/analytics/" + year + "-" + week + ".json.gz";
  useEffect(() => {
    const controller = new AbortController();
    async function load() {
      const res = await fetch(url, { signal: controller.signal });
      if (!res.ok) throw Error();
      const bytes = new Uint8Array(await res.arrayBuffer());
      const body =
        bytes[0] === 31
          ? new Blob([bytes])
              .stream()
              .pipeThrough(new DecompressionStream("gzip"))
          : bytes;
      const data = await new Response(body).json();
      if (!controller.signal.aborted) set({ url, data });
    }
    load().catch(() => {
      if (!controller.signal.aborted) set({ url });
    });
    return () => controller.abort();
  }, [url]);
  const data = result?.url === url ? result.data : undefined;
  return (
    <>
      <div className="heading">
        <h1>{matchup ? "Matchup Center" : "Team Analytics"}</h1>
        <p>
          Historical research · Source snapshot {meta.stamp.slice(0, 10)} · No
          trained predictions
        </p>
      </div>
      <div className="flex flex-wrap gap-3 items-end mb-4">
        {select(
          "Season",
          String(year),
          (y) => {
            season(+y);
            setWeek((meta.seasons as Record<string, number[]>)[y].at(-1)!);
          },
          Object.fromEntries(Object.keys(meta.seasons).map((y) => [y, y])),
        )}
        {select(
          "Before week",
          String(week),
          (w) => setWeek(+w),
          Object.fromEntries(weeks.map((w) => [w, "Week " + w])),
        )}
        {data && (
          <p>
            Cutoff {data.cutoff.slice(0, 16).replace("T", " ")} UTC · Includes
            later revisions
          </p>
        )}
      </div>
      <div hidden={!data}>
        {result?.data &&
          (matchup ? (
            <Match data={result.data} />
          ) : (
            <Rankings data={result.data} />
          ))}
      </div>
      {!data && (
        <section role="status">
          {result?.url === url
            ? "Snapshot unavailable. Reload to retry."
            : "Loading historical data…"}
        </section>
      )}
      <p>
        Sources include NFL NextGenStats and FTN Data via nflverse. Missing
        values appear as —.
      </p>
    </>
  );
}
