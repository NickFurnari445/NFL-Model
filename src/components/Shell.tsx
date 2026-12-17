"use client";
import {
  LayoutDashboard,
  CalendarDays,
  ChartNoAxesColumn,
  GitCompareArrows,
  Users,
  Scale,
  Dices,
  Activity,
  Menu,
  X,
  Layers,
  Database,
} from "lucide-react";
import { createContext, useState } from "react";
import Link from "next/link";
import { usePathname } from "next/navigation";
import { titles, routes } from "../routes";
import { teams } from "../data/demo";
export const Filters = createContext({ week: 12, team: "" });
export default function Shell({ children }: { children: React.ReactNode }) {
  const [open, toggle] = useState(false),
    [week, setWeek] = useState(12),
    [team, setTeam] = useState("");
  const path = usePathname();
  const forecast = ["/", "/games", "/performance"].includes(path);
  const coverage =
    forecast || ["/coverage", "/teams", "/matchups"].includes(path);
  return (
    <Filters.Provider value={{ week, team }}>
      {open && (
        <button
          className="veil"
          aria-label="Close menu"
          onClick={() => toggle(false)}
        />
      )}
      <aside className={open ? "open" : ""}>
        <div className="brand">
          <Layers size={30} />
          Field<span>IQ</span>
          <button
            className="mobile ml-auto"
            onClick={() => toggle(false)}
            aria-label="Close"
          >
            <X />
          </button>
        </div>
        {titles.map((t, i) => {
          const Icon = [
            LayoutDashboard,
            CalendarDays,
            ChartNoAxesColumn,
            GitCompareArrows,
            Users,
            Scale,
            Dices,
            Activity,
            Database,
          ][i];
          return (
            <div key={t}>
              {[0, 2, 5].includes(i) && (
                <small>
                  {i === 0
                    ? "Overview"
                    : i === 2
                      ? "Analytics"
                      : "Tools & insights"}
                </small>
              )}
              <Link
                onClick={() => toggle(false)}
                className={path === "/" + routes[i] ? "active" : ""}
                href={"/" + routes[i]}
              >
                <Icon size={18} />
                {t}
              </Link>
            </div>
          );
        })}
        <footer>FieldIQ · Preview v0.1</footer>
      </aside>
      <main>
        <header>
          <button
            className="mobile"
            onClick={() => toggle(true)}
            aria-label="Menu"
          >
            <Menu />
          </button>
          <strong>NFL Analytics</strong>
          <label>
            {forecast
              ? "Baseline models"
              : coverage
                ? "nflverse snapshot"
                : "Demo data"}
          </label>
          {!coverage && (
            <div className="ml-auto flex gap-2">
              <select aria-label="Season" disabled>
                <option>2026 Season</option>
              </select>
              <select
                aria-label="Week"
                value={week}
                onChange={(e) => setWeek(+e.target.value)}
              >
                {[10, 11, 12].map((w) => (
                  <option value={w} key={w}>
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
                  <option key={t.code} value={t.code}>
                    {t.name}
                  </option>
                ))}
              </select>
            </div>
          )}
        </header>
        <article>
          {children}
          {!coverage && (
            <p className="mt-6">
              Fictional demo data on this page. Player projections are untrained
              and the simulator is not implemented.
            </p>
          )}
        </article>
      </main>
    </Filters.Provider>
  );
}
