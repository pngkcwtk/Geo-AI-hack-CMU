import type { Metadata } from "next";
import "./globals.css";

export const metadata: Metadata = {
  title: "Urban Green Planning AI",
  description: "AI-powered urban tree planning and climate resilience platform.",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  );
}
