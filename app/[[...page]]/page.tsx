import Workspace from "../../src/components/Workspace";
import Historical from "../../src/components/Historical";
import Forecast from "../../src/components/Forecast";
import { routes } from "../../src/routes";
import { notFound } from "next/navigation";
export default async function Page({
  params,
}: {
  params: Promise<{ page?: string[] }>;
}) {
  const key = (await params).page?.join("/") ?? "";
  const index = routes.indexOf(key);
  if (index < 0) notFound();
  if (["", "games", "performance"].includes(key))
    return <Forecast key={key} view={key} />;
  if (key === "teams" || key === "matchups")
    return <Historical key={key} matchup={key === "matchups"} />;
  return <Workspace index={index} />;
}
