import next from "next";
import http from "node:http";
import assert from "node:assert/strict";
import { chromium } from "playwright-core";
import fs from "node:fs";

const app = next({ dev: false });
await app.prepare();
const server = http.createServer(app.getRequestHandler());
await new Promise((resolve) => server.listen(0, "127.0.0.1", resolve));
const base = "http://127.0.0.1:" + server.address().port;
const browser = await chromium.launch({
  executablePath:
    process.env.CHROME_PATH ||
    "C:/Program Files/Google/Chrome/Application/chrome.exe",
  headless: true,
});
const meta = JSON.parse(fs.readFileSync("src/data/features.json", "utf8"));
const games = JSON.parse(
  fs.readFileSync("src/data/forecasts.json", "utf8"),
).games;
try {
  for (const width of [1440, 390]) {
    const page = await browser.newPage({ viewport: { width, height: 900 } });
    const errors = [];
    page.on("pageerror", (e) => errors.push(e.message));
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
      await page.goto(base + "/" + path, { waitUntil: "networkidle" });
      await page.locator("h1").waitFor();
      if (["", "games", "performance"].includes(path)) {
        await page.getByLabel("Model version").selectOption("M4");
        if (path === "performance") {
          await page.getByLabel("Evaluation period").selectOption("holdout");
          await page.getByLabel("Game type").selectOption("REG");
          await page.getByLabel("Scoring target").selectOption("total");
          await page.getByText("M4 by season").waitFor();
          await page.waitForLoadState("networkidle");
          await page
            .locator(".recharts-line-curve")
            .first()
            .waitFor({ timeout: 5000 });
          await page
            .locator(".recharts-scatter path")
            .first()
            .waitFor({ timeout: 5000 });
        } else if (games.length) {
          await page.getByText(/Week [0-9]+ projections/).waitFor();
          await page
            .getByLabel("Team", { exact: true })
            .selectOption(games[0].away);
          if (!path)
            await page
              .locator(".recharts-line-curve")
              .first()
              .waitFor({ timeout: 5000 });
          assert.equal(
            await page.locator("table").first().locator("tbody tr").count(),
            1,
          );
          if (path === "games")
            await page.getByText("Quarterbacks and uncertainty").waitFor();
        }
      }
      if (path === "teams") {
        await page.getByText("Offense rankings").waitFor();
        assert.equal(await page.locator("tbody tr").count(), 32);
        await page.getByLabel("Unit", { exact: true }).selectOption("Defense");
        await page.getByLabel("Window", { exact: true }).selectOption("last4");
        await page
          .getByLabel("Rank by", { exact: true })
          .selectOption("rush_epa");
        await page.getByRole("button", { name: "Team", exact: true }).click();
        await page.getByLabel("Season", { exact: true }).selectOption("2025");
        await page.getByLabel("Before week").selectOption("8");
        await page.getByText("Defense rankings").waitFor();
        assert.equal(await page.locator("tbody tr").count(), 32);
      }
      if (path === "matchups") {
        await page.getByLabel("Tendency").selectOption("coverage");
        if (meta.latest[0] === 2026)
          await page.getByText(/No observations/).waitFor();
        await page.getByLabel("Season", { exact: true }).selectOption("2025");
        await page.getByText("COVER_3", { exact: true }).waitFor();
        await page.getByLabel("Tendency").selectOption("shell_proxy");
        await page.getByText(/Derived proxy only/).waitFor();
      }
      assert(
        await page.evaluate(
          () => document.documentElement.scrollWidth <= innerWidth + 1,
        ),
        path + " overflow at " + width,
      );
    }
    assert.deepEqual(errors, []);
    console.log("Passed", width);
    await page.close();
  }
} catch (error) {
  console.error(error);
  process.exitCode = 1;
} finally {
  await browser.close();
  server.close();
  await app.close();
}
process.exit(process.exitCode || 0);
