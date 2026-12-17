# FieldIQ

Use Node 24 and npm ci, then npm run dev. Open http://localhost:3000.
Run npm run lint and npm run build before release. Use npm start to serve the build.

Push this directory as a GitHub repository and import it into Vercel with the Next.js preset. No secrets or API services are required.

The dashboard, Game Predictions and Model Performance use baseline models. Read the [Phase 4 methods](python/backtesting/README.md) and [results](python/reports/baseline_evaluation.md). Team Analytics and Matchup Center use generated historical NFL snapshots. See the [feature store guide](python/feature_engineering/README.md) and [registry](python/reports/feature_registry.csv). Player Projections, Market Comparison and Game Simulator still show examples.

The [coverage page](http://localhost:3000/coverage) uses verified offline imports. See [pipeline instructions](python/README.md) and the [historical audit](python/reports/availability.md). Commit src/data/coverage.json with each verified refresh. A Vercel rebuild publishes the snapshot without Python or Parquet files.

app contains routing and styles. src/components renders views. src/data/demo.ts supplies fixtures, src/outputs holds sample predictions, src/domain.ts defines contracts and src/stats.ts implements calculations. Future Supabase reads belong behind the data layer. Future GitHub Actions can invoke offline jobs in python/.
