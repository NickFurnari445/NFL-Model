"use client";
import report from "../../src/data/coverage.json";
import features from "../../src/data/features.json";
import Table from "../../src/components/Table";
import { Database, CalendarDays, ShieldCheck } from "lucide-react";

export default function Coverage() {
  const { tables, metrics, errors, issues } = report;
  const total = tables.reduce((n, t) => n + t.rows, 0);
  const date = (s: string) => s.slice(0, 16).replace("T", " ");
  const review = issues.length || tables.some((t) => t.excess);
  return (
    <>
      <div className="heading">
        <h1>Data Sources &amp; Coverage</h1>
        <p>
          Historical NFL data from nflverse · Snapshot generated{" "}
          {date(report.generated)} UTC. Game forecasts use trained baseline
          models. Player projections remain illustrative.
        </p>
      </div>
      <section>
        <h2>Feature store · Historical research</h2>
        <p className="mt-2">
          Team Analytics and Matchup Center use prior games from the snapshot
          retrieved {date(features.stamp)} UTC. Historical revisions can include
          charting published later. Production snapshots require source
          retrieval before cutoff. No timestamped market quotes or trained
          predictions.
        </p>
        <p className="mt-2">
          The latest participation season is{" "}
          {report.tables
            .find((t) => t.name === "Participation")
            ?.seasons.split("–")
            .at(-1)}
          . Same-season FTN charting and delayed participation are separate
          feeds.
        </p>
        <details className="mt-3">
          <summary className="cursor-pointer text-emerald-300">
            Feature tables and eligibility
          </summary>
          <Table
            title="Snapshot rows"
            columns="Table|Rows|Eligibility"
            rows={Object.entries(features.counts).map(([key, n]) => [
              key,
              n,
              key.startsWith("production/")
                ? "After retrieval"
                : key.startsWith("market/")
                  ? "Blocked · no quotes"
                  : "Research or audit only",
            ])}
          />
        </details>
      </section>
      <div className="grid gap-x-4 md:grid-cols-3">
        <section>
          <ShieldCheck className="text-emerald-300 mb-3" />
          <p>Pipeline status</p>
          <h2>
            {errors.length
              ? "Partial import"
              : review
                ? "Imported with flags"
                : "Imported"}
          </h2>
          <p>
            {report.processed} of {report.files} files processed
          </p>
        </section>
        <section>
          <Database className="text-blue-300 mb-3" />
          <p>Source records</p>
          <h2>{total.toLocaleString("en-US")}</h2>
          <p>Includes snapshots and ID reference</p>
        </section>
        <section>
          <CalendarDays className="text-purple-300 mb-3" />
          <p>Latest successful retrieval</p>
          <h2>
            {date(
              tables
                .map((t) => t.updated)
                .sort()
                .at(-1)!,
            )}
          </h2>
          <p>UTC · Last inventory check {date(report.checked)}</p>
        </section>
      </div>
      {errors.length > 0 && (
        <section>
          {errors.map((e) => (
            <p key={e}>{e}</p>
          ))}
        </section>
      )}
      <p className="mb-3">
        Seasons indicate observed rows. The latest season may be partial. Key
        completeness measures populated identifier fields. Repeats count excess
        records sharing a complete candidate key.
      </p>
      <Table
        title="Dataset inventory"
        columns="Source|Seasons|Records|Complete keys|Repeats|Retrieved UTC|Publisher cadence"
        rows={tables.map((t) => [
          t.name,
          t.seasons,
          t.rows,
          t.complete + "%",
          t.excess,
          date(t.updated),
          t.frequency,
        ])}
      />
      <p className="mb-3">
        Missing rates include all rows in the source, including plays where a
        field does not apply. A populated value may still be flagged. Joined
        plays use the full play-by-play denominator.
      </p>
      <Table
        title="Scheme and game variables"
        columns="Metric|Source|Column|Populated seasons|Missing|Interpretation"
        rows={metrics.map((m) => [
          m.metric,
          m.source,
          m.column,
          m.seasons,
          m.missing == null ? "—" : m.missing + "%",
          m.note,
        ])}
      />
      <Table
        title="Charted coverage"
        columns="Label|Field|Seasons|Rows"
        rows={report.labels}
      />
      <section>
        <h2>Unavailable direct measures</h2>
        {Object.entries(report.unavailable).map(([k, v]) => (
          <div key={k} className="mt-4">
            <strong>{k}</strong>
            <p>{v}</p>
          </div>
        ))}
      </section>
      <Table
        title="Quality checks"
        columns="Source|Season|Flag|Rows"
        rows={issues}
      />
      <section>
        <h2>Availability and attribution</h2>
        <p className="mt-2">
          Participation from 2023 onward comes from FTN after the postseason.
          Snapshot depth charts since 2025 use timestamps. Historical betting
          lines lack quote times. Counts outside 0–11 are flagged and retained.
        </p>
        <p className="mt-3">
          Sources include NFL Next Gen Stats, Pro Football Reference and FTN
          Data via{" "}
          <a
            className="underline"
            href="https://github.com/nflverse/nflverse-data/releases"
          >
            nflverse
          </a>
          . See the{" "}
          <a
            className="underline"
            href="https://nflreadr.nflverse.com/articles/nflverse_data_schedule.html"
          >
            update schedule
          </a>
          .
        </p>
      </section>
    </>
  );
}
