"use client";
import { useContext, useState } from "react";
import {
  Zap,
  Mountain,
  Shield,
  Flame,
  Waves,
  Sun,
  Cat,
  Orbit,
  Trees,
  Star,
  CloudSun,
  Car,
  ChevronLeft,
  ChevronRight,
  Dices,
} from "lucide-react";
import { Filters } from "./Shell";
import { titles } from "../routes";
import { teams, games, players, scheme } from "../data/demo";
import { fantasy, implied, signed } from "../stats";
import Table from "./Table";
import Trend from "./Trend";
import type { Team } from "../domain";
function Badge({ team }: { team: Team }) {
  const Icon = [
    Zap,
    Mountain,
    Shield,
    Flame,
    Waves,
    Sun,
    Cat,
    Orbit,
    Trees,
    Star,
    CloudSun,
    Car,
  ][teams.indexOf(team)];
  return (
    <div className="club">
      <div style={{ color: team.color }}>
        <Icon size={36} strokeWidth={2.5} />
      </div>
      {team.name}
    </div>
  );
}
export default function Workspace({ index }: { index: number }) {
  const { week, team } = useContext(Filters);
  return (
    <View key={index + team + week} page={index} week={week} team={team} />
  );
}
function View({
  page,
  week,
  team,
}: {
  page: number;
  week: number;
  team: string;
}) {
  const [pick, set] = useState(0),
    [pos, position] = useState("");
  const slate = games(week).filter(
    (g) => !team || [g.away.code, g.home.code].includes(team),
  );
  const g = slate[pick];
  const chooser = (
    <select
      aria-label="Choose matchup"
      value={pick}
      onChange={(e) => set(+e.target.value)}
    >
      {slate.map((m, i) => (
        <option key={i} value={i}>
          {m.away.code} @ {m.home.code}
        </option>
      ))}
    </select>
  );
  return (
    <>
      <div className="heading">
        <h1>{titles[page]}</h1>
        <p>
          {
            [
              "Weekly slate, featured matchup and league trends",
              "Point projections and fair lines by game",
              "Season efficiency and power ratings",
              "Offensive tendencies against opposing defenses",
              "Season baseline per game · Full PPR scoring",
              "Home team prices and game totals · American odds",
              "Explore the planned simulation inputs",
              "League backtests and calibration · Illustrative results",
            ][page]
          }{" "}
          · Week {week}
        </p>
      </div>
      {!page && (
        <div className="cards">
          <section
            className="feature"
            style={{
              background:
                "linear-gradient(115deg," +
                g.away.color +
                "1c,transparent 44%,transparent 56%," +
                g.home.color +
                "15),#101a29",
            }}
          >
            <div className="flex justify-between items-center">
              <h2>Featured matchup</h2>
              {slate.length > 1 && (
                <div className="arrows">
                  <button
                    aria-label="Previous game"
                    onClick={() =>
                      set((pick + slate.length - 1) % slate.length)
                    }
                  >
                    <ChevronLeft size={17} />
                  </button>
                  <button
                    aria-label="Next game"
                    onClick={() => set((pick + 1) % slate.length)}
                  >
                    <ChevronRight size={17} />
                  </button>
                </div>
              )}
            </div>
            <div className="versus">
              <Badge team={g.away} />
              <div>
                <p>{g.slot} ET</p>
                <strong>
                  {g.a} <i>–</i> {g.h}
                </strong>
                <small>Projected score</small>
              </div>
              <Badge team={g.home} />
            </div>
            <div className="flex justify-between font-bold">
              <span style={{ color: g.away.color }}>{100 - g.win}%</span>
              <p>Win probability</p>
              <span style={{ color: g.home.color }}>{g.win}%</span>
            </div>
            <div className="bar" style={{ background: g.home.color }}>
              <div
                style={{ width: 100 - g.win + "%", background: g.away.color }}
              />
            </div>
          </section>
          <Trend week={week} />
        </div>
      )}
      {page <= 1 && (
        <Table
          title="Weekly predictions"
          columns="Away|Home|Kickoff ET|Score|Away win|Home win|Home spread|Total"
          rows={slate.map((m) => [
            m.away.name,
            m.home.name,
            m.slot,
            m.a + " – " + m.h,
            100 - m.win + "%",
            m.win + "%",
            signed(m.a - m.h),
            m.a + m.h,
          ])}
        />
      )}
      {(page === 0 || page === 2) && (
        <Table
          title="Power rankings"
          columns="Rank|Team|Rating|Off EPA/play|Def EPA/play|Success|Explosive|DVOA"
          rows={[...teams]
            .sort((a, b) => b.power - a.power)
            .map((t, i) => [
              i + 1,
              t.name,
              t.power,
              signed(t.offense),
              signed(t.defense),
              t.success + "%",
              t.explosive + "%",
              t.dvoa ?? "N/A",
            ])
            .filter(
              (r) => !team || r[1] === teams.find((t) => t.code === team)?.name,
            )}
        />
      )}
      {(page === 3 || page === 6) && chooser}
      {page === 3 &&
        [g.away, g.home].map((t) => {
          const d = t === g.home ? g.away : g.home,
            s = scheme(t),
            o = scheme(d);
          return (
            <Table
              key={t.code}
              title={t.name + " vs " + d.code + " defense"}
              columns="Unit|Tendency|Rate|Offense EPA/play"
              rows={[
                ["Defense", "Middle open", 100 - o.closed + "%", "—"],
                ["Defense", "Middle closed", o.closed + "%", "—"],
                ["Defense", "Cover 3", o.cover3 + "%", "—"],
                ["Defense", "Blitz", o.blitz + "%", "—"],
                ["Defense", "Man", o.man + "%", s.vsMan],
                ["Defense", "Zone", 100 - o.man + "%", s.vsZone],
                ["Offense", "11 personnel", s.eleven + "%", "—"],
                ["Offense", "Zone run", s.zone + "%", "—"],
                ["Offense", "Gap run", 100 - s.zone + "%", "—"],
                [
                  "Matchup",
                  "Coverage-weighted EPA",
                  "—",
                  ((s.vsMan * o.man + s.vsZone * (100 - o.man)) / 100).toFixed(
                    3,
                  ),
                ],
              ]}
            />
          );
        })}
      {page === 4 && (
        <>
          <select
            aria-label="Position"
            onChange={(e) => position(e.target.value)}
          >
            <option value="">All positions</option>
            {["QB", "RB", "WR", "TE"].map((p) => (
              <option key={p}>{p}</option>
            ))}
          </select>
          <Table
            title="Player projections"
            columns="Player|Team|Pos|Pass yd|Rush yd|Rec yd|Rec|TD|Snaps|PPR"
            rows={players
              .filter(
                (p) =>
                  (!team || team === p.team.code) &&
                  (!pos || pos === p.position),
              )
              .map((p) => [
                p.name,
                p.team.code,
                p.position,
                p.passing,
                p.rushing,
                p.receiving,
                p.catches,
                p.td.toFixed(2),
                p.snaps + "%",
                fantasy(p).toFixed(1),
              ])}
          />
          <p>
            QB touchdowns count as passing TDs. Other touchdowns count as
            rushing or receiving TDs.
          </p>
        </>
      )}
      {page === 5 && (
        <Table
          title="Market comparison"
          columns="Game|Projection|Book spread|Total|Book total|Moneyline|Implied|Home win|Edge (pp)"
          rows={slate.map((m) => [
            m.away.code + " @ " + m.home.code,
            signed(m.a - m.h),
            signed(m.line),
            m.a + m.h,
            m.total,
            signed(m.odds),
            implied(m.odds).toFixed(1) + "%",
            m.win + "%",
            signed(+(m.win - implied(m.odds)).toFixed(1)),
          ])}
        />
      )}
      {page === 6 && (
        <section>
          <Dices className="text-emerald-300 mb-4" />
          <h2>
            {g.away.name} at {g.home.name}
          </h2>
          <p className="my-4">
            Projected total {g.a + g.h} · Home spread {signed(g.a - g.h)}
          </p>
          Correlated Monte Carlo simulations for scores and player outcomes are
          planned. No simulation engine is connected.
        </section>
      )}
      {page === 7 && (
        <>
          <Trend week={week} />
          <Table
            title="Backtest comparison · fixed sample"
            columns="Version|Games|Accuracy|Brier score|Score MAE"
            rows={[
              ["Example A", 100, "62%", 0.23, 8.2],
              ["Example B", 100, "68%", 0.21, 7.6],
            ]}
          />
          <Table
            title="Calibration · Example B"
            columns="Mean forecast|Games|Observed wins"
            rows={[
              [55, 40, "55%"],
              [65, 20, "65%"],
              [75, 20, "75%"],
              [85, 20, "90%"],
            ]}
          />
        </>
      )}
    </>
  );
}
