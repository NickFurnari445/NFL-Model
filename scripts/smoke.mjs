import next from "next";
import http from "node:http";
async function check() {
  const app = next({ dev: false });
  await app.prepare();
  const server = http.createServer(app.getRequestHandler());
  await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
  try {
    for (const path of [
      "",
      "games",
      "teams",
      "matchups",
      "players",
      "markets",
      "simulator",
      "performance",
      "coverage",
    ]) {
      const res = await fetch(
        "http://127.0.0.1:" + server.address().port + "/" + path,
      );
      const body = await res.text();
      console.log(
        path || "dashboard",
        res.status,
        body.match(/<h1>(.*?)<\/h1>/)?.[1],
      );
      if (
        !res.ok ||
        !body.includes("<h1>") ||
        !body.includes(
          path === "coverage"
            ? "defense_coverage_type"
            : ["teams", "matchups"].includes(path)
              ? "nflverse snapshot"
              : ["", "games", "performance"].includes(path)
                ? "Baseline models"
                : "Demo data",
        )
      )
        throw Error(path);
    }
  } finally {
    server.close();
    await app.close();
  }
}
check()
  .then(() => process.exit(0))
  .catch((e) => {
    console.error(e);
    process.exit(1);
  });
