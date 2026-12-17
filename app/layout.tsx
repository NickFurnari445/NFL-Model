import "./globals.css";
import Shell from "../src/components/Shell";
export const metadata = {
  title: "FieldIQ | NFL Analytics",
  description:
    "NFL game forecasts, historical efficiency and reconstructed model evaluations.",
};
export default function Layout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en">
      <body>
        <Shell>{children}</Shell>
      </body>
    </html>
  );
}
