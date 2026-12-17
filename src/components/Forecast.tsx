"use client";
import { useState, useEffect } from "react";
import { ChevronLeft, ChevronRight } from "lucide-react";
import {
  CartesianGrid,
  LineChart,
  Line,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
  ScatterChart,
  Scatter,
  ReferenceLine,
} from "recharts";
import snapshot from "../data/forecasts.json";
import Table from "./Table";
import Link from "next/link";

const models: Record<string, string> = {
  M0: "League average",
  M1: "Elo",
  M2: "Traditional",
  M3: "Efficiency",
  M4: "Opponent adjusted",
};
const results = snapshot.results;
const pct = (x: number) => (100 * x).toFixed(1) + "%";
const num = (x: number) => x.toFixed(2);
const one = (x: number) => x.toFixed(1);
const interval = (a: number, b: number) => one(a) + " to " + one(b);
const signed = (x: number) => (x > 0 ? "+" : "") + one(x);
const date = (value: string) => value.slice(0, 16).replace("T", " ") + " UTC";
const tooltip = {
  background: "#101a29",
  border: "1px solid #33465a",
  color: "#e8f3ff",
};
type Game = (typeof snapshot.games)[number];
function ModelSelector({
  model,
  onChange,
}: {
  model: string;
  onChange: (v: string) => void;
}) {
  return (
    <select
      aria-label="Model version"
      value={model}
      onChange={(e) => onChange(e.target.value)}
    >
      {Object.entries(models).map(([key, title]) => (
        <option key={key} value={key}>
          {key} · {title} v{snapshot.version}
        </option>
      ))}
    </select>
  );
}
function Featured({ games }: { games: Game[] }) {
  const [index, pick] = useState(0);
  const g = games[index % games.length];
  if (!g) return <section>No future games in this snapshot.</section>;
  return (
    <section
      className="feature"
      style={{
        background: "linear-gradient(115deg,#172b47,#101a29 48%,#103136)",
      }}
    >
      <div className="flex justify-between items-center">
        <h2>Featured matchup</h2>
        <div className="arrows">
          <button
            aria-label="Previous game"
            onClick={() => pick((index + games.length - 1) % games.length)}
          >
            <ChevronLeft size={17} />
          </button>
          <button
            aria-label="Next game"
            onClick={() => pick((index + 1) % games.length)}
          >
            <ChevronRight size={17} />
          </button>
        </div>
      </div>
      <div className="versus">
        <div className="club text-blue-300">
          <div className="text-lg">{g.away}</div>Away
        </div>
        <div>
          <p>
            {g.cutoff.slice(5, 10)} · {g.cutoff.slice(11, 16)} UTC
          </p>
          <strong>
            {Math.round(g.away_score)} <i>–</i> {Math.round(g.home_score)}
          </strong>
          <small>Projected score</small>
        </div>
        <div className="club text-emerald-300">
          <div className="text-lg">{g.home}</div>Home
        </div>
      </div>
      <div className="flex justify-between">
        <b className="text-blue-300">{pct(g.pa)}</b>
        <p>Tie {pct(g.pt)}</p>
        <b className="text-emerald-300">{pct(g.ph)}</b>
      </div>
      <div
        className="flex"
        style={{
          height: 8,
          borderRadius: 6,
          overflow: "hidden",
          background: "#65748c",
        }}
      >
        <span style={{ width: pct(g.pa), background: "#71a6ff" }} />
        <span
          className="ml-auto"
          style={{ width: pct(g.ph), background: "#45dfbf" }}
        />
      </div>
    </section>
  );
}
function Track({ model }: { model: string }) {
  const rows = results
    .filter(
      (r) => r.model === model && r.group === "season" && r.phase === "ALL",
    )
    .sort((a, b) => +a.value - +b.value);
  const latest = results.find(
    (r) =>
      r.model === model &&
      r.group === "period" &&
      r.phase === "ALL" &&
      r.period === "validation",
  )!;
  return (
    <section>
      <div className="flex justify-between items-center">
        <h2>Model performance</h2>
        <Link className="text-emerald-300" href="/performance">
          Details →
        </Link>
      </div>
      <p className="mt-3">Reconstructed validation accuracy · 2021–24</p>
      <strong className="text-3xl">{pct(latest.accuracy)}</strong>
      <div className="mt-4" style={{ height: 144 }}>
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={rows.map((r) => ({
              year: r.value,
              accuracy: +(r.accuracy * 100).toFixed(1),
            }))}
          >
            <CartesianGrid stroke="#273548" vertical={false} />
            <XAxis dataKey="year" tickLine={false} />
            <YAxis width={40} domain={["auto", "auto"]} unit="%" />
            <Tooltip contentStyle={tooltip} />
            <Line
              dataKey="accuracy"
              stroke="#45dfbf"
              strokeWidth={2}
              unit="%"
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
      <p>2025–26 are holdouts. 2026 is partial.</p>
    </section>
  );
}
function Slate({ model, dashboard }: { model: string; dashboard: boolean }) {
  const [team, setTeam] = useState("");
  const schedule = snapshot.games.filter((g) => g.model === model);
  const weeks = Array.from(new Set(schedule.map((g) => g.week)));
  const [week, selectWeek] = useState(weeks[0]);
  const games = schedule.filter(
    (g) => g.week === week && (!team || [g.home, g.away].includes(team)),
  );
  const teams = Array.from(
    new Set(schedule.flatMap((g) => [g.home, g.away])),
  ).sort();
  return (
    <>
      <div className="flex flex-wrap gap-3 mb-4">
        <select
          aria-label="Forecast week"
          value={week}
          onChange={(e) => selectWeek(+e.target.value)}
        >
          {weeks.map((w) => (
            <option key={w} value={w}>
              Week {w}
            </option>
          ))}
        </select>
        <select
          aria-label="Team"
          value={team}
          onChange={(e) => setTeam(e.target.value)}
        >
          <option value="">All teams</option>
          {teams.map((t) => (
            <option key={t}>{t}</option>
          ))}
        </select>
      </div>
      {dashboard && (
        <div className="cards">
          <Featured games={games} />
          <Track model={model} />
        </div>
      )}
      <Table
        title={"Week " + week + " projections"}
        columns="Away @ Home|Kickoff UTC|Score|Away win|Home win|Tie|Home spread|Total|Margin 80%|Total 80%"
        rows={games.map((g) => [
          g.away + " @ " + g.home + (g.neutral ? " · neutral" : ""),
          g.cutoff.slice(5, 16).replace("T", " "),
          one(g.away_score) + " – " + one(g.home_score),
          pct(g.pa),
          pct(g.ph),
          pct(g.pt),
          signed(-g.margin),
          one(g.total),
          interval(g.margin_low, g.margin_high),
          interval(g.total_low, g.total_high),
        ])}
      />
      <p className="mb-5">
        Scores show away first. Margin is home minus away. Home spread reverses
        that sign. Intervals use prior out-of-sample residuals. Later weeks use
        the same snapshot and exclude intervening results.
      </p>
      {dashboard ? (
        <>
          <Link className="text-emerald-300 block mb-4" href="/games">
            View quarterback assumptions and score intervals →
          </Link>
          <Table
            title="Season rankings by net EPA"
            columns="Rank|Team|Offense|Defense allowed|Success|Plays"
            rows={snapshot.rankings.map((r, i) => [
              i + 1,
              ...r.slice(0, 3),
              r[3] + "%",
              r[4],
            ])}
          />
        </>
      ) : (
        <>
          <Table
            title="Quarterbacks and uncertainty"
            columns="Game|Away QB|Home QB|Away score 80%|Home score 80%|Input status"
            rows={games.map((g) => [
              g.away + " @ " + g.home,
              g.a_qb ?? "Unknown",
              g.h_qb ?? "Unknown",
              interval(g.away_score_low, g.away_score_high),
              interval(g.home_score_low, g.home_score_high),
              g.missing.length
                ? g.missing.join(", ")
                : g.a_override || g.h_override
                  ? "Manual assumption"
                  : "Last known starters",
            ])}
          />
          <section>
            <h2>Availability assumptions</h2>
            <p>
              No confirmed starting lineup feed. M4 uses prior starts and
              returning target share, with timestamped overrides when supplied.
              Other models do not use quarterback identity. Missing numeric
              inputs use the training median. No sportsbook price is an input.
            </p>
          </section>
        </>
      )}
    </>
  );
}
type Point = [number, number, string, string, number, number, number, number];
function Observations({
  model,
  period,
  phase,
}: {
  model: string;
  period: string;
  phase: string;
}) {
  const [result, set] = useState<{
    key: string;
    data: Point[];
    failed?: boolean;
  }>();
  const [target, setTarget] = useState("margin");
  useEffect(() => {
    const c = new AbortController();
    fetch("/backtests/" + model + ".json", { signal: c.signal })
      .then((r) => {
        if (!r.ok) throw Error();
        return r.json();
      })
      .then((data) => {
        if (!c.signal.aborted) set({ key: model, data });
      })
      .catch(() => {
        if (!c.signal.aborted) set({ key: model, data: [], failed: true });
      });
    return () => c.abort();
  }, [model]);
  const key = target === "margin" ? 4 : 6;
  const points =
    result?.key === model
      ? result.data
          .filter(
            (p) =>
              (phase === "ALL" || p[2] === phase) &&
              (period === "validation" ? p[0] < 2025 : p[0] >= 2025),
          )
          .map((p) => ({ game: p[3], projected: +p[key], actual: +p[key + 1] }))
      : [];
  const domain = target === "margin" ? [-70, 70] : [0, 115];
  return (
    <section>
      <div className="flex flex-wrap items-center justify-between gap-2">
        <h2>Projected vs actual</h2>
        <select
          aria-label="Scoring target"
          value={target}
          onChange={(e) => setTarget(e.target.value)}
        >
          <option value="margin">Home margin</option>
          <option value="total">Combined total</option>
        </select>
      </div>
      <p>
        {result?.failed
          ? "Game-level results unavailable"
          : points.length + " games · dashed line shows perfect predictions"}
      </p>
      <div className="mt-3" style={{ height: 256 }}>
        <ResponsiveContainer width="100%" height="100%">
          <ScatterChart>
            <CartesianGrid stroke="#29384b" />
            <XAxis
              type="number"
              name="Projected"
              dataKey="projected"
              domain={domain}
            />
            <YAxis
              type="number"
              name="Actual"
              width={35}
              dataKey="actual"
              domain={domain}
            />
            <Tooltip contentStyle={tooltip} />
            <ReferenceLine
              segment={[
                { x: domain[0], y: domain[0] },
                { x: domain[1], y: domain[1] },
              ]}
              stroke="#98a9c2"
              strokeDasharray="4 4"
            />
            <Scatter
              data={points}
              fill="#7aaeff"
              opacity={0.52}
              isAnimationActive={false}
            />
          </ScatterChart>
        </ResponsiveContainer>
      </div>
      <p>
        Horizontal axis · projected points. Vertical axis · recorded points.
      </p>
    </section>
  );
}
function Performance({ model }: { model: string }) {
  const [period, setPeriod] = useState("validation"),
    [phase, setPhase] = useState("ALL");
  const group = results.filter((r) => r.period === period && r.phase === phase);
  const compare = group.filter((r) => r.group === "period");
  const seasonal = group.filter(
    (r) => r.group === "season" && r.model === model,
  );
  const calibration = snapshot.calibration.filter(
    (r) => r.model === model && r.period === period && r.phase === phase,
  );
  const row = (r: (typeof results)[number]) => [
    r.n,
    pct(r.accuracy),
    r.brier.toFixed(3),
    r.log_loss.toFixed(3),
    num(r.margin_mae),
    num(r.margin_rmse),
    num(r.total_mae),
    num(r.total_rmse),
    num(r.team_mae),
    num(r.team_rmse),
    pct(r.margin_coverage),
    pct(r.total_coverage),
  ];
  const headers =
    "|Games|Accuracy|Brier|Log loss|Margin MAE|Margin RMSE|Total MAE|Total RMSE|Team MAE|Team RMSE|Margin coverage|Total coverage";
  const market = compare[0];
  return (
    <>
      <div className="flex flex-wrap gap-3 mb-4">
        <select
          aria-label="Evaluation period"
          value={period}
          onChange={(e) => setPeriod(e.target.value)}
        >
          <option value="validation">Validation · 2021–24</option>
          <option value="holdout">Holdout · 2025–26</option>
        </select>
        <select
          aria-label="Game type"
          value={phase}
          onChange={(e) => setPhase(e.target.value)}
        >
          <option value="ALL">All games</option>
          <option value="REG">Regular season</option>
          <option value="POST">Postseason</option>
        </select>
      </div>
      <section>
        <h2>Reconstructed historical evaluation</h2>
        <p>
          Pregame cutoffs exclude the target game. Revised statistics may differ
          from original releases. Captured forecasts with verified results:{" "}
          {snapshot.verified}. The 2026 holdout is incomplete.
        </p>
      </section>
      <Table
        title="Model comparison"
        columns={"Model" + headers}
        rows={compare.map((r) => [
          r.model + " · " + models[r.model],
          ...row(r),
        ])}
      />
      <div className="cards">
        <section>
          <h2>Home win calibration · {model}</h2>
          <p>Observed frequency by predicted probability bin</p>
          <div className="mt-3" style={{ height: 256 }}>
            <ResponsiveContainer width="100%" height="100%">
              <LineChart data={calibration}>
                <CartesianGrid stroke="#29384b" />
                <XAxis
                  type="number"
                  dataKey="forecast"
                  domain={[0, 1]}
                  tickFormatter={pct}
                />
                <YAxis domain={[0, 1]} width={41} tickFormatter={pct} />
                <Tooltip
                  contentStyle={tooltip}
                  labelFormatter={(v) => "Forecast " + pct(Number(v))}
                />
                <ReferenceLine
                  segment={[
                    { x: 0, y: 0 },
                    { x: 1, y: 1 },
                  ]}
                  stroke="#98a9c2"
                  strokeDasharray="4 4"
                />
                <Line dataKey="observed" stroke="#45dfbf" strokeWidth={2} />
              </LineChart>
            </ResponsiveContainer>
          </div>
          <p>Dashed diagonal · ideal calibration. Sparse bins are uncertain.</p>
        </section>
        <Observations model={model} period={period} phase={phase} />
      </div>
      <Table
        title={model + " by season"}
        columns={"Season" + headers}
        rows={seasonal.map((r) => [r.value, ...row(r)])}
      />
      {market && (
        <Table
          title="Archived market benchmarks"
          columns="Source|Margin MAE|Margin RMSE|Total MAE|Total RMSE"
          rows={[
            [
              "Archived lines",
              num(market.market_margin_mae),
              num(market.market_margin_rmse),
              num(market.market_total_mae),
              num(market.market_total_rmse),
            ],
            ...compare.map((r) => [
              r.model,
              num(r.margin_mae),
              num(r.margin_rmse),
              num(r.total_mae),
              num(r.total_rmse),
            ]),
          ]}
        />
      )}
      <section>
        <h2>Methodology</h2>
        <p>
          Archive timestamps are unknown. These lines cannot establish opening
          or closing prices. No betting returns are inferred.
        </p>
        <p className="mt-3">
          Training begins in 2016–20. Validation advances one season at a time.
          We freeze parameters through 2024 for both holdouts. Team histories
          and Elo update after completed games. M0 estimates league scoring and
          home advantage. M1 updates Elo with offseason regression. M2 uses
          scoring, yards and turnovers. M3 uses efficiency, success, pace and
          possessions. M4 adds opponent adjustments, quarterback continuity and
          personnel.
        </p>
        <p className="mt-3">
          M2–M4 use ridge score regressions. A separate logistic estimate gives
          home win probability conditional on a decision. Regular-season tie
          mass comes from training games. Accuracy excludes ties and splits
          equal picks. Brier uses home wins. Log loss covers three outcomes.
          Coverage measures the share inside nominal 80% intervals.
        </p>
      </section>
    </>
  );
}
export default function Forecast({ view }: { view: string }) {
  const [model, pick] = useState("M1");
  return (
    <>
      <div className="heading">
        <h1>
          {view === "performance"
            ? "Model Performance"
            : view === "games"
              ? "Game Predictions"
              : "Dashboard"}
        </h1>
        <p>
          Forecasts created {date(snapshot.created)} · Latest input retrieval{" "}
          {date(snapshot.freshness)}
        </p>
      </div>
      <div className="mb-4">
        <ModelSelector model={model} onChange={pick} />
      </div>
      {view === "performance" ? (
        <Performance model={model} />
      ) : (
        <Slate dashboard={!view} model={model} />
      )}
      <p>
        FieldIQ baseline v{snapshot.version} · NFL data via nflverse ·{" "}
        <Link className="underline" href="/coverage">
          Data coverage
        </Link>
      </p>
    </>
  );
}
