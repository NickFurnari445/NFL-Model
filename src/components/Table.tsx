import { useState } from "react";
import { ArrowUpDown, Search } from "lucide-react";
import { teams } from "../data/demo";
export default function Table({
  title,
  columns,
  rows,
}: {
  title: string;
  columns: string;
  rows: (string | number)[][];
}) {
  const [query, filter] = useState(""),
    [sort, set] = useState(-1),
    [dir, order] = useState(1);
  const data = rows
    .filter((r) => r.join(" ").toLowerCase().includes(query.toLowerCase()))
    .sort((a, b) =>
      sort < 0
        ? 0
        : dir *
          String(a[sort]).localeCompare(String(b[sort]), "en", {
            numeric: true,
          }),
    );
  if (
    sort >= 0 &&
    data.every((r) => Number.isFinite(parseFloat(String(r[sort]))))
  )
    data.sort(
      (a, b) =>
        dir * (parseFloat(String(a[sort])) - parseFloat(String(b[sort]))),
    );
  return (
    <section>
      <div className="flex items-center justify-between gap-2 flex-wrap mb-4">
        <h2>{title}</h2>
        <div className="search">
          <Search size={15} />
          <input
            placeholder="Filter rows..."
            aria-label={"Filter " + title}
            value={query}
            onChange={(e) => filter(e.target.value)}
          />
        </div>
      </div>
      <div className="overflow-auto">
        <table>
          <thead>
            <tr>
              {columns.split("|").map((c, i) => (
                <th key={c}>
                  <button
                    onClick={() => {
                      set(i);
                      order(i === sort ? -dir : 1);
                    }}
                  >
                    {c}{" "}
                    {sort === i ? (
                      dir === 1 ? (
                        "↑"
                      ) : (
                        "↓"
                      )
                    ) : (
                      <ArrowUpDown className="inline opacity-50" size={12} />
                    )}
                  </button>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {data.map((row, i) => (
              <tr key={i}>
                {row.map((v, j) => {
                  const team = teams.find((t) => t.name === v || t.code === v);
                  return (
                    <td key={j}>
                      {team && <b style={{ color: team.color }}>●　</b>}
                      {v}
                    </td>
                  );
                })}
              </tr>
            ))}
          </tbody>
        </table>
        {!data.length && <p>No matching rows</p>}
      </div>
    </section>
  );
}
